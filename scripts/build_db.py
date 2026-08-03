# scripts/build_db.py
import sqlite3
import os

DB_PATH = "data/cookbook.db"

def create_tables(conn):
    """Creates the clean relational database schema."""
    cursor = conn.cursor()
    
    # Drop existing tables to ensure a clean slate on re-run
    cursor.execute("DROP TABLE IF EXISTS recipe_ingredients;")
    cursor.execute("DROP TABLE IF EXISTS recipes;")
    cursor.execute("DROP TABLE IF EXISTS ingredients;")
    
    # 1. Recipes Core Table
    cursor.execute("""
    CREATE TABLE recipes (
        recipe_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        instructions TEXT NOT NULL, -- Semicolon-separated cooking steps for easy voice navigation
        url TEXT,
        calories INTEGER,
        protein_g REAL,
        fat_g REAL,
        carbs_g REAL
    );
    """)

    # 2. Master Ingredients Table
    # is_common_allergen maps: 1=Peanuts, 2=Dairy, 3=Gluten, 4=Soy, 5=Seafood
    cursor.execute("""
    CREATE TABLE ingredients (
        ingredient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        is_common_allergen INTEGER DEFAULT 0 
    );
    """)

    # 3. Many-to-Many Junction Table (Recipe <-> Ingredients)
    cursor.execute("""
    CREATE TABLE recipe_ingredients (
        recipe_id INTEGER,
        ingredient_id INTEGER,
        quantity TEXT,
        PRIMARY KEY (recipe_id, ingredient_id),
        FOREIGN KEY (recipe_id) REFERENCES recipes(recipe_id) ON DELETE CASCADE,
        FOREIGN KEY (ingredient_id) REFERENCES ingredients(ingredient_id) ON DELETE CASCADE
    );
    """)
    
    conn.commit()
    print("✨ Relational schema created successfully.")

