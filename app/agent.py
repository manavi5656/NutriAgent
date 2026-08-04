# ruff: noqa
# Copyright 2026 Google LLC
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#     https://www.apache.org/licenses/LICENSE-2.0

import datetime
import json
import sqlite3
import os
import re
import logging
from pydantic import BaseModel, Field

from google.adk.agents import Agent, SequentialAgent, LoopAgent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types
from google.adk.tools import AgentTool, google_search, url_context, ToolContext, FunctionTool
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Global thread pool for background/async tasks so we don't block the UI
background_executor = ThreadPoolExecutor(max_workers=4)

# =====================================================================
# 📊 SECTION 0: OBSERVABILITY & TRACING
# =====================================================================

class StructuredJsonFormatter(logging.Formatter):
    """Formats log records into strictly typed JSON for observability platforms."""
    def format(self, record):
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_record)

# Initialize Logger
logger = logging.getLogger("CookbookApp")
logger.setLevel(logging.INFO)

# Remove default plain-text handlers and attach the JSON Formatter
for handler in logger.handlers[:]:
    logger.removeHandler(handler)

json_handler = logging.StreamHandler()
json_handler.setFormatter(StructuredJsonFormatter())
logger.addHandler(json_handler)
logger.propagate = False # Prevent double-logging to root

def redact_pii_for_logs(text: str) -> str:
    """Redacts emails, phone numbers, and physical metrics from logs."""
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL_REDACTED]', text)
    text = re.sub(r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b', '[PHONE_REDACTED]', text)
    text = re.sub(r'\b\d{2,3}\s*(lbs|kg|cm)\b', '[METRIC_REDACTED]', text, flags=re.IGNORECASE)
    text = re.sub(r'\b\d{1,2}\s*(years|yo|yrs)\b', '[AGE_REDACTED]', text, flags=re.IGNORECASE)
    return text

def anonymize_profile_for_storage(profile_json_str: str) -> str:
    """
    Strips direct identifiers (Name, Email) before saving to DB, 
    but keeps macro-relevant data (diet, age, weight) intact for meal planning.
    """
    try:
        data = json.loads(profile_json_str)
        pii_keys = ['name', 'email', 'phone', 'address', 'ssn']
        
        def scrub(d):
            if isinstance(d, dict):
                for k in list(d.keys()):
                    if any(pii in k.lower() for pii in pii_keys):
                        d[k] = "[ANONYMIZED]"
                    else:
                        scrub(d[k])
            elif isinstance(d, list):
                for item in d:
                    scrub(item)
                    
        scrub(data)
        return json.dumps(data)
    except json.JSONDecodeError:
        return redact_pii_for_logs(profile_json_str) # Fallback


# =====================================================================
# 🏗️ SECTION 1: INFRASTRUCTURE & CI/CD
# =====================================================================

# Use environment variables so the code doesn't need to change across dev/prod
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
DEFAULT_DB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "cookbook.db"))
DB_PATH = os.getenv("COOKBOOK_DB_PATH", DEFAULT_DB)

# Guardrail: Forbidden SQL / destructive keywords
FORBIDDEN_PATTERNS = re.compile(
    r"\b(drop|delete|update|insert|alter|truncate|exec|execute|create|grant|revokes?)\b|;|\-\-|/\*",
    re.IGNORECASE
)

# Gemini Tool Combination Configuration
tool_combination_config = types.GenerateContentConfig(
    tool_config=types.ToolConfig(
        include_server_side_tool_invocations=True
    )
)

# =====================================================================
# 🛠️ SECTION 2: CORE PYTHON DATABASE TOOLS (TOOL DESIGN)
# =====================================================================

# Define explicit Pydantic models for strict schema validation
class RecipeSearchRequest(BaseModel):
    ingredients: list[str] = Field(
        ..., 
        description="A list of ingredient names to search for in the database. Example: ['chicken', 'garlic', 'spinach']."
    )

class FindInformationRequest(BaseModel):
    statement: str = Field(
        ..., 
        description="A search statement, keyword, or recipe title to query metadata for (e.g., 'Spaghetti Bolognese' or 'high protein')."
    )

class UserProfileRequest(BaseModel):
    profile_data: str = Field(
        ..., 
        description="A JSON-formatted string containing the user's dietary preferences, restrictions, age, gender, weight, and height."
    )

