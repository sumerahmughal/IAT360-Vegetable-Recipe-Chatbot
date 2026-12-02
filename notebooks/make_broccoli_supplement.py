"""Build the modern broccoli supplement in the same format as Sumerah's cleaned dataset.
Recipes were written by Group 15 for this project (with AI drafting help, reviewed by Alyssa Tao),
so the group can share them. Output: broccoli_supplement.csv / .json, and a merged file.
Usage: python make_broccoli_supplement.py <path to data/vegetable_recipes_cleaned.json>
"""
import json, csv, re, sys

R = [
("Garlic Broccoli Stir-Fry", "china",
 ["1 large head broccoli, cut into small florets", "2 tablespoons vegetable oil", "3 cloves garlic, sliced",
  "1 tablespoon soy sauce", "1 teaspoon sugar", "3 tablespoons water", "salt to taste"],
 ["Heat the oil in a wok or large frying pan over high heat.", "Add the garlic and stir for 20 seconds until fragrant.",
  "Add the broccoli and stir-fry for 2 minutes.", "Add the water, cover and steam for 2 minutes until bright green and just tender.",
  "Stir in the soy sauce and sugar, taste, add salt if needed and serve hot."]),
("Roasted Broccoli with Lemon", "american-modern",
 ["1 large head broccoli, cut into florets", "2 tablespoons olive oil", "1/2 teaspoon salt", "1/4 teaspoon black pepper",
  "1 lemon"],
 ["Heat the oven to 220 C (425 F).", "Toss the broccoli with the olive oil, salt and pepper on a baking tray.",
  "Spread the florets out in one layer.", "Roast for 18 to 22 minutes, turning once, until the edges are browned.",
  "Grate a little lemon zest over the top, squeeze on some juice and serve."]),
("Broccoli and Potato Soup", "united-kingdom",
 ["1 tablespoon butter", "1 onion, chopped", "2 medium potatoes, peeled and diced", "1 large head broccoli, chopped",
  "1 litre vegetable stock", "salt and pepper"],
 ["Melt the butter in a large pot over medium heat and cook the onion for 5 minutes until soft.",
  "Add the potatoes and stock, bring to a boil and simmer for 10 minutes.", "Add the broccoli and simmer for 8 more minutes until everything is tender.",
  "Blend until smooth, or mash for a chunkier soup.", "Season with salt and pepper and serve."]),
("Broccoli Pasta with Garlic and Chili", "italy",
 ["250 g pasta", "1 large head broccoli, cut into small florets", "3 tablespoons olive oil", "3 cloves garlic, sliced",
  "1/2 teaspoon chili flakes", "grated parmesan (optional)", "salt"],
 ["Bring a large pot of salted water to a boil and cook the pasta.", "Add the broccoli to the same pot for the last 3 minutes of cooking.",
  "Save half a cup of the cooking water, then drain.", "Warm the olive oil in the empty pot, add the garlic and chili flakes and cook for 1 minute.",
  "Return the pasta and broccoli, add a splash of the cooking water and toss.", "Serve with parmesan if you like."]),
("Broccoli Sabzi", "india",
 ["1 large head broccoli, cut into small florets", "2 tablespoons oil", "1 teaspoon cumin seeds", "1 onion, chopped",
  "1 tomato, chopped", "1/2 teaspoon turmeric", "1 teaspoon ground coriander", "1/2 teaspoon chili powder", "salt"],
 ["Heat the oil in a pan and add the cumin seeds until they sizzle.", "Add the onion and cook until golden.",
  "Add the tomato, turmeric, coriander, chili powder and salt, and cook for 3 minutes until soft.",
  "Add the broccoli and 2 tablespoons of water, cover and cook for 6 to 8 minutes, stirring once or twice.",
  "Serve with rice or roti."]),
("Broccoli Fried Rice", "china",
 ["3 cups cooked rice, cold", "2 tablespoons oil", "2 eggs, beaten", "1 carrot, diced small", "2 cups broccoli florets, chopped small",
  "2 green onions, sliced", "2 tablespoons soy sauce"],
 ["Heat 1 tablespoon oil in a large pan, scramble the eggs and set them aside.", "Add the rest of the oil and stir-fry the carrot and broccoli for 3 minutes.",
  "Add the rice and stir-fry until hot, breaking up any clumps.", "Stir in the soy sauce, the eggs and the green onions.", "Serve hot."]),
("Broccoli and Cheese Bake", "canada",
 ["1 large head broccoli, cut into florets", "2 tablespoons butter", "2 tablespoons flour", "1 cup milk", "1 cup grated cheddar",
  "1/4 cup breadcrumbs", "salt and pepper"],
 ["Heat the oven to 190 C (375 F).", "Boil the broccoli for 3 minutes, drain and put it in a baking dish.",
  "Melt the butter in a pan, stir in the flour and cook for 1 minute.", "Slowly whisk in the milk and stir until thick, then stir in most of the cheese, salt and pepper.",
  "Pour the sauce over the broccoli, top with the rest of the cheese and the breadcrumbs.", "Bake for 20 minutes until bubbling and golden."]),
("Thai-Style Broccoli and Pumpkin Curry", "thailand",
 ["1 tablespoon oil", "2 tablespoons red curry paste", "400 ml coconut milk", "2 cups pumpkin, peeled and cubed",
  "2 cups broccoli florets", "1 capsicum (bell pepper), sliced", "1 tablespoon soy sauce", "1 teaspoon sugar", "fresh basil"],
 ["Heat the oil in a pot and fry the curry paste for 1 minute.", "Stir in the coconut milk and bring to a simmer.",
  "Add the pumpkin and simmer for 10 minutes.", "Add the broccoli and capsicum and simmer for 5 more minutes until tender.",
  "Season with the soy sauce and sugar, add the basil and serve with rice."]),
("Broccoli Frittata", "spain",
 ["6 eggs", "2 tablespoons milk", "2 tablespoons olive oil", "1 small onion, sliced", "2 cups small broccoli florets",
  "1 potato, cooked and sliced", "salt and pepper"],
 ["Heat the oven to 180 C (350 F).", "Beat the eggs with the milk, salt and pepper.",
  "Heat the oil in an ovenproof pan and cook the onion for 4 minutes.", "Add the broccoli and potato and cook for 3 minutes.",
  "Pour in the eggs and cook without stirring for 3 minutes until the edges set.", "Bake for 10 to 12 minutes until the centre is fully set, then slice."]),
("Broccoli Namul (Seasoned Broccoli)", "korea",
 ["1 large head broccoli, cut into bite-size florets", "1 teaspoon sesame oil", "1 clove garlic, minced", "1/2 teaspoon salt",
  "1 teaspoon toasted sesame seeds"],
 ["Blanch the broccoli in boiling salted water for 1 minute.", "Drain and cool it in cold water, then drain well.",
  "Mix with the sesame oil, garlic and salt.", "Sprinkle with sesame seeds and serve as a side dish."]),
("Broccoli and Chickpea Salad", "turkey",
 ["2 cups broccoli florets, chopped small", "1 can chickpeas, drained", "1 cucumber, diced", "1 tomato, diced",
  "3 tablespoons olive oil", "2 tablespoons lemon juice", "1 teaspoon cumin", "fresh parsley", "salt"],
 ["Blanch the broccoli in boiling water for 1 minute, then cool it in cold water and drain.",
  "Put the broccoli, chickpeas, cucumber and tomato in a bowl.", "Whisk the olive oil, lemon juice, cumin and salt.",
  "Pour the dressing over the salad, add parsley and toss."]),
("Broccoli Tacos with Lime Slaw", "mexico",
 ["1 large head broccoli, cut into small florets", "2 tablespoons oil", "1 teaspoon chili powder", "1/2 teaspoon cumin",
  "2 cups shredded cabbage", "1 lime", "8 small corn tortillas", "salt"],
 ["Heat the oven to 220 C (425 F).", "Toss the broccoli with the oil, chili powder, cumin and salt, and roast for 18 minutes.",
  "Mix the cabbage with the juice of the lime and a pinch of salt.", "Warm the tortillas in a dry pan.",
  "Fill the tortillas with the broccoli and top with the slaw."]),
("Steamed Broccoli with Ginger", "japan",
 ["1 large head broccoli, cut into florets", "1 teaspoon fresh ginger, grated", "1 tablespoon soy sauce", "1 teaspoon rice vinegar",
  "1 teaspoon sesame oil"],
 ["Steam the broccoli over boiling water for 4 to 5 minutes until just tender.", "Mix the ginger, soy sauce, rice vinegar and sesame oil.",
  "Pour the dressing over the warm broccoli and serve."]),
("Broccoli, Cauliflower and Carrot Tray Bake", "australia",
 ["2 cups broccoli florets", "2 cups cauliflower florets", "2 carrots, cut into sticks", "3 tablespoons olive oil",
  "1 teaspoon paprika", "salt and pepper"],
 ["Heat the oven to 210 C (410 F).", "Toss all the vegetables with the oil, paprika, salt and pepper.",
  "Spread them on a large tray in one layer.", "Roast for 25 minutes, turning halfway, until tender and browned at the edges."]),
("Broccoli and Tomato Couscous", "morocco",
 ["1 cup couscous", "1 cup boiling vegetable stock", "2 cups broccoli florets, chopped small", "2 tomatoes, diced",
  "2 tablespoons olive oil", "1/2 teaspoon cinnamon", "1 teaspoon cumin", "fresh mint", "salt"],
 ["Pour the boiling stock over the couscous, cover and leave for 5 minutes, then fluff with a fork.",
  "Heat the oil in a pan, add the cumin and cinnamon and cook for 30 seconds.",
  "Add the broccoli and cook for 4 minutes, then add the tomatoes for 1 minute.", "Mix the vegetables into the couscous, add mint and salt and serve."]),
("Broccoli and Eggplant Stir-Fry with Tofu", "china",
 ["200 g firm tofu, cubed", "1 eggplant, cut into cubes", "2 cups broccoli florets", "3 tablespoons oil",
  "2 cloves garlic, minced", "2 tablespoons soy sauce", "1 tablespoon hoisin sauce", "2 tablespoons water"],
 ["Heat 1 tablespoon oil in a pan and brown the tofu on all sides, then set aside.",
  "Add the rest of the oil and cook the eggplant for 6 to 8 minutes until soft.", "Add the garlic and broccoli and stir-fry for 3 minutes.",
  "Stir in the soy sauce, hoisin and water, return the tofu and toss for 1 minute.", "Serve with rice."]),
("Broccoli Pesto", "italy",
 ["2 cups broccoli florets", "1 clove garlic", "1/3 cup olive oil", "1/4 cup grated parmesan", "2 tablespoons pine nuts",
  "1 tablespoon lemon juice", "salt"],
 ["Boil the broccoli for 2 minutes, drain and cool.", "Blend the broccoli, garlic, parmesan, pine nuts and lemon juice.",
  "With the blender running, pour in the olive oil until smooth.", "Season with salt. Use on pasta, toast or potatoes."]),
("Vegan Broccoli and Potato Hash", "american-modern",
 ["2 potatoes, diced small", "2 cups broccoli florets, chopped", "1 capsicum (bell pepper), diced", "1 onion, chopped",
  "3 tablespoons olive oil", "1 teaspoon smoked paprika", "salt and pepper"],
 ["Heat the oil in a large frying pan and add the potatoes.", "Cook for 12 to 15 minutes, stirring now and then, until golden.",
  "Add the onion and capsicum and cook for 4 minutes.", "Add the broccoli and paprika, cover and cook for 4 minutes until tender.",
  "Season with salt and pepper and serve."]),
]