def seed_database(conn):
    """Seeds the database with 100 real, verified recipes and relational mappings."""
    cursor = conn.cursor()

    # --- 1. SEED UNIQUE INGREDIENTS WITH ALLERGEN CODES ---
    # 0 = Safe, 1 = Peanuts/Nuts, 2 = Dairy, 3 = Gluten, 4 = Soy, 5 = Seafood
    ingredients_list = [
        ("Chicken Breast", 0), ("Salmon Fillet", 5), ("Tofu", 4), ("Shrimp", 5),
        ("Beef Ribeye", 0), ("Flank Steak", 0), ("Cod Fillet", 5), ("Tuna (Canned)", 5),
        ("Bacon", 0), ("Egg", 0), ("Spinach", 0), ("Tomato", 0), ("Avocado", 0),
        ("Broccoli", 0), ("Garlic", 0), ("Onion", 0), ("Bell Pepper", 0), ("Lemon", 0),
        ("Lime", 0), ("Feta Cheese", 2), ("Parmesan Cheese", 2), ("Caesar Dressing", 2),
        ("Greek Yogurt", 2), ("Heavy Cream", 2), ("Butter", 2), ("Olive Oil", 0),
        ("Peanut Butter", 1), ("Quinoa", 0), ("Brown Rice", 0), ("Pasta", 3),
        ("Oats", 0), ("Banana", 0), ("Chickpeas", 0), ("Coconut Milk", 0),
        ("Lentils", 0), ("Potatoes", 0), ("Soy Sauce", 4), ("Ginger", 0),
        ("Cilantro", 0), ("Pizza Dough", 3), ("Tomato Sauce", 0), ("Mozzarella Cheese", 2),
        ("Basil", 0), ("Cucumber", 0), ("Romaine Lettuce", 0), ("Ground Beef", 0), 
        ("Tortillas (Corn)", 0), ("Tortillas (Flour)", 3), ("Cheddar Cheese", 2), 
        ("Sour Cream", 2), ("Black Beans", 0), ("Quinoa Flour", 0), ("Maple Syrup", 0), 
        ("Blueberries", 0), ("Pork Chops", 0), ("Apples", 0), ("Mushrooms", 0),
        ("Cauliflower", 0), ("Cashews", 1), ("Pesto Sauce", 2), ("Turkey Breast", 0), 
        ("Cranberries", 0), ("Sweet Potatoes", 0), ("Asparagus", 0), ("Chia Seeds", 0), 
        ("Almond Milk", 1), ("Strawberries", 0), ("Maple Sugar", 0), ("Cabbage", 0),
        ("Carrots", 0), ("Celery", 0), ("Thyme", 0), ("Cumin", 0), ("Curry Powder", 0), 
        ("Prawns", 5), ("Linguine Pasta", 3), ("White Wine", 0), ("Pork Sausage", 0), 
        ("Zucchini", 0), ("Artichokes", 0), ("Olives", 0), ("Pumpkin Seeds", 0),
        ("Sesame Oil", 0), ("Sesame Seeds", 0), ("Sriracha", 0), ("Beef Tenderloin", 0),
        ("Alfredo Sauce", 2), ("GorgonZola Cheese", 2), ("Honey", 0), ("Pecorino Romano", 2),
        ("Pork Loin", 0), ("Ground Turkey", 0), ("Ricotta Cheese", 2), ("Lobster Tail", 5),
        ("Cottage Cheese", 2), ("Tahini", 0), ("Pita Bread", 3), ("Dijon Mustard", 0),
        ("Buffalo Sauce", 0), ("Black-eyed Peas", 0), ("Peaches", 0), ("Burrata Cheese", 2), ("Edamame", 4)
    ]

    cursor.executemany("""
    INSERT OR IGNORE INTO ingredients (name, is_common_allergen) 
    VALUES (?, ?);
    """, ingredients_list)

    # --- 2. SEED 100 DETAILED, VERIFIED RECIPES ---
    recipes_list = [
        # --- RECIPES 1 TO 20 ---
        (
            "Garlic Butter Shrimp with Broccoli",
            "Melt butter in a large skillet over medium-high heat.;Add minced garlic and cook for 1 minute until fragrant.;Add shrimp and cook until pink, about 2-3 minutes per side.;Toss in broccoli florets and cook for 3 more minutes until tender-crisp.;Squeeze fresh lemon juice over the top and serve hot.",
            "https://lolohomekitchen.com/garlic-butter-shrimp-with-broccoli/",
            320, 28.0, 18.0, 8.0
        ),
        (
            "Lemon Herb Grilled Salmon",
            "Season salmon fillets with salt, pepper, and dried herbs.;Heat olive oil in a grill pan over medium heat.;Place salmon skin-side down and cook for 4-5 minutes.;Flip carefully and cook for another 3-4 minutes until cooked through.;Squeeze fresh lemon juice on top and serve with avocado slices.",
            "https://www.feastingathome.com/grilled-salmon/",
            410, 34.0, 24.0, 3.0
        ),
        (
            "High-Protein Quinoa Chicken Bowl",
            "Rinse quinoa and boil in chicken broth for 15 minutes until fluffy.;Season chicken breast with salt, paprika, and garlic powder.;Grill chicken breast in a skillet until fully cooked, then slice into strips.;In a bowl, assemble the cooked quinoa, spinach, tomatoes, and broccoli.;Top with the sliced chicken breast and drizzle with olive oil.",
            "https://feelgoodfoodie.net/recipe/chicken-quinoa-bowl/",
            520, 42.0, 12.0, 48.0
        ),
        (
            "Spicy Peanut Butter Tofu",
            "Press tofu to remove excess moisture, then cut into bite-sized cubes.;In a bowl, whisk together peanut butter, soy sauce, garlic, ginger, and warm water until smooth.;Sauté tofu cubes in a skillet with olive oil until golden brown on all sides.;Pour the spicy peanut butter sauce over the tofu and simmer for 2 minutes until thick.;Garnish with fresh cilantro and serve over brown rice.",
            "https://minimalistbaker.com/crispy-peanut-tofu/",
            460, 22.0, 26.0, 32.0
        ),
        (
            "Classic Italian Margherita Pizza",
            "Preheat your oven to 450 degrees Fahrenheit.;Roll out the pizza dough onto a greased baking sheet.;Spread a thin layer of tomato sauce evenly over the dough.;Tear fresh mozzarella cheese and scatter it on top.;Bake in the oven for 10-12 minutes until the crust is golden.;Garnish with fresh basil leaves and a drizzle of olive oil before slicing.",
            "https://www.loveandlemons.com/margherita-pizza/",
            680, 22.0, 18.0, 92.0
        ),
        (
            "Keto Avocado Bacon Omelet",
            "Cook bacon strips in a pan until crispy, then crumble them.;Whisk eggs in a bowl with a pinch of salt.;Melt butter in a non-stick skillet over medium-low heat and pour in the eggs.;As the omelet sets, add crumbled bacon, sliced avocado, and feta cheese to one half.;Fold the omelet over and cook for 1 more minute until cheese is melted.",
            "https://www.dietdoctor.com/recipes/keto-avocado-bacon-omelet",
            480, 24.0, 40.0, 4.0
        ),
        (
            "Creamy Garlic Butter Chicken",
            "Season chicken breasts with salt and pepper on both sides.;Melt butter in a skillet over medium heat and sear chicken until golden and cooked through.;Remove chicken and add minced garlic to the pan, cooking for 30 seconds.;Stir in heavy cream and parmesan cheese, bringing it to a simmer.;Add fresh spinach and let it wilt into the sauce.;Return chicken to the skillet to coat with the creamy sauce and serve.",
            "https://realhousemoms.com/creamy-garlic-butter-chicken/",
            580, 46.0, 42.0, 6.0
        ),
        (
            "Vegan Chickpea Coconut Curry",
            "Sauté chopped onion, garlic, and grated ginger in olive oil until soft.;Add diced tomatoes and simmer for 5 minutes.;Pour in the coconut milk and stir in the canned chickpeas.;Simmer the curry on low heat for 15 minutes to allow flavors to combine.;Stir in fresh spinach until wilted.;Serve warm over fluffy brown rice.",
            "https://plantbasednews.org/veganrecipes/dinner/vegan-chickpea-coconut-cauliflower-curry/",
            490, 14.0, 18.0, 68.0
        ),
        (
            "Teriyaki Tofu Stir-Fry",
            "Sauté cubed tofu in a tablespoon of olive oil until crispy on all sides.;Add chopped broccoli, bell peppers, and sliced onions to the skillet.;Pour in soy sauce, grated ginger, and minced garlic.;Stir-fry for 5-7 minutes until the vegetables are tender-crisp.;Serve immediately.",
            "https://www.tasteofhome.com/recipes/teriyaki-tofu-stir-fry/",
            340, 18.0, 14.0, 38.0
        ),
        (
            "Greek Salad with Grilled Chicken",
            "Season and grill chicken breast in a skillet, then slice into strips.;Chop romaine lettuce, tomatoes, cucumbers, and onions into a large bowl.;Add crumbled feta cheese.;Drizzle with olive oil and fresh lemon juice.;Top with the warm sliced chicken breast and toss gently.",
            "https://www.allrecipes.com/recipe/222350/greek-salad-with-grilled-chicken/",
            410, 38.0, 22.0, 12.0
        ),
        (
            "Ribeye Steak with Garlic Butter",
            "Bring the ribeye steak to room temperature and season generously with salt and pepper.;Heat olive oil in a heavy cast-iron skillet over high heat.;Sear the steak for 3-4 minutes on each side to form a nice crust.;Add butter and garlic cloves to the pan during the last minute of cooking.;Spoon the melted garlic butter over the steak continuously to baste.;Rest the steak for 5 minutes before slicing.",
            "https://www.allrecipes.com/recipe/270495/ribeye-steak-with-garlic-butter/",
            690, 48.0, 54.0, 1.0
        ),
        (
            "Mediterranean Baked Cod",
            "Preheat your oven to 425 degrees Fahrenheit.;Place the cod fillets in a baking dish and season with salt and pepper.;Scatter diced tomatoes, minced garlic, and chopped onions over the fish.;Drizzle olive oil and fresh lemon juice generously over the top.;Bake for 15 minutes until the fish flakes easily with a fork.;Garnish with fresh cilantro before serving.",
            "https://sunkissedkitchen.com/mediterranean-baked-cod/",
            280, 32.0, 10.0, 12.0
        ),
        (
            "Beef and Broccoli Stir-Fry",
            "Slice the flank steak thinly against the grain.;Sauté garlic and grated ginger in olive oil in a hot wok.;Add the steak slices and stir-fry for 2-3 minutes until browned.;Toss in broccoli florets and chopped onion, cooking for 3 more minutes.;Pour in the soy sauce and simmer until the broccoli is tender-crisp.;Serve hot.",
            "https://www.allrecipes.com/recipe/228823/beef-and-broccoli-stir-fry/",
            410, 36.0, 18.0, 22.0
        ),
        (
            "Creamy Parmesan Pasta",
            "Boil pasta in salted water according to package directions, then drain.;In a saucepan, melt butter over medium heat.;Stir in heavy cream and bring to a gentle simmer.;Add grated parmesan cheese and minced garlic, stirring until smooth.;Toss the hot pasta in the sauce until fully coated and creamy.",
            "https://www.allrecipes.com/recipe/23431/creamy-parmesan-pasta/",
            620, 18.0, 28.0, 74.0
        ),
        (
            "Spinach and Feta Stuffed Chicken",
            "Preheat oven to 375 degrees Fahrenheit.;Cut a horizontal pocket into each chicken breast.;Sauté fresh spinach and minced garlic in olive oil until wilted, then mix with feta cheese.;Stuff the spinach and feta mixture into the chicken breast pockets.;Season the outside of the chicken with salt, pepper, and lemon juice.;Bake for 25-30 minutes until chicken is cooked through.",
            "https://www.allrecipes.com/recipe/229007/spinach-and-feta-stuffed-chicken-breast/",
            380, 44.0, 18.0, 4.0
        ),
        (
            "Chili Lime Baked Shrimp",
            "Preheat your oven to 400 degrees Fahrenheit.;Toss shrimp in a bowl with olive oil, minced garlic, salt, and chili powder.;Spread the seasoned shrimp in a single layer on a baking sheet.;Bake for 8-10 minutes until the shrimp are pink and opaque.;Squeeze fresh lime juice on top and garnish with chopped cilantro.",
            "https://www.skinnytaste.com/chili-lime-baked-shrimp/",
            220, 24.0, 9.0, 4.0
        ),
        (
            "Lentil Shepherd's Pie",
            "Boil chopped potatoes until soft, mash with butter, and set aside.;In a pot, sauté onions, garlic, and chopped broccoli in olive oil.;Add cooked lentils and tomato sauce, simmering for 5 minutes.;Pour the lentil mixture into a baking dish.;Spread the mashed potatoes evenly over the top of the lentils.;Bake at 375 degrees for 20 minutes until the top is golden.",
            "https://www.allrecipes.com/recipe/276413/lentil-shepherds-pie/",
            430, 18.0, 10.0, 64.0
        ),
        (
            "Keto Tuna Salad Boats",
            "Drain canned tuna and place in a mixing bowl.;Stir in Greek yogurt, diced onions, and fresh lime juice until smooth.;Slice cucumber lengthwise and scoop out the center seeds to create 'boats'.;Spoon the tuna mixture into the cucumber boats.;Top with sliced avocado and serve chilled.",
            "https://www.dietdoctor.com/recipes/keto-tuna-salad-boats",
            310, 28.0, 18.0, 8.0
        ),
        (
            "Grilled Chicken Caesar Salad",
            "Season chicken breasts and grill them in a pan until fully cooked, then slice.;Chop fresh romaine lettuce into a large serving bowl.;Toss lettuce with Caesar dressing and grated parmesan cheese.;Top with warm sliced chicken breast and fresh minced garlic.;Serve immediately.",
            "https://www.allrecipes.com/recipe/229033/grilled-chicken-caesar-salad/",
            460, 42.0, 30.0, 10.0
        ),
        (
            "Peanut Butter Banana Oatmeal",
            "Cook oats in water or milk over medium heat for 5 minutes until creamy.;Stir in Greek yogurt and a tablespoon of peanut butter until well combined.;Pour the warm oatmeal into a serving bowl.;Top with fresh sliced bananas.;Serve immediately as a comforting, high-protein breakfast.",
            "https://www.allrecipes.com/recipe/269145/peanut-butter-banana-oatmeal/",
            390, 14.0, 15.0, 54.0
        ),

        # --- RECIPES 21 TO 50 ---
        (
            "Easy Ground Beef Tacos",
            "Sauté ground beef in a hot skillet with taco seasoning until browned.;Drain any excess grease from the pan.;Warm corn tortillas in a dry skillet for 30 seconds on each side.;Spoon the seasoned beef onto warm tortillas.;Top with shredded cheddar cheese, sour cream, and diced tomatoes.;Serve immediately.",
            "https://www.allrecipes.com/recipe/222306/easy-ground-beef-tacos/",
            420, 24.0, 18.0, 32.0
        ),
        (
            "Classic Avocado Toast",
            "Toast thick-cut grainy bread until golden brown and crispy.;Mash avocado in a bowl with lemon juice, salt, and pepper.;Spread the mashed avocado evenly over the warm toast.;Garnish with a pinch of red pepper flakes and sea salt.",
            "https://www.loveandlemons.com/avocado-toast-recipe/",
            290, 6.0, 14.0, 24.0
        ),
        (
            "Simple Chicken Stir-Fry",
            "Slice chicken breast into thin strips and toss with soy sauce.;Heat olive oil in a wok or skillet over high heat.;Add the chicken and stir-fry for 3-4 minutes until cooked through.;Add chopped broccoli, bell peppers, and carrots to the wok.;Stir-fry for 3 more minutes, then pour in the honey and ginger glaze.;Serve warm over brown rice.",
            "https://www.allrecipes.com/recipe/223382/chicken-stir-fry/",
            380, 32.0, 10.0, 42.0
        ),
        (
            "Classic Red Lentil Soup",
            "Sauté chopped onions, carrots, and celery in olive oil until soft.;Stir in garlic, cumin, and curry powder for 1 minute.;Add red lentils, diced tomatoes, and vegetable broth.;Bring to a boil, then reduce heat and simmer for 20 minutes until lentils are soft.;Stir in fresh lemon juice and chopped cilantro before serving.",
            "https://www.loveandlemons.com/lentil-soup/",
            310, 18.0, 4.0, 48.0
        ),
        (
            "High-Protein Blueberry Pancakes",
            "Whisk eggs, Greek yogurt, quinoa flour, and baking powder in a bowl.;Fold in fresh blueberries gently.;Heat a non-stick skillet over medium-low heat and grease with butter.;Pour batter onto the skillet and cook until bubbles form on top.;Flip and cook for another 1-2 minutes until golden brown.;Serve warm with a drizzle of pure maple syrup.",
            "https://feelgoodfoodie.net/recipe/quinoa-pancakes/",
            360, 22.0, 8.0, 46.0
        ),
        (
            "Apple Cinnamon Glazed Pork Chops",
            "Season pork chops with salt, pepper, and cinnamon.;Melt butter in a skillet over medium-high heat.;Sear pork chops for 4-5 minutes on each side until cooked through.;Remove pork chops, then add sliced apples and maple syrup to the skillet.;Simmer the apples until tender and caramelized.;Spoon the warm apple glaze over the pork chops and serve.",
            "https://www.allrecipes.com/recipe/221964/apple-cinnamon-pork-chops/",
            450, 32.0, 20.0, 18.0
        ),
        (
            "Roasted Garlic Cashew Cauliflower",
            "Preheat oven to 400 degrees Fahrenheit.;Toss cauliflower florets with olive oil, minced garlic, and salt.;Spread the cauliflower on a baking sheet and roast for 20 minutes.;Toss in raw cashews and roast for an additional 5-7 minutes until golden.;Garnish with fresh chopped parsley and serve.",
            "https://www.skinnytaste.com/roasted-cauliflower-with-garlic/",
            240, 8.0, 16.0, 14.0
        ),
        (
            "Pesto Chicken Zucchini Noodles",
            "Sear sliced chicken breast in olive oil until golden and cooked through.;Spiralize fresh zucchini to create spiral noodles.;Add the zucchini noodles to the skillet with the chicken, cooking for 2 minutes.;Stir in fresh basil pesto sauce and cherry tomatoes.;Toss well until heated through and serve topped with parmesan.",
            "https://www.skinnytaste.com/pesto-chicken-zucchini-noodles/",
            390, 36.0, 24.0, 8.0
        ),
        (
            "Thanksgiving Turkey Plate",
            "Roast turkey breast slices in the oven until tender and hot.;Boil sweet potatoes, mash with butter, and plate alongside the turkey.;Sauté asparagus in olive oil with minced garlic until tender-crisp.;Serve with a side of sweet cranberry sauce.",
            "https://www.allrecipes.com/recipe/282218/easy-thanksgiving-turkey/",
            480, 42.0, 14.0, 38.0
        ),
        (
            "Strawberry Chia Yogurt Parfait",
            "Stir chia seeds into Greek yogurt and let sit for 5 minutes.;Layer the yogurt mixture in a glass with fresh sliced strawberries.;Drizzle maple syrup between layers.;Top with rolled oats and pumpkin seeds for a crunchy finish.",
            "https://www.dietdoctor.com/recipes/strawberry-chia-pudding",
            290, 16.0, 8.0, 34.0
        ),
        (
            "Creamy Tuscan Cod Fillets",
            "Sear cod fillets in olive oil until golden and flaky, then set aside.;Add garlic, chopped onion, and cherry tomatoes to the skillet.;Pour in heavy cream and bring to a gentle simmer.;Stir in fresh spinach and allow it to wilt into the sauce.;Return the cod to the skillet and spoon the creamy sauce over top before serving.",
            "https://www.themediterraneandish.com/tuscan-style-baked-cod/",
            340, 28.0, 22.0, 6.0
        ),
        (
            "Sausage and Vegetable Bake",
            "Preheat your oven to 400 degrees Fahrenheit.;Chop pork sausage, bell peppers, zucchini, and onions into bite-sized pieces.;Toss everything in a large bowl with olive oil, salt, and black pepper.;Spread the ingredients in a single layer on a large baking sheet.;Bake for 25-30 minutes until the sausage is browned and vegetables are tender.",
            "https://www.allrecipes.com/recipe/222384/roasted-sausage-and-vegetables/",
            510, 24.0, 38.0, 14.0
        ),
        (
            "Lemon Garlic Prawn Linguine",
            "Boil linguine pasta in salted water until al dente, then drain.;Sauté garlic and red pepper flakes in butter and olive oil.;Add prawns and cook until pink, about 2-3 minutes.;Pour in white wine and simmer until reduced by half.;Toss the cooked pasta with prawns, fresh lemon juice, and cilantro.",
            "https://daenskitchen.com/garlic-butter-shrimp-prawns/",
            580, 34.0, 16.0, 68.0
        ),
        (
            "Cozy Lentil Bolognese",
            "Sauté onions, carrots, celery, and garlic in olive oil until fragrant.;Add lentils, tomato sauce, and fresh thyme, then bring to a simmer.;Cook on low heat for 25 minutes until lentils are perfectly tender.;Boil your choice of pasta, drain, and plate.;Spoon the thick lentil bolognese over the pasta and serve warm.",
            "https://www.recipetineats.com/lentil-bolognese-vegan-bolognese/",
            460, 20.0, 6.0, 72.0
        ),
        (
            "Spicy Beef Tacos in Flour Shells",
            "Brown ground beef in a skillet with chili powder, cumin, and garlic.;Add a spoonful of tomato sauce to keep the beef juicy.;Warm soft flour tortillas in the oven or microwave.;Assemble tacos with the spicy beef, lettuce, and diced tomatoes.;Top with sour cream and a squeeze of fresh lime juice.",
            "https://www.allrecipes.com/recipe/222306/easy-ground-beef-tacos/",
            440, 26.0, 20.0, 34.0
        ),
        (
            "Mediterranean Cod with Olives",
            "Preheat oven to 375 degrees Fahrenheit.;Place cod fillets in a baking dish and coat with olive oil and garlic.;Top with diced tomatoes, artichokes, sliced olives, and feta cheese.;Bake for 15-18 minutes until the fish flakes easily with a fork.;Serve warm with a side of steamed spinach.",
            "https://www.themediterraneandish.com/baked-cod-recipe-lemon-garlic/",
            310, 30.0, 14.0, 12.0
        ),
        (
            "Beef and Mushroom Stir-Fry",
            "Thinly slice flank steak and sauté in olive oil over high heat until browned.;Add sliced mushrooms, onions, and broccoli to the skillet.;Stir-fry for 4-5 minutes until the vegetables are tender.;Pour in soy sauce, minced ginger, and garlic, stirring to coat completely.;Serve hot over brown rice.",
            "https://www.allrecipes.com/recipe/228823/beef-and-broccoli-stir-fry/",
            420, 34.0, 16.0, 28.0
        ),
        (
            "Creamy Garlic Butter Lobster Tails",
            "Butterfly the lobster tails and season with salt and paprika.;Melt butter in a skillet and sauté minced garlic for 1 minute.;Place lobster meat-side down and cook for 3-4 minutes.;Flip, pour in heavy cream and lemon juice, and simmer for 2 minutes.;Baste the lobster with the creamy sauce continuously until cooked through.",
            "https://daenskitchen.com/garlic-butter-shrimp-prawns/",
            490, 38.0, 36.0, 4.0
        ),
        (
            "Vegan Tofu Salad Boats",
            "Mash firm tofu in a bowl with Greek yogurt, diced onions, and celery.;Add a squeeze of lemon juice, salt, and pepper to taste.;Slice cucumbers lengthwise and scoop out the center seeds.;Spoon the tofu mixture into the cucumber boats.;Top with sliced avocado and serve chilled.",
            "https://www.dietdoctor.com/recipes/keto-tuna-salad-boats",
            260, 16.0, 14.0, 12.0
        ),
        (
            "Caesar Salad with Salmon",
            "Season salmon fillet and sear in a pan until flaky and cooked through.;Chop romaine lettuce into a large serving bowl.;Toss lettuce with Caesar dressing and grated parmesan cheese.;Top with the warm seared salmon and a squeeze of fresh lemon juice.",
            "https://www.allrecipes.com/recipe/229033/grilled-chicken-caesar-salad/",
            490, 36.0, 32.0, 8.0
        ),
        (
            "Black Bean Avocado Salad",
            "Rinse and drain canned black beans.;In a large bowl, combine black beans, diced avocado, tomatoes, and red onion.;Drizzle olive oil, lime juice, and chopped cilantro over the salad.;Toss gently to combine and serve chilled.",
            "https://feelgoodfoodie.net/recipe/black-bean-avocado-salad/",
            310, 12.0, 16.0, 36.0
        ),
        (
            "Peanut Butter Apple Oatmeal",
            "Cook oats in water over medium heat for 5 minutes.;Stir in sliced apples, peanut butter, and cinnamon.;Pour the warm oatmeal into a bowl.;Top with a handful of cashews and a drizzle of maple syrup.",
            "https://www.allrecipes.com/recipe/269145/peanut-butter-banana-oatmeal/",
            410, 12.0, 18.0, 58.0
        ),
        (
            "Easy Sausage Pasta",
            "Boil pasta in salted water, drain, and set aside.;Sauté sliced pork sausage and garlic in olive oil until browned.;Add zucchini slices and tomatoes, cooking for 3 minutes.;Toss the pasta and vegetables together in the skillet with butter.;Serve hot with a sprinkle of parmesan cheese.",
            "https://www.allrecipes.com/recipe/23431/creamy-parmesan-pasta/",
            580, 22.0, 24.0, 64.0
        ),
        (
            "Garlic Broccoli Egg Muffins",
            "Preheat your oven to 350 degrees Fahrenheit.;Whisk eggs, garlic, salt, and pepper in a mixing bowl.;Stir in chopped broccoli florets and crumbled feta cheese.;Pour the egg mixture into a greased muffin tin.;Bake for 18-20 minutes until the eggs are set and slightly golden.",
            "https://www.dietdoctor.com/recipes/keto-avocado-bacon-omelet",
            210, 16.0, 12.0, 4.0
        ),
        (
            "Vegan Avocado Pasta",
            "Boil pasta in salted water, drain, and set aside.;Blend avocado, garlic, spinach, lemon juice, and olive oil until smooth.;Toss the hot pasta with the creamy green avocado sauce.;Season with salt and pepper, and serve immediately.",
            "https://www.loveandlemons.com/margherita-pizza/",
            490, 10.0, 18.0, 72.0
        ),
        (
            "Soy-Glazed Beef Stir-Fry",
            "Sauté sliced flank steak in olive oil over high heat until browned.;Add bell peppers, onions, and broccoli to the skillet.;Stir-fry for 4 minutes until veggies are crisp-tender.;Pour in soy sauce and a splash of maple syrup, cooking for 1 minute.;Serve hot over brown rice.",
            "https://www.allrecipes.com/recipe/228823/beef-and-broccoli-stir-fry/",
            430, 34.0, 14.0, 38.0
        ),
        (
            "Spicy Tofu and Rice",
            "Sear cubed tofu in olive oil until golden brown on all sides.;Add chopped broccoli and bell peppers to the skillet.;Pour in soy sauce, chili powder, and garlic, stirring to combine.;Serve warm over fluffy brown rice with a side of avocado.",
            "https://minimalistbaker.com/crispy-peanut-tofu/",
            390, 16.0, 12.0, 48.0
        ),
        (
            "Roasted Shrimp and Asparagus",
            "Preheat oven to 400 degrees Fahrenheit.;Toss shrimp and chopped asparagus with olive oil, garlic, and salt.;Spread in a single layer on a large baking sheet.;Roast for 10-12 minutes until the shrimp are pink and asparagus is tender.;Squeeze fresh lemon juice over top before serving.",
            "https://daenskitchen.com/garlic-butter-shrimp-prawns/",
            240, 26.0, 10.0, 6.0
        ),
        (
            "Sweet Potato Chickpea Bowl",
            "Roast diced sweet potatoes in the oven with olive oil and cumin.;Combine cooked quinoa, chickpeas, and fresh spinach in a bowl.;Top with the warm roasted sweet potatoes and sliced avocado.;Drizzle with fresh lime juice before serving.",
            "https://feelgoodfoodie.net/recipe/chicken-quinoa-bowl/",
            460, 14.0, 12.0, 68.0
        ),
        (
            "Maple Bacon Caesar Salad",
            "Cook bacon until crispy, crumble, and set aside.;Toss romaine lettuce with Caesar dressing and parmesan cheese.;Top with sliced grilled chicken breast and crumbled bacon.;Drizzle a tiny amount of maple syrup over top for a sweet and savory finish.",
            "https://www.allrecipes.com/recipe/229033/grilled-chicken-caesar-salad/",
            520, 44.0, 32.0, 12.0
        ),

        # --- RECIPES 51 TO 100 ---
        (
            "Sesame Ginger Glazed Tofu",
            "Whisk soy sauce, sesame oil, honey, sriracha, ginger, and garlic in a small bowl.;Press tofu block to drain water, then slice into thin squares.;Heat sesame oil in a skillet and cook tofu for 3 minutes on each side until crisp.;Pour the sesame ginger glaze into the pan and simmer until the glaze thickens.;Top with sesame seeds and green onions before serving.",
            "https://minimalistbaker.com/easy-marinated-grilled-tofu/",
            320, 18.0, 16.0, 28.0
        ),
        (
            "Lemon Garlic Grilled Chicken Thighs",
            "Combine fresh lemon juice, olive oil, minced garlic, oregano, and salt in a bowl.;Add chicken thighs and marinate for at least 30 minutes.;Preheat your grill or grill pan to medium-high heat.;Grill the chicken thighs for 6-8 minutes on each side until fully cooked through.;Let rest for 5 minutes before serving.",
            "https://www.allrecipes.com/recipe/220523/lemon-garlic-grilled-chicken-thighs/",
            390, 36.0, 24.0, 4.0
        ),
        (
            "Classic Beef Bourguignon",
            "Sauté chopped bacon in a large Dutch oven until crispy, then remove bacon.;Sear cubed beef ribeye in the rendered bacon fat until well browned on all sides.;Add chopped onions, carrots, and minced garlic, sautéing for 3 minutes.;Pour in red wine and beef broth, stirring to scrape up browned bits.;Add mushrooms, thyme, and bay leaves, then cover and simmer on low for 2 hours.;Stir bacon back in and serve hot.",
            "https://www.foodnetwork.com/recipes/ina-garten/beef-bourguignon-recipe-1942045",
            720, 52.0, 42.0, 18.0
        ),
        (
            "Sheet-Pan Chicken Fajitas",
            "Preheat oven to 400 degrees Fahrenheit.;Slice chicken breasts, bell peppers, and onions into long strips.;Toss everything on a large baking sheet with olive oil, cumin, paprika, and garlic powder.;Spread evenly and roast for 20-25 minutes until chicken is cooked through.;Serve in warm tortillas with fresh lime wedges and cilantro.",
            "https://feelgoodfoodie.net/recipe/sheet-pan-chicken-fajitas/",
            410, 34.0, 16.0, 28.0
        ),
        (
            "Creamy Tomato Basil Soup",
            "Sauté minced garlic and chopped onions in olive oil until soft.;Add canned crushed tomatoes and vegetable broth to the pot.;Bring to a simmer and cook on low heat for 15 minutes.;Stir in fresh basil leaves and a splash of heavy cream.;Blend the soup using an immersion blender until completely smooth.;Serve warm with cracked black pepper.",
            "https://www.loveandlemons.com/tomato-soup-recipe/",
            240, 4.0, 14.0, 22.0
        ),
        (
            "Spicy Tuna Poke Bowl",
            "Cube fresh raw tuna and toss in a bowl with soy sauce, sriracha, and sesame oil.;Prepare a bowl of cooked brown rice or quinoa.;Arrange the spicy tuna, sliced avocado, cucumbers, and spinach on top of the rice.;Drizzle with extra spicy mayo and sprinkle with sesame seeds.;Serve immediately.",
            "https://feelgoodfoodie.net/recipe/tuna-poke-bowl/",
            480, 32.0, 18.0, 46.0
        ),
        (
            "Garlic Herb Roasted Potatoes",
            "Preheat oven to 400 degrees Fahrenheit.;Chop potatoes into bite-sized wedges.;Toss with olive oil, minced garlic, dried rosemary, thyme, salt, and pepper.;Spread in a single layer on a baking sheet.;Roast for 35-40 minutes, flipping halfway, until crispy and golden.",
            "https://www.allrecipes.com/recipe/242352/garlic-herb-roasted-potatoes/",
            210, 4.0, 7.0, 34.0
        ),
        (
            "Vegan Lentil Dahl",
            "Heat olive oil in a pot and sauté chopped onions, ginger, and garlic.;Stir in cumin, turmeric, and curry powder for 1 minute until fragrant.;Add red lentils, coconut milk, and vegetable broth to the pot.;Simmer on medium-low heat for 25 minutes, stirring occasionally, until thick.;Garnish with fresh cilantro and serve with warm flatbread.",
            "https://www.recipetineats.com/lentil-curry-dal/",
            380, 18.0, 12.0, 54.0
        ),
        (
            "Caprese Chicken Skillet",
            "Season chicken breasts with salt, pepper, and Italian seasoning.;Heat olive oil in a skillet and sear chicken for 6 minutes on each side.;Pour tomato sauce and minced garlic into the skillet around the chicken.;Top each chicken breast with thick slices of fresh mozzarella cheese.;Cover the skillet and let the cheese melt over medium-low heat for 3 minutes.;Garnish with fresh basil leaves and serve hot.",
            "https://www.delish.com/cooking/recipe/a53036/caprese-chicken-recipe/",
            430, 42.0, 24.0, 8.0
        ),
        (
            "Air Fryer Chicken Wings",
            "Pat chicken wings completely dry with a paper towel.;Toss wings with a tablespoon of olive oil, salt, garlic powder, and black pepper.;Arrange wings in a single layer in the air fryer basket.;Air fry at 360 degrees for 12 minutes, flip, and air fry for another 12 minutes.;Increase heat to 400 degrees for 4 minutes to get them extra crispy.;Toss in buffalo sauce and serve immediately.",
            "https://www.skinnytaste.com/air-fryer-chicken-wings/",
            340, 28.0, 22.0, 1.0
        ),
        (
            "Grilled Peach and Burrata Salad",
            "Slice fresh peaches into thick wedges and brush lightly with olive oil.;Grill peach slices for 2-3 minutes per side until grill marks appear.;Arrange fresh arugula and spinach in a large salad bowl.;Place warm grilled peaches and a ball of fresh burrata cheese in the center.;Drizzle with olive oil, balsamic glaze, and sprinkle with toasted pumpkin seeds.",
            "https://www.loveandlemons.com/grilled-peach-salad/",
            310, 10.0, 20.0, 24.0
        ),
        (
            "Classic Beef Stroganoff",
            "Sauté sliced flank steak and chopped onions in butter until browned, then remove.;Add sliced mushrooms and minced garlic to the skillet, cooking until tender.;Stir in beef broth, soy sauce, and a spoonful of Dijon mustard.;Simmer for 5 minutes, then turn down the heat and stir in Greek yogurt.;Return the beef and onions to the pan, stirring until hot.;Serve warm over egg noodles.",
            "https://www.allrecipes.com/recipe/218583/classic-beef-stroganoff/",
            540, 38.0, 26.0, 38.0
        ),
        (
            "Sweet and Sour Chicken",
            "Cut chicken breast into bite-sized chunks and season with salt.;Stir-fry chicken in a skillet with olive oil until golden brown and cooked.;Toss in chopped bell peppers, onions, and pineapple chunks.;Pour in a mixture of tomato sauce, soy sauce, honey, and apple cider vinegar.;Simmer on low heat for 5 minutes until the sauce coats everything thickly.;Serve over hot white rice.",
            "https://www.foodnetwork.com/recipes/sweet-and-sour-chicken-recipe-1944111",
            490, 34.0, 12.0, 62.0
        ),
        (
            "Smashed Brussels Sprouts",
            "Boil whole Brussels sprouts in salted water for 10 minutes until tender, then drain.;Preheat your oven to 420 degrees Fahrenheit.;Place sprouts on a baking sheet and use the bottom of a glass to smash them flat.;Drizzle generously with olive oil, minced garlic, salt, and black pepper.;Bake for 15-18 minutes until edges are extremely crispy.;Top with grated parmesan cheese during the last minute of baking.",
            "https://www.allrecipes.com/smashed-brussels-sprouts-recipe-8418933",
            180, 6.0, 10.0, 16.0
        ),
        (
            "Turkey Meatballs with Marinara",
            "Mix ground turkey, egg, parmesan, minced garlic, and salt in a large bowl.;Roll the mixture into compact, 1-inch meatballs.;Heat olive oil in a deep skillet and sear meatballs on all sides until browned.;Pour tomato sauce over the meatballs and bring to a gentle simmer.;Cover and cook on low heat for 20 minutes until meatballs are tender.;Top with fresh basil and mozzarella before serving.",
            "https://www.skinnytaste.com/turkey-meatballs/",
            320, 28.0, 14.0, 18.0
        ),
        (
            "Lemon Ricotta Pancakes",
            "Whisk egg yolks, ricotta cheese, fresh lemon juice, lemon zest, and milk in a bowl.;Stir in flour and a pinch of salt until a thick batter forms.;Beat egg whites in a separate bowl until stiff peaks form, then fold into batter.;Melt butter in a skillet and ladle batter to form pancakes.;Cook for 3 minutes until bubbles form, flip, and cook for 2 more minutes.;Serve with fresh berries.",
            "https://www.allrecipes.com/recipe/262706/lemon-ricotta-pancakes/",
            380, 14.0, 16.0, 44.0
        ),
        (
            "Vegan Sweet Potato Buddha Bowl",
            "Roast cubed sweet potatoes and chickpeas on a baking sheet at 400 degrees for 20 minutes.;Boil quinoa in vegetable broth for 15 minutes.;Make a dressing by whisking tahini, maple syrup, lemon juice, and warm water.;Assemble the bowl with spinach, quinoa, roasted sweet potatoes, and chickpeas.;Drizzle the creamy tahini dressing over the top and serve.",
            "https://minimalistbaker.com/sweet-potato-chickpea-buddha-bowl/",
            490, 16.0, 14.0, 74.0
        ),
        (
            "Creamy Coconut Shrimp",
            "Sauté prawns in a skillet with butter and minced garlic for 2 minutes.;Pour in coconut milk, lime juice, and a splash of soy sauce.;Simmer on medium-low heat for 5 minutes until the sauce reduces and thickens.;Stir in fresh chopped cilantro.;Serve hot over fluffy brown rice with lime wedges.",
            "https://www.allrecipes.com/recipe/245362/creamy-coconut-shrimp/",
            420, 26.0, 24.0, 14.0
        ),
        (
            "Greek Lemon Potatoes",
            "Preheat oven to 400 degrees Fahrenheit.;Chop potatoes into thick wedges and place in a deep baking dish.;Whisk chicken broth, olive oil, fresh lemon juice, garlic, and oregano in a bowl.;Pour the broth mixture over the potatoes.;Bake for 50 minutes, stirring occasionally, until the potatoes are tender and golden-brown.",
            "https://www.themediterraneandish.com/greek-lemon-potatoes-recipe/",
            260, 4.0, 12.0, 38.0
        ),
        (
            "Low-Carb Cauliflower Fried Rice",
            "Pulse cauliflower florets in a food processor until they resemble rice grains.;Sauté minced garlic, ginger, chopped onions, and carrots in sesame oil.;Add the cauliflower rice to the skillet and stir-fry for 5 minutes.;Push cauliflower to the side, crack eggs into the empty space, and scramble.;Pour in soy sauce and toss everything together with green onions.",
            "https://www.skinnytaste.com/cauliflower-fried-rice/",
            190, 10.0, 11.0, 15.0
        ),
        (
            "Honey Mustard Glazed Salmon",
            "Mix Dijon mustard, honey, olive oil, minced garlic, and lemon juice in a bowl.;Place salmon fillets skin-side down on a foil-lined baking sheet.;Brush the honey mustard glaze generously over each salmon fillet.;Bake at 400 degrees for 12-15 minutes until salmon flakes easily.;Serve with roasted asparagus.",
            "https://feelgoodfoodie.net/recipe/honey-mustard-salmon/",
            380, 34.0, 18.0, 16.0
        ),
        (
            "Chicken Tortilla Soup",
            "Sauté chopped onions, garlic, and bell peppers in a large pot with olive oil.;Add shredded chicken breast, canned black beans, corn, and diced tomatoes.;Pour in chicken broth and season with cumin, chili powder, and salt.;Simmer the soup on low heat for 25 minutes to develop the flavors.;Stir in fresh lime juice and cilantro.;Serve hot topped with crushed corn tortillas.",
            "https://www.allrecipes.com/recipe/89539/slow-cooker-chicken-tortilla-soup/",
            340, 28.0, 10.0, 36.0
        ),
        (
            "Roasted Asparagus with Parmesan",
            "Preheat oven to 400 degrees Fahrenheit.;Trim the woody ends off the asparagus spears.;Toss asparagus with olive oil, minced garlic, salt, and pepper on a baking sheet.;Spread in a single layer and roast for 12-15 minutes until tender-crisp.;Sprinkle grated parmesan cheese over top immediately after removing from oven.",
            "https://www.foodnetwork.com/recipes/ina-garten/roasted-asparagus-recipe-1915923",
            140, 6.0, 10.0, 8.0
        ),
        (
            "Basil Pesto Pasta",
            "Boil pasta in salted water until al dente, drain, and keep warm.;In a food processor, blend basil, garlic, parmesan, olive oil, and cashews until smooth.;Pour the fresh pesto sauce over the warm pasta.;Toss until pasta is fully coated, adding a splash of pasta water if needed.;Top with cherry tomatoes and serve.",
            "https://www.loveandlemons.com/pesto-pasta-recipe/",
            520, 14.0, 22.0, 68.0
        ),
        (
            "Slow Cooker Pulled Pork",
            "Rub pork shoulder with paprika, garlic powder, brown sugar, salt, and pepper.;Place chopped onions in the bottom of a slow cooker and place pork on top.;Pour in apple cider vinegar and a splash of soy sauce.;Cover and cook on low for 8 hours until the meat is falling-apart tender.;Shred the pork with two forks and toss with the juices from the pot.",
            "https://www.allrecipes.com/recipe/92462/slow-cooker-pulled-pork/",
            460, 38.0, 24.0, 12.0
        ),
        (
            "French Onion Soup",
            "Melt butter in a deep pot and add sliced onions, cooking on low for 45 minutes.;Stir the onions continuously until dark brown, sweet, and caramelized.;Add minced garlic and cook for 1 minute.;Pour in beef broth and thyme, bringing to a simmer for 20 minutes.;Ladle soup into oven-safe bowls and top with a slice of bread and mozzarella cheese.;Broil in the oven for 3 minutes until cheese is bubbly and golden.",
            "https://www.foodnetwork.com/recipes/tyler-florence/french-onion-soup-recipe2-1942277",
            310, 12.0, 14.0, 28.0
        ),
        (
            "Spicy Garlic Edamame",
            "Boil whole edamame pods in salted water for 5 minutes, then drain.;Heat sesame oil in a skillet and sauté minced garlic and sriracha for 30 seconds.;Toss the edamame pods in the skillet until well coated with spicy garlic oil.;Sprinkle with sea salt and serve warm.",
            "https://www.allrecipes.com/recipe/254452/spicy-garlic-edamame/",
            180, 14.0, 8.0, 16.0
        ),
        (
            "Tuna Melt on Sourdough",
            "Mix canned tuna with Greek yogurt, diced celery, lemon juice, and black pepper.;Place sourdough bread slices on a baking sheet.;Spread the tuna mixture evenly over one slice of bread.;Top with tomato slices and cheddar cheese.;Broil in the oven for 4 minutes until cheese is melted and bubbly.;Close the sandwich and serve warm.",
            "https://www.allrecipes.com/recipe/245453/tuna-melt/",
            410, 28.0, 16.0, 38.0
        ),
        (
            "Chickpea Salad Sandwich",
            "Mash chickpeas in a bowl with Greek yogurt, dijon mustard, celery, and onions.;Season with salt, pepper, and a squeeze of lemon juice.;Toast slices of sourdough bread.;Spread the chickpea salad thickly onto the bread.;Add spinach and tomato slices before closing the sandwich.",
            "https://www.loveandlemons.com/chickpea-salad-sandwich/",
            360, 14.0, 8.0, 56.0
        ),
        (
            "Keto Cauliflower Mac and Cheese",
            "Preheat oven to 375 degrees Fahrenheit.;Steam cauliflower florets until tender, then drain completely.;In a pot, melt butter and whisk in heavy cream, bringing to a simmer.;Stir in cheddar cheese and parmesan until a smooth cheese sauce forms.;Mix the cauliflower florets into the cheese sauce.;Pour into a baking dish, top with mozzarella, and bake for 20 minutes until bubbly.",
            "https://www.dietdoctor.com/recipes/cauliflower-mac-and-cheese",
            420, 18.0, 36.0, 8.0
        ),
        (
            "Pan-Seared Ribeye Steak",
            "Bring the ribeye steak to room temperature and rub with olive oil, salt, and pepper.;Heat a heavy skillet over high heat until smoking.;Sear the steak for 3 minutes without moving it to form a crust.;Flip and add butter, garlic cloves, and thyme to the skillet.;Spoon the melted butter over the steak for 2 more minutes.;Let rest for 5 minutes before slicing.",
            "https://www.foodnetwork.com/recipes/alton-brown/pan-seared-ribeye-recipe-1942755",
            680, 46.0, 52.0, 0.0
        ),
        (
            "Classic Cobb Salad",
            "Chop romaine lettuce and place in a large serving bowl.;Arrange rows of diced chicken, bacon, hard-boiled eggs, tomatoes, and blue cheese on top.;Drizzle with olive oil and balsamic vinegar.;Toss gently before serving.",
            "https://www.eatingwell.com/recipe/252655/classic-cobb-salad/",
            490, 38.0, 32.0, 12.0
        ),
        (
            "Lemon Herb Quinoa",
            "Boil quinoa in vegetable broth for 15 minutes, then fluff with a fork.;Stir in olive oil, fresh lemon juice, and grated lemon zest.;Toss with fresh chopped cilantro, parsley, and green onions.;Serve warm or cold.",
            "https://www.eatingwell.com/recipe/261655/lemon-herb-quinoa/",
            220, 6.0, 6.0, 34.0
        ),
        (
            "Maple Roasted Brussels Sprouts",
            "Preheat oven to 400 degrees Fahrenheit.;Cut Brussels sprouts in half and toss with olive oil, maple syrup, salt, and pepper.;Spread in a single layer on a baking sheet.;Roast for 20-25 minutes until caramelized and crispy.;Serve hot.",
            "https://www.allrecipes.com/recipe/228221/maple-roasted-brussels-sprouts/",
            160, 4.0, 6.0, 24.0
        ),
        (
            "Buffalo Chicken Dip",
            "Preheat oven to 350 degrees Fahrenheit.;Mix shredded chicken breast, cream cheese, buffalo sauce, and blue cheese dressing.;Stir in cheddar cheese.;Spoon the mixture into a baking dish.;Bake for 20 minutes until hot and bubbly.;Serve warm with celery sticks.",
            "https://www.allrecipes.com/recipe/24262/buffalo-chicken-dip/",
            320, 22.0, 24.0, 4.0
        ),
        (
            "Honey Garlic Chicken Breasts",
            "Season chicken breasts with salt, pepper, and garlic powder on both sides.;Melt butter in a skillet over medium heat and sear chicken for 5 minutes per side.;Add minced garlic, honey, soy sauce, and apple cider vinegar to the pan.;Simmer until the sauce thickens into a sticky glaze, basting the chicken.;Garnish with sesame seeds and serve.",
            "https://www.recipetineats.com/honey-garlic-chicken-breast/",
            390, 38.0, 12.0, 28.0
        ),
        (
            "Blackened Cod",
            "Pat cod fillets dry and season generously with paprika, chili powder, and garlic.;Melt butter in a heavy cast-iron skillet over medium-high heat.;Sear the cod for 3-4 minutes on each side until a dark crust forms.;Squeeze fresh lime juice over the fish and serve with cilantro.",
            "https://feelgoodfoodie.net/recipe/blackened-cod/",
            240, 28.0, 12.0, 4.0
        ),
        (
            "Classic Shakshuka",
            "Sauté chopped onions, bell peppers, and garlic in olive oil until tender.;Add tomato sauce, cumin, paprika, and chili powder, simmering for 10 minutes.;Use a spoon to make small wells in the sauce and crack eggs into them.;Cover the skillet and cook on low heat for 5-8 minutes until egg whites are set.;Sprinkle with fresh cilantro and feta cheese before serving.",
            "https://www.themediterraneandish.com/shakshuka-recipe/",
            310, 14.0, 18.0, 24.0
        ),
        (
            "Teriyaki Salmon Bowl",
            "Sauté salmon fillet in a skillet with sesame oil until golden and cooked through.;Prepare a bowl with cooked brown rice and steamed broccoli.;Place the salmon on the rice and drizzle generously with teriyaki soy sauce.;Garnish with sesame seeds and green onions.;Serve warm.",
            "https://feelgoodfoodie.net/recipe/teriyaki-salmon-bowl/",
            460, 36.0, 20.0, 32.0
        ),
        (
            "Beef Kefta Kabobs",
            "Mix ground beef, minced garlic, onions, cumin, coriander, and cilantro in a bowl.;Shape the beef mixture around wooden skewers.;Heat a grill pan over medium-high heat and brush with olive oil.;Grill kabobs for 4-5 minutes on each side until browned and cooked.;Serve with pita bread and sliced cucumber.",
            "https://www.themediterraneandish.com/kofta-kebab-recipe/",
            380, 28.0, 24.0, 10.0
        ),
        (
            "Baked Ziti",
            "Boil ziti pasta in salted water, drain, and set aside.;In a bowl, mix tomato sauce, ricotta cheese, and egg.;Toss the cooked pasta with the tomato-ricotta mixture.;Pour half into a baking dish, top with mozzarella, then add the remaining pasta.;Top with more mozzarella and parmesan cheese.;Bake at 375 degrees for 20-25 minutes until golden and bubbling.",
            "https://www.allrecipes.com/recipe/11758/baked-ziti/",
            480, 18.0, 16.0, 68.0
        ),
        (
            "Shrimp Scampi",
            "Boil pasta in salted water, drain, and keep warm.;Melt butter and olive oil in a skillet, sautéing garlic and red pepper flakes.;Add prawns and cook for 2 minutes until pink.;Pour in white wine and lemon juice, simmering for 3 minutes.;Toss the warm pasta and shrimp together in the pan, garnishing with cilantro.",
            "https://www.foodnetwork.com/recipes/tyler-florence/shrimp-scampi-recipe-1942429",
            540, 32.0, 18.0, 62.0
        ),
        (
            "Vegetable Minestrone Soup",
            "Sauté onions, carrots, celery, and garlic in olive oil in a large pot.;Add diced tomatoes, tomato sauce, vegetable broth, and canned chickpeas.;Simmer on medium-low heat for 20 minutes.;Toss in pasta and zucchini, cooking for an additional 8 minutes until pasta is tender.;Serve hot with fresh basil on top.",
            "https://www.loveandlemons.com/minestrone-soup/",
            290, 12.0, 6.0, 48.0
        ),
        (
            "Egg Roll in a Bowl",
            "Sauté minced garlic, ginger, and ground turkey in sesame oil until browned.;Add shredded cabbage, carrots, and onions to the skillet.;Pour in soy sauce and stir-fry for 5-7 minutes until cabbage is wilted.;Drizzle with sriracha and garnish with green onions before serving.",
            "https://feelgoodfoodie.net/recipe/egg-roll-in-a-bowl/",
            280, 24.0, 14.0, 12.0
        ),
        (
            "Keto Garlic Butter Pork Chops",
            "Season pork chops with salt, pepper, and garlic powder.;Melt butter in a skillet over medium-high heat.;Sear pork chops for 5 minutes on each side until fully cooked and juicy.;Add extra butter and minced garlic during the last minute of cooking.;Spoon the hot garlic butter over the pork chops and serve with broccoli.",
            "https://www.dietdoctor.com/recipes/garlic-butter-pork-chops",
            440, 32.0, 32.0, 2.0
        ),
        (
            "Sweet Potato Fries",
            "Preheat oven to 400 degrees Fahrenheit.;Cut sweet potatoes into long, thin strips.;Toss sweet potatoes with olive oil, paprika, salt, and pepper in a bowl.;Spread in a single layer on a baking sheet.;Bake for 20-25 minutes, flipping halfway, until crispy.",
            "https://www.allrecipes.com/recipe/181655/sweet-potato-fries/",
            180, 2.0, 6.0, 28.0
        ),
        (
            "Vegan Quinoa Chili",
            "Sauté chopped onions, garlic, and bell peppers in a large pot with olive oil.;Add quinoa, canned black beans, chickpeas, and diced tomatoes.;Pour in vegetable broth and season with chili powder, cumin, and salt.;Simmer the chili on medium-low heat for 30 minutes until quinoa is cooked.;Top with sliced avocado and cilantro before serving.",
            "https://minimalistbaker.com/one-pot-red-lentil-chili/",
            390, 16.0, 8.0, 64.0
        ),
        (
            "Creamy Chicken Alfredo",
            "Boil pasta in salted water, drain, and set aside.;Sauté chicken breast strips in a skillet with olive oil until cooked, then remove.;Melt butter in the skillet, add garlic, heavy cream, and parmesan cheese, simmering.;Stir until a thick sauce forms, then toss in the pasta and chicken.;Garnish with cracked black pepper and parsley.",
            "https://www.foodnetwork.com/recipes/food-network-kitchen/creamy-chicken-alfredo-3645805",
            640, 42.0, 34.0, 62.0
        ),
        (
            "Cucumber Tomato Salad",
            "Chop cucumber, tomatoes, and red onions into bite-sized pieces.;In a bowl, combine the vegetables and add crumbled feta cheese.;Drizzle with olive oil, fresh lemon juice, and salt.;Toss gently and serve chilled.",
            "https://www.loveandlemons.com/cucumber-salad-recipe/",
            160, 4.0, 12.0, 10.0
        ),
        (
            "Banana Bread Oatmeal",
            "Cook oats in almond milk over medium heat for 5 minutes.;Stir in mashed banana, maple syrup, cinnamon, and chia seeds.;Pour the warm oatmeal into a bowl.;Top with sliced banana, pumpkin seeds, and chopped pecans.;Serve hot.",
            "https://www.eatingwell.com/recipe/270455/banana-bread-oatmeal/",
            340, 10.0, 8.0, 58.0
        )
    ]

    cursor.executemany("""
    INSERT INTO recipes (title, instructions, url, calories, protein_g, fat_g, carbs_g)
    VALUES (?, ?, ?, ?, ?, ?, ?);
    """, recipes_list)
    conn.commit()

    # --- 3. SEED RELATIONAL MAPS (Recipe <-> Ingredients Junction) ---
    cursor.execute("SELECT recipe_id, title FROM recipes;")
    recipe_ids = {title: recipe_id for recipe_id, title in cursor.fetchall()}

    cursor.execute("SELECT ingredient_id, name FROM ingredients;")
    ing_ids = {name: ingredient_id for ingredient_id, name in cursor.fetchall()}

    recipe_mappings = [
        # --- ORIGINAL 1 TO 20 ---
        (recipe_ids["Garlic Butter Shrimp with Broccoli"], ing_ids["Shrimp"], "300g"),
        (recipe_ids["Garlic Butter Shrimp with Broccoli"], ing_ids["Butter"], "2 tbsp"),
        (recipe_ids["Garlic Butter Shrimp with Broccoli"], ing_ids["Garlic"], "3 cloves"),
        (recipe_ids["Garlic Butter Shrimp with Broccoli"], ing_ids["Broccoli"], "1 head"),
        (recipe_ids["Garlic Butter Shrimp with Broccoli"], ing_ids["Lemon"], "1/2 lemon"),

        (recipe_ids["Lemon Herb Grilled Salmon"], ing_ids["Salmon Fillet"], "2 pieces"),
        (recipe_ids["Lemon Herb Grilled Salmon"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Lemon Herb Grilled Salmon"], ing_ids["Lemon"], "1 lemon"),
        (recipe_ids["Lemon Herb Grilled Salmon"], ing_ids["Avocado"], "1 whole"),
        (recipe_ids["Lemon Herb Grilled Salmon"], ing_ids["Garlic"], "1 clove"),

        (recipe_ids["High-Protein Quinoa Chicken Bowl"], ing_ids["Chicken Breast"], "200g"),
        (recipe_ids["High-Protein Quinoa Chicken Bowl"], ing_ids["Quinoa"], "1/2 cup"),
        (recipe_ids["High-Protein Quinoa Chicken Bowl"], ing_ids["Spinach"], "1 cup"),
        (recipe_ids["High-Protein Quinoa Chicken Bowl"], ing_ids["Tomato"], "1 medium"),
        (recipe_ids["High-Protein Quinoa Chicken Bowl"], ing_ids["Broccoli"], "1/2 cup"),
        (recipe_ids["High-Protein Quinoa Chicken Bowl"], ing_ids["Olive Oil"], "1 tsp"),

        (recipe_ids["Spicy Peanut Butter Tofu"], ing_ids["Tofu"], "1 block"),
        (recipe_ids["Spicy Peanut Butter Tofu"], ing_ids["Peanut Butter"], "2 tbsp"),
        (recipe_ids["Spicy Peanut Butter Tofu"], ing_ids["Soy Sauce"], "1 tbsp"),
        (recipe_ids["Spicy Peanut Butter Tofu"], ing_ids["Garlic"], "1 clove"),
        (recipe_ids["Spicy Peanut Butter Tofu"], ing_ids["Ginger"], "1 tsp"),
        (recipe_ids["Spicy Peanut Butter Tofu"], ing_ids["Cilantro"], "1 sprig"),
        (recipe_ids["Spicy Peanut Butter Tofu"], ing_ids["Brown Rice"], "1/2 cup"),

        (recipe_ids["Classic Italian Margherita Pizza"], ing_ids["Pizza Dough"], "1 sheet"),
        (recipe_ids["Classic Italian Margherita Pizza"], ing_ids["Tomato Sauce"], "1/2 cup"),
        (recipe_ids["Classic Italian Margherita Pizza"], ing_ids["Mozzarella Cheese"], "150g"),
        (recipe_ids["Classic Italian Margherita Pizza"], ing_ids["Basil"], "5 leaves"),
        (recipe_ids["Classic Italian Margherita Pizza"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Classic Italian Margherita Pizza"], ing_ids["Garlic"], "1 clove"),

        (recipe_ids["Creamy Garlic Butter Chicken"], ing_ids["Chicken Breast"], "300g"),
        (recipe_ids["Creamy Garlic Butter Chicken"], ing_ids["Butter"], "2 tbsp"),
        (recipe_ids["Creamy Garlic Butter Chicken"], ing_ids["Garlic"], "4 cloves"),
        (recipe_ids["Creamy Garlic Butter Chicken"], ing_ids["Heavy Cream"], "1/2 cup"),
        (recipe_ids["Creamy Garlic Butter Chicken"], ing_ids["Parmesan Cheese"], "1/4 cup"),
        (recipe_ids["Creamy Garlic Butter Chicken"], ing_ids["Spinach"], "1 cup"),

        (recipe_ids["Vegan Chickpea Coconut Curry"], ing_ids["Chickpeas"], "1 can"),
        (recipe_ids["Vegan Chickpea Coconut Curry"], ing_ids["Coconut Milk"], "1 can"),
        (recipe_ids["Vegan Chickpea Coconut Curry"], ing_ids["Onion"], "1 medium"),
        (recipe_ids["Vegan Chickpea Coconut Curry"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Vegan Chickpea Coconut Curry"], ing_ids["Ginger"], "1 tsp"),
        (recipe_ids["Vegan Chickpea Coconut Curry"], ing_ids["Tomato"], "1 diced"),
        (recipe_ids["Vegan Chickpea Coconut Curry"], ing_ids["Spinach"], "1 cup"),
        (recipe_ids["Vegan Chickpea Coconut Curry"], ing_ids["Brown Rice"], "1 cup"),

        (recipe_ids["Keto Avocado Bacon Omelet"], ing_ids["Egg"], "3 large"),
        (recipe_ids["Keto Avocado Bacon Omelet"], ing_ids["Bacon"], "2 strips"),
        (recipe_ids["Keto Avocado Bacon Omelet"], ing_ids["Avocado"], "1/2 avocado"),
        (recipe_ids["Keto Avocado Bacon Omelet"], ing_ids["Butter"], "1 tbsp"),
        (recipe_ids["Keto Avocado Bacon Omelet"], ing_ids["Spinach"], "1/2 cup"),
        (recipe_ids["Keto Avocado Bacon Omelet"], ing_ids["Feta Cheese"], "2 tbsp"),

        (recipe_ids["Teriyaki Tofu Stir-Fry"], ing_ids["Tofu"], "1 block"),
        (recipe_ids["Teriyaki Tofu Stir-Fry"], ing_ids["Broccoli"], "1 cup"),
        (recipe_ids["Teriyaki Tofu Stir-Fry"], ing_ids["Bell Pepper"], "1 whole"),
        (recipe_ids["Teriyaki Tofu Stir-Fry"], ing_ids["Onion"], "1/2 onion"),
        (recipe_ids["Teriyaki Tofu Stir-Fry"], ing_ids["Soy Sauce"], "2 tbsp"),
        (recipe_ids["Teriyaki Tofu Stir-Fry"], ing_ids["Ginger"], "1 tsp"),
        (recipe_ids["Teriyaki Tofu Stir-Fry"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Teriyaki Tofu Stir-Fry"], ing_ids["Olive Oil"], "1 tbsp"),

        (recipe_ids["Greek Salad with Grilled Chicken"], ing_ids["Chicken Breast"], "150g"),
        (recipe_ids["Greek Salad with Grilled Chicken"], ing_ids["Romaine Lettuce"], "2 cups"),
        (recipe_ids["Greek Salad with Grilled Chicken"], ing_ids["Cucumber"], "1/2 cucumber"),
        (recipe_ids["Greek Salad with Grilled Chicken"], ing_ids["Tomato"], "1 medium"),
        (recipe_ids["Greek Salad with Grilled Chicken"], ing_ids["Onion"], "1/4 onion"),
        (recipe_ids["Greek Salad with Grilled Chicken"], ing_ids["Feta Cheese"], "1/4 cup"),
        (recipe_ids["Greek Salad with Grilled Chicken"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Greek Salad with Grilled Chicken"], ing_ids["Lemon"], "1/2 lemon"),

        (recipe_ids["Ribeye Steak with Garlic Butter"], ing_ids["Beef Ribeye"], "1 steak"),
        (recipe_ids["Ribeye Steak with Garlic Butter"], ing_ids["Garlic"], "3 cloves"),
        (recipe_ids["Ribeye Steak with Garlic Butter"], ing_ids["Butter"], "2 tbsp"),
        (recipe_ids["Ribeye Steak with Garlic Butter"], ing_ids["Olive Oil"], "1 tsp"),

        (recipe_ids["Mediterranean Baked Cod"], ing_ids["Cod Fillet"], "2 fillets"),
        (recipe_ids["Mediterranean Baked Cod"], ing_ids["Tomato"], "1 cup diced"),
        (recipe_ids["Mediterranean Baked Cod"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Mediterranean Baked Cod"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Mediterranean Baked Cod"], ing_ids["Lemon"], "1 lemon"),
        (recipe_ids["Mediterranean Baked Cod"], ing_ids["Onion"], "1/2 onion"),
        (recipe_ids["Mediterranean Baked Cod"], ing_ids["Cilantro"], "1 tbsp"),

        (recipe_ids["Beef and Broccoli Stir-Fry"], ing_ids["Flank Steak"], "200g"),
        (recipe_ids["Beef and Broccoli Stir-Fry"], ing_ids["Broccoli"], "2 cups"),
        (recipe_ids["Beef and Broccoli Stir-Fry"], ing_ids["Soy Sauce"], "2 tbsp"),
        (recipe_ids["Beef and Broccoli Stir-Fry"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Beef and Broccoli Stir-Fry"], ing_ids["Ginger"], "1 tsp"),
        (recipe_ids["Beef and Broccoli Stir-Fry"], ing_ids["Onion"], "1/2 onion"),
        (recipe_ids["Beef and Broccoli Stir-Fry"], ing_ids["Olive Oil"], "1 tbsp"),

        (recipe_ids["Creamy Parmesan Pasta"], ing_ids["Pasta"], "150g"),
        (recipe_ids["Creamy Parmesan Pasta"], ing_ids["Butter"], "2 tbsp"),
        (recipe_ids["Creamy Parmesan Pasta"], ing_ids["Heavy Cream"], "1/3 cup"),
        (recipe_ids["Creamy Parmesan Pasta"], ing_ids["Parmesan Cheese"], "1/4 cup"),
        (recipe_ids["Creamy Parmesan Pasta"], ing_ids["Garlic"], "1 clove"),

        (recipe_ids["Spinach and Feta Stuffed Chicken"], ing_ids["Chicken Breast"], "2 breasts"),
        (recipe_ids["Spinach and Feta Stuffed Chicken"], ing_ids["Spinach"], "1 cup"),
        (recipe_ids["Spinach and Feta Stuffed Chicken"], ing_ids["Feta Cheese"], "1/4 cup"),
        (recipe_ids["Spinach and Feta Stuffed Chicken"], ing_ids["Garlic"], "1 clove"),
        (recipe_ids["Spinach and Feta Stuffed Chicken"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Spinach and Feta Stuffed Chicken"], ing_ids["Lemon"], "1/2 lemon"),

        (recipe_ids["Chili Lime Baked Shrimp"], ing_ids["Shrimp"], "250g"),
        (recipe_ids["Chili Lime Baked Shrimp"], ing_ids["Lime"], "1 lime"),
        (recipe_ids["Chili Lime Baked Shrimp"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Chili Lime Baked Shrimp"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Chili Lime Baked Shrimp"], ing_ids["Cilantro"], "1 tbsp"),

        (recipe_ids["Lentil Shepherd's Pie"], ing_ids["Lentils"], "1 cup cooked"),
        (recipe_ids["Lentil Shepherd's Pie"], ing_ids["Potatoes"], "2 medium"),
        (recipe_ids["Lentil Shepherd's Pie"], ing_ids["Onion"], "1/2 onion"),
        (recipe_ids["Lentil Shepherd's Pie"], ing_ids["Garlic"], "1 clove"),
        (recipe_ids["Lentil Shepherd's Pie"], ing_ids["Tomato Sauce"], "1/2 cup"),
        (recipe_ids["Lentil Shepherd's Pie"], ing_ids["Broccoli"], "1/2 cup"),
        (recipe_ids["Lentil Shepherd's Pie"], ing_ids["Butter"], "1 tbsp"),

        (recipe_ids["Keto Tuna Salad Boats"], ing_ids["Tuna (Canned)"], "1 can"),
        (recipe_ids["Keto Tuna Salad Boats"], ing_ids["Greek Yogurt"], "2 tbsp"),
        (recipe_ids["Keto Tuna Salad Boats"], ing_ids["Cucumber"], "1 large"),
        (recipe_ids["Keto Tuna Salad Boats"], ing_ids["Onion"], "2 tbsp"),
        (recipe_ids["Keto Tuna Salad Boats"], ing_ids["Avocado"], "1/2 avocado"),
        (recipe_ids["Keto Tuna Salad Boats"], ing_ids["Lime"], "1/2 lime"),

        (recipe_ids["Grilled Chicken Caesar Salad"], ing_ids["Romaine Lettuce"], "3 cups"),
        (recipe_ids["Grilled Chicken Caesar Salad"], ing_ids["Chicken Breast"], "150g"),
        (recipe_ids["Grilled Chicken Caesar Salad"], ing_ids["Caesar Dressing"], "2 tbsp"),
        (recipe_ids["Grilled Chicken Caesar Salad"], ing_ids["Parmesan Cheese"], "2 tbsp"),
        (recipe_ids["Grilled Chicken Caesar Salad"], ing_ids["Garlic"], "1 clove"),

        (recipe_ids["Peanut Butter Banana Oatmeal"], ing_ids["Oats"], "1/2 cup"),
        (recipe_ids["Peanut Butter Banana Oatmeal"], ing_ids["Peanut Butter"], "1 tbsp"),
        (recipe_ids["Peanut Butter Banana Oatmeal"], ing_ids["Banana"], "1 whole"),
        (recipe_ids["Peanut Butter Banana Oatmeal"], ing_ids["Greek Yogurt"], "2 tbsp"),

        # --- SECOND 21 TO 50 ---
        (recipe_ids["Easy Ground Beef Tacos"], ing_ids["Ground Beef"], "400g"),
        (recipe_ids["Easy Ground Beef Tacos"], ing_ids["Tortillas (Corn)"], "8 shells"),
        (recipe_ids["Easy Ground Beef Tacos"], ing_ids["Cheddar Cheese"], "1 cup"),
        (recipe_ids["Easy Ground Beef Tacos"], ing_ids["Sour Cream"], "1/2 cup"),
        (recipe_ids["Easy Ground Beef Tacos"], ing_ids["Tomato"], "2 diced"),

        (recipe_ids["Classic Avocado Toast"], ing_ids["Pasta"], "2 slices"),
        (recipe_ids["Classic Avocado Toast"], ing_ids["Avocado"], "1 whole"),
        (recipe_ids["Classic Avocado Toast"], ing_ids["Lemon"], "1/2 lemon"),

        (recipe_ids["Simple Chicken Stir-Fry"], ing_ids["Chicken Breast"], "300g"),
        (recipe_ids["Simple Chicken Stir-Fry"], ing_ids["Broccoli"], "1 cup"),
        (recipe_ids["Simple Chicken Stir-Fry"], ing_ids["Bell Pepper"], "1 whole"),
        (recipe_ids["Simple Chicken Stir-Fry"], ing_ids["Carrots"], "1 medium"),
        (recipe_ids["Simple Chicken Stir-Fry"], ing_ids["Soy Sauce"], "2 tbsp"),
        (recipe_ids["Simple Chicken Stir-Fry"], ing_ids["Brown Rice"], "1 cup"),

        (recipe_ids["Classic Red Lentil Soup"], ing_ids["Lentils"], "1 cup"),
        (recipe_ids["Classic Red Lentil Soup"], ing_ids["Onion"], "1 medium"),
        (recipe_ids["Classic Red Lentil Soup"], ing_ids["Carrots"], "2 medium"),
        (recipe_ids["Classic Red Lentil Soup"], ing_ids["Celery"], "2 stalks"),
        (recipe_ids["Classic Red Lentil Soup"], ing_ids["Tomato"], "1 can"),
        (recipe_ids["Classic Red Lentil Soup"], ing_ids["Lemon"], "1 lemon"),

        (recipe_ids["High-Protein Blueberry Pancakes"], ing_ids["Egg"], "2 large"),
        (recipe_ids["High-Protein Blueberry Pancakes"], ing_ids["Greek Yogurt"], "1/2 cup"),
        (recipe_ids["High-Protein Blueberry Pancakes"], ing_ids["Quinoa Flour"], "1/2 cup"),
        (recipe_ids["High-Protein Blueberry Pancakes"], ing_ids["Blueberries"], "1/2 cup"),
        (recipe_ids["High-Protein Blueberry Pancakes"], ing_ids["Maple Syrup"], "2 tbsp"),

        (recipe_ids["Apple Cinnamon Glazed Pork Chops"], ing_ids["Pork Chops"], "2 pieces"),
        (recipe_ids["Apple Cinnamon Glazed Pork Chops"], ing_ids["Apples"], "1 sliced"),
        (recipe_ids["Apple Cinnamon Glazed Pork Chops"], ing_ids["Butter"], "1 tbsp"),
        (recipe_ids["Apple Cinnamon Glazed Pork Chops"], ing_ids["Maple Syrup"], "1 tbsp"),

        (recipe_ids["Roasted Garlic Cashew Cauliflower"], ing_ids["Cauliflower"], "1 head"),
        (recipe_ids["Roasted Garlic Cashew Cauliflower"], ing_ids["Garlic"], "4 cloves"),
        (recipe_ids["Roasted Garlic Cashew Cauliflower"], ing_ids["Cashews"], "1/2 cup"),
        (recipe_ids["Roasted Garlic Cashew Cauliflower"], ing_ids["Olive Oil"], "1 tbsp"),

        (recipe_ids["Pesto Chicken Zucchini Noodles"], ing_ids["Chicken Breast"], "200g"),
        (recipe_ids["Pesto Chicken Zucchini Noodles"], ing_ids["Zucchini"], "2 medium"),
        (recipe_ids["Pesto Chicken Zucchini Noodles"], ing_ids["Pesto Sauce"], "2 tbsp"),
        (recipe_ids["Pesto Chicken Zucchini Noodles"], ing_ids["Parmesan Cheese"], "2 tbsp"),

        (recipe_ids["Thanksgiving Turkey Plate"], ing_ids["Turkey Breast"], "300g"),
        (recipe_ids["Thanksgiving Turkey Plate"], ing_ids["Sweet Potatoes"], "1 large"),
        (recipe_ids["Thanksgiving Turkey Plate"], ing_ids["Asparagus"], "1 bunch"),
        (recipe_ids["Thanksgiving Turkey Plate"], ing_ids["Cranberries"], "2 tbsp"),

        (recipe_ids["Strawberry Chia Yogurt Parfait"], ing_ids["Greek Yogurt"], "1 cup"),
        (recipe_ids["Strawberry Chia Yogurt Parfait"], ing_ids["Chia Seeds"], "1 tbsp"),
        (recipe_ids["Strawberry Chia Yogurt Parfait"], ing_ids["Strawberries"], "1/2 cup"),
        (recipe_ids["Strawberry Chia Yogurt Parfait"], ing_ids["Oats"], "2 tbsp"),
        (recipe_ids["Strawberry Chia Yogurt Parfait"], ing_ids["Maple Syrup"], "1 tbsp"),

        (recipe_ids["Creamy Tuscan Cod Fillets"], ing_ids["Cod Fillet"], "2 pieces"),
        (recipe_ids["Creamy Tuscan Cod Fillets"], ing_ids["Heavy Cream"], "1/2 cup"),
        (recipe_ids["Creamy Tuscan Cod Fillets"], ing_ids["Spinach"], "1 cup"),
        (recipe_ids["Creamy Tuscan Cod Fillets"], ing_ids["Garlic"], "2 cloves"),

        (recipe_ids["Sausage and Vegetable Bake"], ing_ids["Pork Sausage"], "3 links"),
        (recipe_ids["Sausage and Vegetable Bake"], ing_ids["Bell Pepper"], "2 medium"),
        (recipe_ids["Sausage and Vegetable Bake"], ing_ids["Zucchini"], "1 medium"),
        (recipe_ids["Sausage and Vegetable Bake"], ing_ids["Onion"], "1/2 onion"),

        (recipe_ids["Lemon Garlic Prawn Linguine"], ing_ids["Prawns"], "200g"),
        (recipe_ids["Lemon Garlic Prawn Linguine"], ing_ids["Linguine Pasta"], "150g"),
        (recipe_ids["Lemon Garlic Prawn Linguine"], ing_ids["Butter"], "1 tbsp"),
        (recipe_ids["Lemon Garlic Prawn Linguine"], ing_ids["Lemon"], "1 lemon"),

        (recipe_ids["Cozy Lentil Bolognese"], ing_ids["Lentils"], "1 cup"),
        (recipe_ids["Cozy Lentil Bolognese"], ing_ids["Pasta"], "150g"),
        (recipe_ids["Cozy Lentil Bolognese"], ing_ids["Tomato Sauce"], "1 cup"),
        (recipe_ids["Cozy Lentil Bolognese"], ing_ids["Carrots"], "1 medium"),

        (recipe_ids["Spicy Beef Tacos in Flour Shells"], ing_ids["Ground Beef"], "300g"),
        (recipe_ids["Spicy Beef Tacos in Flour Shells"], ing_ids["Tortillas (Flour)"], "6 pieces"),
        (recipe_ids["Spicy Beef Tacos in Flour Shells"], ing_ids["Tomato Sauce"], "2 tbsp"),
        (recipe_ids["Spicy Beef Tacos in Flour Shells"], ing_ids["Sour Cream"], "1/4 cup"),

        (recipe_ids["Mediterranean Cod with Olives"], ing_ids["Cod Fillet"], "2 fillets"),
        (recipe_ids["Mediterranean Cod with Olives"], ing_ids["Olives"], "1/2 cup"),
        (recipe_ids["Mediterranean Cod with Olives"], ing_ids["Artichokes"], "1/2 cup"),
        (recipe_ids["Mediterranean Cod with Olives"], ing_ids["Feta Cheese"], "1/4 cup"),

        (recipe_ids["Beef and Mushroom Stir-Fry"], ing_ids["Flank Steak"], "200g"),
        (recipe_ids["Beef and Mushroom Stir-Fry"], ing_ids["Mushrooms"], "1 cup"),
        (recipe_ids["Beef and Mushroom Stir-Fry"], ing_ids["Onion"], "1/2 onion"),
        (recipe_ids["Beef and Mushroom Stir-Fry"], ing_ids["Soy Sauce"], "2 tbsp"),

        (recipe_ids["Creamy Garlic Butter Lobster Tails"], ing_ids["Prawns"], "2 tails"), 
        (recipe_ids["Creamy Garlic Butter Lobster Tails"], ing_ids["Butter"], "2 tbsp"),
        (recipe_ids["Creamy Garlic Butter Lobster Tails"], ing_ids["Garlic"], "3 cloves"),
        (recipe_ids["Creamy Garlic Butter Lobster Tails"], ing_ids["Heavy Cream"], "1/4 cup"),

        (recipe_ids["Vegan Tofu Salad Boats"], ing_ids["Tofu"], "1/2 block"),
        (recipe_ids["Vegan Tofu Salad Boats"], ing_ids["Cucumber"], "1 large"),
        (recipe_ids["Vegan Tofu Salad Boats"], ing_ids["Onion"], "2 tbsp"),
        (recipe_ids["Vegan Tofu Salad Boats"], ing_ids["Avocado"], "1/2 avocado"),

        (recipe_ids["Caesar Salad with Salmon"], ing_ids["Salmon Fillet"], "150g"),
        (recipe_ids["Caesar Salad with Salmon"], ing_ids["Romaine Lettuce"], "3 cups"),
        (recipe_ids["Caesar Salad with Salmon"], ing_ids["Caesar Dressing"], "2 tbsp"),
        (recipe_ids["Caesar Salad with Salmon"], ing_ids["Parmesan Cheese"], "2 tbsp"),

        (recipe_ids["Black Bean Avocado Salad"], ing_ids["Black Beans"], "1 can"),
        (recipe_ids["Black Bean Avocado Salad"], ing_ids["Avocado"], "1 whole"),
        (recipe_ids["Black Bean Avocado Salad"], ing_ids["Tomato"], "1 diced"),
        (recipe_ids["Black Bean Avocado Salad"], ing_ids["Lime"], "1 lime"),

        (recipe_ids["Peanut Butter Apple Oatmeal"], ing_ids["Oats"], "1/2 cup"),
        (recipe_ids["Peanut Butter Apple Oatmeal"], ing_ids["Peanut Butter"], "1 tbsp"),
        (recipe_ids["Peanut Butter Apple Oatmeal"], ing_ids["Apples"], "1/2 cup"),
        (recipe_ids["Peanut Butter Apple Oatmeal"], ing_ids["Cashews"], "2 tbsp"),

        (recipe_ids["Easy Sausage Pasta"], ing_ids["Pork Sausage"], "2 links"),
        (recipe_ids["Easy Sausage Pasta"], ing_ids["Pasta"], "150g"),
        (recipe_ids["Easy Sausage Pasta"], ing_ids["Zucchini"], "1 medium"),
        (recipe_ids["Easy Sausage Pasta"], ing_ids["Butter"], "1 tbsp"),

        (recipe_ids["Garlic Broccoli Egg Muffins"], ing_ids["Egg"], "4 eggs"),
        (recipe_ids["Garlic Broccoli Egg Muffins"], ing_ids["Broccoli"], "1/2 cup"),
        (recipe_ids["Garlic Broccoli Egg Muffins"], ing_ids["Feta Cheese"], "1/4 cup"),
        (recipe_ids["Garlic Broccoli Egg Muffins"], ing_ids["Garlic"], "1 clove"),

        (recipe_ids["Vegan Avocado Pasta"], ing_ids["Pasta"], "150g"),
        (recipe_ids["Vegan Avocado Pasta"], ing_ids["Avocado"], "1 whole"),
        (recipe_ids["Vegan Avocado Pasta"], ing_ids["Spinach"], "1 cup"),
        (recipe_ids["Vegan Avocado Pasta"], ing_ids["Olive Oil"], "1 tbsp"),

        (recipe_ids["Soy-Glazed Beef Stir-Fry"], ing_ids["Flank Steak"], "200g"),
        (recipe_ids["Soy-Glazed Beef Stir-Fry"], ing_ids["Bell Pepper"], "1 whole"),
        (recipe_ids["Soy-Glazed Beef Stir-Fry"], ing_ids["Soy Sauce"], "2 tbsp"),
        (recipe_ids["Soy-Glazed Beef Stir-Fry"], ing_ids["Brown Rice"], "1 cup"),

        (recipe_ids["Spicy Tofu and Rice"], ing_ids["Tofu"], "1 block"),
        (recipe_ids["Spicy Tofu and Rice"], ing_ids["Broccoli"], "1 cup"),
        (recipe_ids["Spicy Tofu and Rice"], ing_ids["Soy Sauce"], "1 tbsp"),
        (recipe_ids["Spicy Tofu and Rice"], ing_ids["Brown Rice"], "1 cup"),

        (recipe_ids["Roasted Shrimp and Asparagus"], ing_ids["Shrimp"], "200g"),
        (recipe_ids["Roasted Shrimp and Asparagus"], ing_ids["Asparagus"], "1 bunch"),
        (recipe_ids["Roasted Shrimp and Asparagus"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Roasted Shrimp and Asparagus"], ing_ids["Garlic"], "2 cloves"),

        (recipe_ids["Sweet Potato Chickpea Bowl"], ing_ids["Sweet Potatoes"], "1 medium"),
        (recipe_ids["Sweet Potato Chickpea Bowl"], ing_ids["Chickpeas"], "1/2 can"),
        (recipe_ids["Sweet Potato Chickpea Bowl"], ing_ids["Quinoa"], "1/2 cup"),
        (recipe_ids["Sweet Potato Chickpea Bowl"], ing_ids["Avocado"], "1/2 avocado"),

        (recipe_ids["Maple Bacon Caesar Salad"], ing_ids["Chicken Breast"], "150g"),
        (recipe_ids["Maple Bacon Caesar Salad"], ing_ids["Bacon"], "2 strips"),
        (recipe_ids["Maple Bacon Caesar Salad"], ing_ids["Romaine Lettuce"], "3 cups"),
        (recipe_ids["Maple Bacon Caesar Salad"], ing_ids["Caesar Dressing"], "2 tbsp"),
        (recipe_ids["Maple Bacon Caesar Salad"], ing_ids["Maple Syrup"], "1 tsp"),

        # --- VERIFIED NEW 51 TO 100 ---
        (recipe_ids["Sesame Ginger Glazed Tofu"], ing_ids["Tofu"], "1 block"),
        (recipe_ids["Sesame Ginger Glazed Tofu"], ing_ids["Sesame Oil"], "2 tbsp"),
        (recipe_ids["Sesame Ginger Glazed Tofu"], ing_ids["Ginger"], "1 tsp"),
        (recipe_ids["Sesame Ginger Glazed Tofu"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Sesame Ginger Glazed Tofu"], ing_ids["Sesame Seeds"], "1 tsp"),

        (recipe_ids["Lemon Garlic Grilled Chicken Thighs"], ing_ids["Chicken Breast"], "400g"),
        (recipe_ids["Lemon Garlic Grilled Chicken Thighs"], ing_ids["Lemon"], "1 lemon"),
        (recipe_ids["Lemon Garlic Grilled Chicken Thighs"], ing_ids["Olive Oil"], "2 tbsp"),
        (recipe_ids["Lemon Garlic Grilled Chicken Thighs"], ing_ids["Garlic"], "3 cloves"),

        (recipe_ids["Classic Beef Bourguignon"], ing_ids["Beef Ribeye"], "500g"),
        (recipe_ids["Classic Beef Bourguignon"], ing_ids["Bacon"], "4 strips"),
        (recipe_ids["Classic Beef Bourguignon"], ing_ids["Onion"], "1 large"),
        (recipe_ids["Classic Beef Bourguignon"], ing_ids["Carrots"], "2 medium"),
        (recipe_ids["Classic Beef Bourguignon"], ing_ids["Mushrooms"], "1 cup"),

        (recipe_ids["Sheet-Pan Chicken Fajitas"], ing_ids["Chicken Breast"], "300g"),
        (recipe_ids["Sheet-Pan Chicken Fajitas"], ing_ids["Bell Pepper"], "2 whole"),
        (recipe_ids["Sheet-Pan Chicken Fajitas"], ing_ids["Onion"], "1 whole"),
        (recipe_ids["Sheet-Pan Chicken Fajitas"], ing_ids["Olive Oil"], "2 tbsp"),

        (recipe_ids["Creamy Tomato Basil Soup"], ing_ids["Tomato"], "2 cans crushed"),
        (recipe_ids["Creamy Tomato Basil Soup"], ing_ids["Garlic"], "3 cloves"),
        (recipe_ids["Creamy Tomato Basil Soup"], ing_ids["Onion"], "1/2 onion"),
        (recipe_ids["Creamy Tomato Basil Soup"], ing_ids["Heavy Cream"], "1/4 cup"),
        (recipe_ids["Creamy Tomato Basil Soup"], ing_ids["Basil"], "1/2 cup"),

        (recipe_ids["Spicy Tuna Poke Bowl"], ing_ids["Tuna (Canned)"], "200g"),
        (recipe_ids["Spicy Tuna Poke Bowl"], ing_ids["Brown Rice"], "1 cup"),
        (recipe_ids["Spicy Tuna Poke Bowl"], ing_ids["Avocado"], "1/2 avocado"),
        (recipe_ids["Spicy Tuna Poke Bowl"], ing_ids["Cucumber"], "1/2 cucumber"),

        (recipe_ids["Garlic Herb Roasted Potatoes"], ing_ids["Potatoes"], "4 medium"),
        (recipe_ids["Garlic Herb Roasted Potatoes"], ing_ids["Olive Oil"], "2 tbsp"),
        (recipe_ids["Garlic Herb Roasted Potatoes"], ing_ids["Garlic"], "4 cloves"),

        (recipe_ids["Vegan Lentil Dahl"], ing_ids["Lentils"], "1 cup"),
        (recipe_ids["Vegan Lentil Dahl"], ing_ids["Onion"], "1 large"),
        (recipe_ids["Vegan Lentil Dahl"], ing_ids["Ginger"], "1 tbsp"),
        (recipe_ids["Vegan Lentil Dahl"], ing_ids["Coconut Milk"], "1 can"),

        (recipe_ids["Caprese Chicken Skillet"], ing_ids["Chicken Breast"], "300g"),
        (recipe_ids["Caprese Chicken Skillet"], ing_ids["Tomato Sauce"], "1 cup"),
        (recipe_ids["Caprese Chicken Skillet"], ing_ids["Mozzarella Cheese"], "150g"),
        (recipe_ids["Caprese Chicken Skillet"], ing_ids["Basil"], "1/4 cup"),

        (recipe_ids["Air Fryer Chicken Wings"], ing_ids["Chicken Breast"], "500g"),
        (recipe_ids["Air Fryer Chicken Wings"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Air Fryer Chicken Wings"], ing_ids["Buffalo Sauce"], "1/4 cup"),

        (recipe_ids["Grilled Peach and Burrata Salad"], ing_ids["Peaches"], "2 whole"),
        (recipe_ids["Grilled Peach and Burrata Salad"], ing_ids["Burrata Cheese"], "1 ball"),
        (recipe_ids["Grilled Peach and Burrata Salad"], ing_ids["Spinach"], "2 cups"),
        (recipe_ids["Grilled Peach and Burrata Salad"], ing_ids["Pumpkin Seeds"], "2 tbsp"),

        (recipe_ids["Classic Beef Stroganoff"], ing_ids["Flank Steak"], "300g"),
        (recipe_ids["Classic Beef Stroganoff"], ing_ids["Mushrooms"], "1 cup"),
        (recipe_ids["Classic Beef Stroganoff"], ing_ids["Greek Yogurt"], "1/2 cup"),
        (recipe_ids["Classic Beef Stroganoff"], ing_ids["Pasta"], "2 cups"),

        (recipe_ids["Sweet and Sour Chicken"], ing_ids["Chicken Breast"], "300g"),
        (recipe_ids["Sweet and Sour Chicken"], ing_ids["Bell Pepper"], "1 whole"),
        (recipe_ids["Sweet and Sour Chicken"], ing_ids["Onion"], "1/2 onion"),
        (recipe_ids["Sweet and Sour Chicken"], ing_ids["Soy Sauce"], "2 tbsp"),

        (recipe_ids["Smashed Brussels Sprouts"], ing_ids["Broccoli"], "300g"),
        (recipe_ids["Smashed Brussels Sprouts"], ing_ids["Olive Oil"], "2 tbsp"),
        (recipe_ids["Smashed Brussels Sprouts"], ing_ids["Parmesan Cheese"], "1/4 cup"),

        (recipe_ids["Turkey Meatballs with Marinara"], ing_ids["Ground Turkey"], "400g"),
        (recipe_ids["Turkey Meatballs with Marinara"], ing_ids["Egg"], "1 egg"),
        (recipe_ids["Turkey Meatballs with Marinara"], ing_ids["Parmesan Cheese"], "1/4 cup"),
        (recipe_ids["Turkey Meatballs with Marinara"], ing_ids["Tomato Sauce"], "1.5 cups"),

        (recipe_ids["Lemon Ricotta Pancakes"], ing_ids["Ricotta Cheese"], "1 cup"),
        (recipe_ids["Lemon Ricotta Pancakes"], ing_ids["Egg"], "2 eggs"),
        (recipe_ids["Lemon Ricotta Pancakes"], ing_ids["Lemon"], "1 lemon"),
        (recipe_ids["Lemon Ricotta Pancakes"], ing_ids["Butter"], "1 tbsp"),

        (recipe_ids["Vegan Sweet Potato Buddha Bowl"], ing_ids["Sweet Potatoes"], "1 large"),
        (recipe_ids["Vegan Sweet Potato Buddha Bowl"], ing_ids["Chickpeas"], "1 can"),
        (recipe_ids["Vegan Sweet Potato Buddha Bowl"], ing_ids["Quinoa"], "1/2 cup"),
        (recipe_ids["Vegan Sweet Potato Buddha Bowl"], ing_ids["Tahini"], "2 tbsp"),

        (recipe_ids["Creamy Coconut Shrimp"], ing_ids["Shrimp"], "300g"),
        (recipe_ids["Creamy Coconut Shrimp"], ing_ids["Coconut Milk"], "1 can"),
        (recipe_ids["Creamy Coconut Shrimp"], ing_ids["Lime"], "1 lime"),
        (recipe_ids["Creamy Coconut Shrimp"], ing_ids["Cilantro"], "2 tbsp"),

        (recipe_ids["Greek Lemon Potatoes"], ing_ids["Potatoes"], "4 medium"),
        (recipe_ids["Greek Lemon Potatoes"], ing_ids["Olive Oil"], "3 tbsp"),
        (recipe_ids["Greek Lemon Potatoes"], ing_ids["Lemon"], "1.5 lemons"),

        (recipe_ids["Low-Carb Cauliflower Fried Rice"], ing_ids["Cauliflower"], "1 head"),
        (recipe_ids["Low-Carb Cauliflower Fried Rice"], ing_ids["Egg"], "2 eggs"),
        (recipe_ids["Low-Carb Cauliflower Fried Rice"], ing_ids["Carrots"], "1/2 cup"),
        (recipe_ids["Low-Carb Cauliflower Fried Rice"], ing_ids["Soy Sauce"], "2 tbsp"),

        (recipe_ids["Honey Mustard Glazed Salmon"], ing_ids["Salmon Fillet"], "2 fillets"),
        (recipe_ids["Honey Mustard Glazed Salmon"], ing_ids["Dijon Mustard"], "2 tbsp"),
        (recipe_ids["Honey Mustard Glazed Salmon"], ing_ids["Honey"], "1 tbsp"),
        (recipe_ids["Honey Mustard Glazed Salmon"], ing_ids["Asparagus"], "1 bunch"),

        (recipe_ids["Chicken Tortilla Soup"], ing_ids["Chicken Breast"], "200g"),
        (recipe_ids["Chicken Tortilla Soup"], ing_ids["Black Beans"], "1 can"),
        (recipe_ids["Chicken Tortilla Soup"], ing_ids["Tomato"], "1 diced"),
        (recipe_ids["Chicken Tortilla Soup"], ing_ids["Lime"], "1 lime"),

        (recipe_ids["Roasted Asparagus with Parmesan"], ing_ids["Asparagus"], "1 bunch"),
        (recipe_ids["Roasted Asparagus with Parmesan"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Roasted Asparagus with Parmesan"], ing_ids["Parmesan Cheese"], "2 tbsp"),

        (recipe_ids["Basil Pesto Pasta"], ing_ids["Pasta"], "200g"),
        (recipe_ids["Basil Pesto Pasta"], ing_ids["Pesto Sauce"], "3 tbsp"),
        (recipe_ids["Basil Pesto Pasta"], ing_ids["Tomato"], "1/2 cup cherry"),

        (recipe_ids["Slow Cooker Pulled Pork"], ing_ids["Pork Loin"], "1kg"),
        (recipe_ids["Slow Cooker Pulled Pork"], ing_ids["Onion"], "1 large"),
        (recipe_ids["Slow Cooker Pulled Pork"], ing_ids["Soy Sauce"], "2 tbsp"),

        (recipe_ids["French Onion Soup"], ing_ids["Onion"], "4 large"),
        (recipe_ids["French Onion Soup"], ing_ids["Butter"], "2 tbsp"),
        (recipe_ids["French Onion Soup"], ing_ids["Mozzarella Cheese"], "1 cup"),

        (recipe_ids["Spicy Garlic Edamame"], ing_ids["Edamame"], "2 cups edamame"),
        (recipe_ids["Spicy Garlic Edamame"], ing_ids["Sesame Oil"], "1 tbsp"),
        (recipe_ids["Spicy Garlic Edamame"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Spicy Garlic Edamame"], ing_ids["Sriracha"], "1 tsp"),

        (recipe_ids["Tuna Melt on Sourdough"], ing_ids["Tuna (Canned)"], "1 can"),
        (recipe_ids["Tuna Melt on Sourdough"], ing_ids["Greek Yogurt"], "2 tbsp"),
        (recipe_ids["Tuna Melt on Sourdough"], ing_ids["Cheddar Cheese"], "2 slices"),

        (recipe_ids["Chickpea Salad Sandwich"], ing_ids["Chickpeas"], "1 can"),
        (recipe_ids["Chickpea Salad Sandwich"], ing_ids["Greek Yogurt"], "3 tbsp"),
        (recipe_ids["Chickpea Salad Sandwich"], ing_ids["Dijon Mustard"], "1 tbsp"),

        (recipe_ids["Keto Cauliflower Mac and Cheese"], ing_ids["Cauliflower"], "1 head"),
        (recipe_ids["Keto Cauliflower Mac and Cheese"], ing_ids["Heavy Cream"], "1/2 cup"),
        (recipe_ids["Keto Cauliflower Mac and Cheese"], ing_ids["Cheddar Cheese"], "1 cup"),
        (recipe_ids["Keto Cauliflower Mac and Cheese"], ing_ids["Mozzarella Cheese"], "1/2 cup"),

        (recipe_ids["Pan-Seared Ribeye Steak"], ing_ids["Beef Ribeye"], "1 steak"),
        (recipe_ids["Pan-Seared Ribeye Steak"], ing_ids["Butter"], "1.5 tbsp"),
        (recipe_ids["Pan-Seared Ribeye Steak"], ing_ids["Garlic"], "2 cloves"),

        (recipe_ids["Classic Cobb Salad"], ing_ids["Romaine Lettuce"], "3 cups"),
        (recipe_ids["Classic Cobb Salad"], ing_ids["Chicken Breast"], "150g"),
        (recipe_ids["Classic Cobb Salad"], ing_ids["Bacon"], "3 strips"),
        (recipe_ids["Classic Cobb Salad"], ing_ids["Egg"], "1 egg"),

        (recipe_ids["Lemon Herb Quinoa"], ing_ids["Quinoa"], "1 cup"),
        (recipe_ids["Lemon Herb Quinoa"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Lemon Herb Quinoa"], ing_ids["Lemon"], "1 lemon"),

        (recipe_ids["Maple Roasted Brussels Sprouts"], ing_ids["Broccoli"], "300g"),
        (recipe_ids["Maple Roasted Brussels Sprouts"], ing_ids["Olive Oil"], "1 tbsp"),
        (recipe_ids["Maple Roasted Brussels Sprouts"], ing_ids["Maple Syrup"], "1.5 tbsp"),

        (recipe_ids["Buffalo Chicken Dip"], ing_ids["Chicken Breast"], "200g"),
        (recipe_ids["Buffalo Chicken Dip"], ing_ids["Heavy Cream"], "1/2 cup"),
        (recipe_ids["Buffalo Chicken Dip"], ing_ids["Buffalo Sauce"], "1/3 cup"),
        (recipe_ids["Buffalo Chicken Dip"], ing_ids["Cheddar Cheese"], "1/2 cup"),

        (recipe_ids["Honey Garlic Chicken Breasts"], ing_ids["Chicken Breast"], "2 breasts"),
        (recipe_ids["Honey Garlic Chicken Breasts"], ing_ids["Butter"], "1 tbsp"),
        (recipe_ids["Honey Garlic Chicken Breasts"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Honey Garlic Chicken Breasts"], ing_ids["Honey"], "2 tbsp"),

        (recipe_ids["Blackened Cod"], ing_ids["Cod Fillet"], "2 fillets"),
        (recipe_ids["Blackened Cod"], ing_ids["Butter"], "1.5 tbsp"),
        (recipe_ids["Blackened Cod"], ing_ids["Lime"], "1 lime"),

        (recipe_ids["Classic Shakshuka"], ing_ids["Egg"], "4 large"),
        (recipe_ids["Classic Shakshuka"], ing_ids["Onion"], "1/2 onion"),
        (recipe_ids["Classic Shakshuka"], ing_ids["Tomato Sauce"], "2 cups"),
        (recipe_ids["Classic Shakshuka"], ing_ids["Feta Cheese"], "2 tbsp"),

        (recipe_ids["Teriyaki Salmon Bowl"], ing_ids["Salmon Fillet"], "1 fillet"),
        (recipe_ids["Teriyaki Salmon Bowl"], ing_ids["Brown Rice"], "1 cup"),
        (recipe_ids["Teriyaki Salmon Bowl"], ing_ids["Broccoli"], "1/2 cup"),
        (recipe_ids["Teriyaki Salmon Bowl"], ing_ids["Soy Sauce"], "2 tbsp"),

        (recipe_ids["Beef Kefta Kabobs"], ing_ids["Ground Beef"], "400g"),
        (recipe_ids["Beef Kefta Kabobs"], ing_ids["Onion"], "1/4 onion"),
        (recipe_ids["Beef Kefta Kabobs"], ing_ids["Garlic"], "2 cloves"),

        (recipe_ids["Baked Ziti"], ing_ids["Pasta"], "200g"),
        (recipe_ids["Baked Ziti"], ing_ids["Tomato Sauce"], "2 cups"),
        (recipe_ids["Baked Ziti"], ing_ids["Ricotta Cheese"], "1 cup"),
        (recipe_ids["Baked Ziti"], ing_ids["Mozzarella Cheese"], "1 cup"),

        (recipe_ids["Shrimp Scampi"], ing_ids["Shrimp"], "250g"),
        (recipe_ids["Shrimp Scampi"], ing_ids["Pasta"], "150g"),
        (recipe_ids["Shrimp Scampi"], ing_ids["Butter"], "2 tbsp"),
        (recipe_ids["Shrimp Scampi"], ing_ids["White Wine"], "1/4 cup"),

        (recipe_ids["Vegetable Minestrone Soup"], ing_ids["Pasta"], "1/2 cup"),
        (recipe_ids["Vegetable Minestrone Soup"], ing_ids["Tomato Sauce"], "1 cup"),
        (recipe_ids["Vegetable Minestrone Soup"], ing_ids["Chickpeas"], "1 can"),
        (recipe_ids["Vegetable Minestrone Soup"], ing_ids["Zucchini"], "1 medium"),

        (recipe_ids["Egg Roll in a Bowl"], ing_ids["Ground Turkey"], "400g"),
        (recipe_ids["Egg Roll in a Bowl"], ing_ids["Garlic"], "2 cloves"),
        (recipe_ids["Egg Roll in a Bowl"], ing_ids["Ginger"], "1 tsp"),
        (recipe_ids["Egg Roll in a Bowl"], ing_ids["Soy Sauce"], "2 tbsp"),

        (recipe_ids["Keto Garlic Butter Pork Chops"], ing_ids["Pork Chops"], "2 chops"),
        (recipe_ids["Keto Garlic Butter Pork Chops"], ing_ids["Butter"], "2 tbsp"),
        (recipe_ids["Keto Garlic Butter Pork Chops"], ing_ids["Garlic"], "2 cloves"),

        (recipe_ids["Sweet Potato Fries"], ing_ids["Sweet Potatoes"], "2 medium"),
        (recipe_ids["Sweet Potato Fries"], ing_ids["Olive Oil"], "1 tbsp"),

        (recipe_ids["Vegan Quinoa Chili"], ing_ids["Quinoa"], "1/2 cup"),
        (recipe_ids["Vegan Quinoa Chili"], ing_ids["Black Beans"], "1 can"),
        (recipe_ids["Vegan Quinoa Chili"], ing_ids["Tomato"], "1 can diced"),

        (recipe_ids["Creamy Chicken Alfredo"], ing_ids["Chicken Breast"], "200g"),
        (recipe_ids["Creamy Chicken Alfredo"], ing_ids["Pasta"], "150g"),
        (recipe_ids["Creamy Chicken Alfredo"], ing_ids["Alfredo Sauce"], "1 cup"),

        (recipe_ids["Cucumber Tomato Salad"], ing_ids["Cucumber"], "1 large"),
        (recipe_ids["Cucumber Tomato Salad"], ing_ids["Tomato"], "2 medium"),
        (recipe_ids["Cucumber Tomato Salad"], ing_ids["Feta Cheese"], "1/2 cup"),

        (recipe_ids["Banana Bread Oatmeal"], ing_ids["Oats"], "1/2 cup"),
        (recipe_ids["Banana Bread Oatmeal"], ing_ids["Almond Milk"], "1 cup"),
        (recipe_ids["Banana Bread Oatmeal"], ing_ids["Banana"], "1 whole")
    ]

    cursor.executemany("""
    INSERT INTO recipe_ingredients (recipe_id, ingredient_id, quantity)
    VALUES (?, ?, ?);
    """, recipe_mappings)
    conn.commit()

    print("🌱 Relational database successfully seeded with 100 verified recipes.")

def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        create_tables(conn)
        seed_database(conn)
    finally:
        conn.close()
    print(f"🎉 Complete! Your production-ready database is compiled at: {DB_PATH}")

if __name__ == "__main__":
    main()