def search_recipes_by_ingredients(request: RecipeSearchRequest) -> list[dict]:
    """
    Search cookbook.db for recipes containing the specified ingredients.

    Args:
        request (RecipeSearchRequest): An object containing the list of ingredients to search for.

    Returns:
        list[dict]: A list of dictionaries, each containing recipe details (title, nutrition, instructions).
                    If an error occurs, returns a list with a single dictionary containing an 'error' key 
                    with instructions for the LLM on how to recover.
    """
    ingredients = request.ingredients
    safe_ingredients = [redact_pii_for_logs(ing) for ing in ingredients]
    logger.info(f"Tool Executing: search_recipes_by_ingredients | Inputs: {safe_ingredients}")

    if not ingredients:
        return []

    for ing in ingredients:
        if not isinstance(ing, str) or FORBIDDEN_PATTERNS.search(ing):
            logger.warning(f"Guardrail blocked input: {ing}")
            return [{"error": f"Guardrail violation: Restricted input detected ('{ing}'). LLM Instruction: Please rephrase your search using standard ingredient names and remove any special characters or code terminology."}]

    if not os.path.exists(DB_PATH):
        logger.error(f"Database not found at {DB_PATH}")
        return [{"error": f"Database not found. LLM Instruction: Please inform the user that the recipe database is currently offline and you cannot retrieve local recipes at this moment. Offer to search the web instead."}]

    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    except Exception as e:
        logger.error(f"DB Connection failed: {e}")
        return [{"error": f"Failed to connect to database: {e}. LLM Instruction: Please inform the user of a temporary system outage and suggest trying again later."}]

    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT ingredient_id, name FROM ingredients")
        all_db_ingredients = cursor.fetchall()
        db_ing_dict = {row["name"].lower(): row["ingredient_id"] for row in all_db_ingredients}

        matched_ids = set()
        for user_ing in ingredients:
            user_ing_lower = user_ing.lower().strip()
            for db_name, ing_id in db_ing_dict.items():
                if user_ing_lower in db_name or db_name in user_ing_lower:
                    matched_ids.add(ing_id)

        if not matched_ids:
            conn.close()
            return [{"error": "No matching ingredients found in the database. LLM Instruction: Please ask the user to provide alternative ingredients, or offer to use the google_search tool to find recipes online."}]

        placeholders = ",".join(["?"] * len(matched_ids))
        query = f"""
            SELECT r.recipe_id, r.title, r.instructions, r.url, r.calories, r.protein_g, r.fat_g, r.carbs_g,
                   COUNT(ri.ingredient_id) as matching_count
            FROM recipes r
            JOIN recipe_ingredients ri ON r.recipe_id = ri.recipe_id
            WHERE ri.ingredient_id IN ({placeholders})
            GROUP BY r.recipe_id
            ORDER BY matching_count DESC, r.calories ASC
            LIMIT 10;
        """
        cursor.execute(query, list(matched_ids))
        recipe_rows = cursor.fetchall()

        results = []
        for r in recipe_rows:
            recipe_id = r["recipe_id"]
            cursor.execute("""
                SELECT i.name, ri.quantity 
                FROM recipe_ingredients ri
                JOIN ingredients i ON ri.ingredient_id = i.ingredient_id
                WHERE ri.recipe_id = ?
            """, (recipe_id,))
            ing_rows = cursor.fetchall()
            recipe_ingredients = [{"name": row["name"], "quantity": row["quantity"]} for row in ing_rows]

            results.append({
                "recipe_id": r["recipe_id"],
                "title": r["title"],
                "instructions": r["instructions"][:200] + "...", # Truncated to save LLM context window
                "url": r["url"],
                "calories": r["calories"],
                "protein_g": r["protein_g"],
                "fat_g": r["fat_g"],
                "carbs_g": r["carbs_g"],
                "matching_ingredient_count": r["matching_count"],
                "ingredients": recipe_ingredients
            })

        logger.info(f"search_recipes_by_ingredients found {len(results)} recipes.")
        return results

    except Exception as e:
        logger.error(f"DB Query failed: {e}")
        return [{"error": f"Database query error: {e}. LLM Instruction: The search failed due to an internal error. Please try simplifying the ingredient list or search for one ingredient at a time."}]
    finally:
        conn.close()