VEG = {"broccoli": ["broccoli"], "cabbage": ["cabbage"], "capsicum": ["capsicum", "bell pepper"],
       "carrot": ["carrot"], "cauliflower": ["cauliflower"], "cucumber": ["cucumber"], "eggplant": ["eggplant", "aubergine"],
       "potato": ["potato"], "pumpkin": ["pumpkin"], "tomato": ["tomato"]}
ORDER = ["potato", "tomato", "carrot", "capsicum", "broccoli", "cabbage", "cucumber", "cauliflower", "pumpkin", "eggplant"]

def kws(lines):
    t = " ".join(lines).lower().replace("sweet potato", " ")
    return [v for v in ORDER if any(re.search(r"\b" + w, t) for w in VEG[v])]

base = json.load(open(sys.argv[1], encoding="utf-8"))
start = max(int(r["recipe_id"]) for r in base) + 1
out = []
for i, (title, culture, ing, dirs) in enumerate(R):
    ingredients = "\n".join("- " + x for x in ing)
    directions = "\n".join(f"{n}. {x}" for n, x in enumerate(dirs, 1))
    k = kws(ing)
    assert "broccoli" in k, title
    doc = (f"Recipe: {title}\nCulture: {culture}\nVegetables: {', '.join(k)}\n\n"
           f"Ingredients:\n{ingredients}\n\nDirections:\n{directions}")
    out.append({"recipe_id": str(start + i), "title": title, "culture": culture, "keywords": k,
                "ingredients": ingredients, "directions": directions,
                "author": "IAT 360 Group 15", "source_title": "Group 15 modern broccoli supplement",
                "source_url": "", "source_year": "2026",
                "license": "written by Group 15 for this project", "document": doc})

cols = list(base[0].keys())
def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows:
            w.writerow({**r, "keywords": str(r["keywords"])})

json.dump(out, open("broccoli_supplement.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
write_csv(out, "broccoli_supplement.csv")
merged = base + out
json.dump(merged, open("vegetable_recipes_with_broccoli.json", "w", encoding="utf-8"), ensure_ascii=False)
write_csv(merged, "vegetable_recipes_with_broccoli.csv")
print(f"{len(out)} broccoli recipes, ids {start}-{start+len(out)-1}; merged total {len(merged)}")
for r in out: print(r["recipe_id"], r["culture"], r["keywords"], r["title"])
