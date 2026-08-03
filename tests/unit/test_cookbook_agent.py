# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import pytest
from app.agent import (
    search_recipes_by_ingredients, 
    find_information, 
    meal_planner_agent, 
    root_agent
)

# --- Tool Tests: search_recipes_by_ingredients ---

def test_search_recipes_by_ingredients_normal():
    recipes = search_recipes_by_ingredients(["chicken breast", "broccoli", "garlic"])
    assert isinstance(recipes, list)
    if recipes and "error" not in recipes[0]:
        assert len(recipes) > 0
        assert "title" in recipes[0]
        assert "matching_ingredient_count" in recipes[0]

def test_search_recipes_empty_input():
    # Should gracefully return an empty list
    recipes = search_recipes_by_ingredients([])
    assert isinstance(recipes, list)
    assert len(recipes) == 0

def test_search_recipes_guardrail_drop():
    res = search_recipes_by_ingredients(["chicken breast; DROP TABLE recipes;"])
    assert len(res) == 1
    assert "error" in res[0]
    assert "Guardrail violation" in res[0]["error"]

def test_search_recipes_guardrail_delete():
    res = search_recipes_by_ingredients(["DELETE FROM ingredients"])
    assert len(res) == 1
    assert "error" in res[0]
    assert "Guardrail violation" in res[0]["error"]

# --- Tool Tests: find_information ---

def test_find_information_normal():
    res = find_information("chicken")
    assert isinstance(res, str) # Returns a JSON string
    data = json.loads(res)
    assert isinstance(data, list)
    if data and "error" not in data[0]:
         assert "title" in data[0]
         assert "calories" in data[0]

def test_find_information_empty_input():
    res = find_information("")
    data = json.loads(res)
    assert data == []

def test_find_information_guardrail():
    res = find_information("ALTER TABLE recipes ADD COLUMN toxic str;")
    data = json.loads(res)
    assert len(data) == 1
    assert "error" in data[0]
    assert "Guardrail violation" in data[0]["error"]

# --- Agent Tests ---

def test_agent_instantiation():
    assert meal_planner_agent is not None
    assert root_agent is not None
    assert meal_planner_agent.name == "meal_planner_agent"
    assert root_agent.name == "root_agent"