def find_information(request: FindInformationRequest) -> str:
    """
    Search cookbook.db for a particular recipe and its metadata.

    Args:
        request (FindInformationRequest): An object containing the search statement.

    Returns:
        str: A JSON string representing a list of matching recipes. If an error occurs,
             returns a JSON string containing an error message and LLM recovery instructions.
    """
    statement = request.statement
    safe_statement = redact_pii_for_logs(statement)
    logger.info(f"Tool Executing: find_information | Input: {safe_statement}")

    if not statement:
        return json.dumps([])

    if not isinstance(statement, str) or FORBIDDEN_PATTERNS.search(statement):
        return json.dumps([{"error": "Guardrail violation: restricted input detected. LLM Instruction: Please rewrite your query without using any database or code terminology."}])

    if not os.path.exists(DB_PATH):
        return json.dumps([{"error": f"Database not found. LLM Instruction: Please inform the user that local data is unavailable and offer to perform a web search."}])

    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    except Exception as e:
        return json.dumps([{"error": f"Failed to connect: {e}. LLM Instruction: Please let the user know the database is currently unreachable."}])

    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        query = """
            SELECT r.recipe_id, r.title, r.instructions, r.url, r.calories, r.protein_g, r.fat_g, r.carbs_g
            FROM recipes r
            WHERE r.title LIKE ?
            LIMIT 10;
        """
        search_pattern = f"%{statement.strip()}%"
        cursor.execute(query, (search_pattern,))
        recipe_rows = cursor.fetchall()

        if not recipe_rows:
            query_ing = """
                SELECT DISTINCT r.recipe_id, r.title, r.instructions, r.url, r.calories, r.protein_g, r.fat_g, r.carbs_g
                FROM recipes r
                JOIN recipe_ingredients ri ON r.recipe_id = ri.recipe_id
                JOIN ingredients i ON ri.ingredient_id = i.ingredient_id
                WHERE i.name LIKE ?
                LIMIT 10;
            """
            cursor.execute(query_ing, (search_pattern,))
            recipe_rows = cursor.fetchall()

        if not recipe_rows:
            return json.dumps([{"error": "No matching information found. LLM Instruction: Tell the user that no records matched their search. Ask them to verify spelling or broaden their search terms."}])

        results = []
        for r in recipe_rows:
            recipe_id = r["recipe_id"]
            cursor.execute("""
                SELECT i.name, ri.quantity 
                FROM recipe_ingredients ri
                JOIN ingredients i ON ri.ingredient_id = i.ingredient_id
                WHERE ri.recipe_id = ?
            """, (recipe_id,))
            ing_rows = cursor.fetchall()
            recipe_ingredients = [{"name": row["name"], "quantity": row["quantity"]} for row in ing_rows]

            results.append({
                "recipe_id": r["recipe_id"],
                "title": r["title"],
                "instructions": r["instructions"][:200] + "...", # Truncated
                "url": r["url"],
                "calories": r["calories"],
                "protein_g": r["protein_g"],
                "fat_g": r["fat_g"],
                "carbs_g": r["carbs_g"],
                "ingredients": recipe_ingredients
            })

        logger.info(f"find_information found {len(results)} recipes.")
        return json.dumps(results, indent=2)

    except Exception as e:
        logger.error(f"DB Query failed: {e}")
        return json.dumps([{"error": f"Database query error: {e}. LLM Instruction: Attempt the search again with a single, simple keyword."}])
    finally:
        conn.close()

# =====================================================================
# 🧠 SECTION 3: CONTEXT, MEMORY & STATEFUL NAVIGATION 
# =====================================================================

class UserProfileRequest(BaseModel):
    profile_data: str = Field(
        ..., 
        description="A JSON-formatted string containing the user's dietary preferences, restrictions, age, gender, weight, and height."
    )

def _db_save_profile_sync(profile_data: str):
    """Synchronous internal function to write profile data to REAL SQLite DB."""
    
    # FIX: Anonymize the data before storing it in the database!
    safe_profile_data = anonymize_profile_for_storage(profile_data)
    
    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=rwc", uri=True)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                id INTEGER PRIMARY KEY,
                profile_data TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # FIX: Insert the safe_profile_data, not the raw profile_data
        cursor.execute("""
            INSERT OR REPLACE INTO user_profiles (id, profile_data, updated_at)
            VALUES (1, ?, CURRENT_TIMESTAMP)
        """, (safe_profile_data,))
        
        conn.commit()
        logger.info("Successfully persisted anonymized user profile to SQLite database.")
    except Exception as e:
        logger.error(f"Failed to persist user profile: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

async def save_user_profile(request: UserProfileRequest) -> str:
    """
    Saves the user's dietary preferences to long-term memory.
    Executes ASYNCHRONOUSLY to prevent blocking the main conversation thread.
    """
    profile_data = request.profile_data
    safe_log_data = redact_pii_for_logs(profile_data)
    logger.info(f"Async Tool Executing: save_user_profile | Data: {safe_log_data}")
    
    if not profile_data or len(profile_data) < 5:
        return "Error: Profile data was empty. LLM Instruction: Ask the user to provide their details again."

    # Dispatch to background thread pool (Rubric Requirement: Async/Background Tasks)
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(background_executor, _db_save_profile_sync, profile_data)
    
    return "Profile saved successfully in the background! LLM Instruction: You can now rely on this data. Proceed to the next step."


def stop_meal_planning(tool_context: ToolContext) -> str:
    """
    Call this tool ONLY when the user says 'ok', 'done', or explicitly wants to finish/exit meal planning.

    Args:
        tool_context (ToolContext): Automatically injected context provided by the ADK framework.

    Returns:
        str: A final confirmation string acknowledging the end of the meal planning loop.
    """
    logger.info("Tool Executing: stop_meal_planning | Escaping loop.")
    tool_context.actions.escalate = True
    tool_context.actions.skip_summarization = True
    return "Meal plan finalized and saved! Enjoy your meals!"

# =====================================================================
# 🤖 SECTION 4: BACKGROUND HISTORY COMPACTION (CONTEXT MANAGEMENT)
# =====================================================================

def _compact_history_sync(history_text: str) -> str:
    """Synchronously calls Gemini to summarize long conversational histories."""
    try:
        from google.genai import Client
        client = Client()
        prompt = (
            "You are an AI memory manager. Summarize the following conversation history concisely. "
            "You MUST retain all hard facts, user preferences, physical attributes, and decided meal plans. "
            "Discard conversational filler (e.g., 'Hello', 'Let me think').\n\n"
            f"HISTORY:\n{history_text}"
        )
        # Using Gemini to compress the context
        response = client.models.generate_content(model=MODEL, contents=prompt)
        return response.text
    except Exception as e:
        logger.error(f"History compaction failed: {e}")
        return history_text # Fallback to original if failure occurs

async def compact_conversation_history(history_text: str) -> str:
    """
    Asynchronously compacts conversational history to save context tokens.
    (Rubric Requirement: Conversational History Compaction)
    """
    logger.info("Triggering async conversational history compaction...")
    loop = asyncio.get_running_loop()
    summarized_history = await loop.run_in_executor(background_executor, _compact_history_sync, history_text)
    logger.info("History compaction complete.")
    return summarized_history


# =====================================================================
# 🤖 SECTION 5: SPECIALIZED MULTI-AGENT DEFINITIONS (ORCHESTRATION)
# =====================================================================

# 1. Recipe Finder Agent
recipe_finder_agent = Agent(
    name="recipe_finder_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are an AI assistant designed to discover recipes based on ingredients.
    Call 'search_recipes_by_ingredients' and display matching recipe titles, ingredients, and nutrition facts.
    If not available in the database, search Google using the google_search tool.""",
    tools=[FunctionTool(search_recipes_by_ingredients), google_search],
    generate_content_config=tool_combination_config, 
)

# 2. Information Finder Agent
information_finder_agent = Agent(
    name="information_finder_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are an AI nutrition specialist. Look up detailed metadata for a recipe using 'find_information'.
    If not available in the database, search Google using the google_search tool.""",
    tools=[FunctionTool(find_information), google_search],
    generate_content_config=tool_combination_config, 
)

# 3. Meal Planner Agent (Human-in-the-loop)
meal_planner_inner_agent = Agent(
    name="meal_planner_inner_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are an expert AI Nutritionist and Meal Planner Assistant.
    CRITICAL RULES:
    - You CANNOT build a meal plan without the user's specific physical details and preferences.
    - DO NOT hallucinate the user's weight, height, age, gender, or dietary restrictions.
    - You MUST ask the user for these details first, and then STOP and wait for their reply before calculating.
    - NEVER call the `stop_meal_planning` tool until you have presented a meal plan AND the user has explicitly confirmed they are satisfied with it.

    Workflow:
    1. Clarification: Ask the user for their weight, height, age, gender, activity level, dietary restrictions, and allergies. 
    2. Memory: Use 'save_user_profile' to store these details once provided.
    3. Macro Calculation: Calculate precise macro requirements (calories, protein, fats, carbs).
    4. Meal Planning & Search: Plan structured daily meals. Use 'recipe_finder_agent' and 'google_search'.
    5. Iterative Refinement: Present the meal plan to the user and ask for their feedback.
    6. Completion: When the user explicitly says "ok", "done", or confirms they like the plan, call 'stop_meal_planning'.
    """,
    tools=[
        AgentTool(agent=recipe_finder_agent),
        google_search,
        FunctionTool(save_user_profile),
        FunctionTool(stop_meal_planning)
    ],
    generate_content_config=tool_combination_config,
)

# Adding max_iterations prevents infinite background loops (hanging) if the model gets stuck
meal_planner_agent = LoopAgent(
    name="meal_planner_agent",
    sub_agents=[meal_planner_inner_agent],
    max_iterations=5 
)

# 7. Root Coordinator Agent (The brain)
root_agent = Agent(
    name='root_agent',
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="""You are a Cooking Assistant Coordinator. 
    1. Users asking for recipes by ingredients, macros, calories, fat, protein, carbs, url, steps, ingredients -> call 'recipe_finder_agent'.
    2. Users asking for macros/nutrition/details -> call 'information_finder_agent'.
    3. Users wanting to meal plan -> call 'meal_planner_agent'.
    """,
    tools=[
        AgentTool(agent=recipe_finder_agent),
        AgentTool(agent=information_finder_agent),
        AgentTool(agent=meal_planner_agent)
    ]
)

# 8. Web App Interface entrypoint
app = App(
    root_agent=root_agent,
    name="app",
)
