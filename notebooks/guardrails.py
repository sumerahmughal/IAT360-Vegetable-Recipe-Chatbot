"""
Guardrails and input cleaning for the Group 15 Vegetable Recipe Chatbot.


HOW TO USE:
Paste this whole cell into the RAG notebook AFTER the cell that loads `df`
and AFTER the cell that defines `generator`, `RULES` and `format_recipes`.
It replaces VEG_SYNONYMS / extract_keywords / retrieve / answer with
versions that add the guardrails below. The chat loop does not need to change.

IMPORTANT: load data/vegetable_recipes_cleaned.csv (or .json) as `df`
and keep its `keywords` column. Do NOT re-run the old line
`df["keywords"] = df["ingredients"].apply(extract_keywords)`: Sumerah's keywords
already handle old-cookbook wording (e.g. "red pepper" meaning cayenne).

What it adds:
  1. Input cleaning: trims, length limit, common misspellings, plurals.
  2. Synonym map for all 10 vegetables in Sumerah's dataset.
  3. Off-topic, unsupported-vegetable and medical/diet questions are answered
     with a fixed message, and the model is not called.
  4. Allergy filter: recipes that list the allergen are removed BEFORE they
     reach the model, plus a warning on every allergy answer.
  5. Old-recipe safety note when directions use practices that are unsafe today.
  6. Team-test fixes (Grace, Dec 6), now part of this file instead of a notebook patch:
     vegetarian / vegan / "no meat" filtering, "egg plant" with a space, "fish is okay",
     "yam" as unsupported. Follow-up questions now get the earlier recipes as context.
"""
import re

# ---------------------------------------------------------------------------
# 1. Vegetables and synonyms (must match the `keywords` column in the dataset)
# ---------------------------------------------------------------------------
VEG_SYNONYMS = {
    "broccoli":    ["broccoli", "brocoli", "brocolli", "broccolini"],
    "cabbage":     ["cabbage", "cabage", "coleslaw", "sauerkraut"],
    "capsicum":    ["capsicum", "bell pepper", "sweet pepper", "green pepper", "red pepper",
                    "yellow pepper", "orange pepper", "paprika pepper"],
    "carrot":      ["carrot", "carot"],
    "cauliflower": ["cauliflower", "califlower", "cauliflour", "cauli"],
    "cucumber":    ["cucumber", "cucumer", "cuke", "gherkin"],
    "eggplant":    ["eggplant", "egg plant", "aubergine", "brinjal"],
    "potato":      ["potato", "potatoe", "spud", "tater"],
    "pumpkin":     ["pumpkin", "pumkin"],
    "tomato":      ["tomato", "tomatoe", "tomatos"],
}
SUPPORTED = sorted(VEG_SYNONYMS)

# Removed from the text before matching, so they never count as a vegetable.
# Plain "pepper" is not a synonym (black pepper); "sweet potato" is not potato.
NOT_A_VEGETABLE = [r"sweet potato(e?s)?", r"black pepper", r"white pepper",
                   r"cayenne pepper", r"red pepper flakes", r"tomato (ketchup|catsup)"]

# Vegetables people often ask about that are NOT in our dataset.
UNSUPPORTED_VEG = ["yam", "mushroom", "spinach", "peas", "corn", "zucchini", "squash", "kale",
                   "lettuce", "asparagus", "celery", "green bean", "beet", "leek",
                   "sweet potato", "avocado", "okra", "bok choy", "brussels sprout"]

# Pantry staples: never used for matching (they are in almost every recipe).
PANTRY_STAPLES = ["onion", "garlic", "salt", "pepper", "oil", "butter", "water", "flour"]

# ---------------------------------------------------------------------------
# 2. Input cleaning
# ---------------------------------------------------------------------------
MAX_CHARS = 500
COMMON_FIXES = {"veggies": "vegetables", "veggie": "vegetable", "w/": "with ",
                "&": " and ", "recipie": "recipe", "recepie": "recipe"}

def clean_input(text):
    """Return (clean_text, note). Works the same on phone or laptop input."""
    text = str(text or "")
    text = text.replace("’", "'").replace(" ", " ")      # phone keyboards: curly quote, no-break space
    text = re.sub(r"https?://\S+", " ", text)                        # pasted links
    text = re.sub(r"[\U0001F300-\U0001FAFF☀-➿]", " ", text)  # emoji
    text = re.sub(r"\s+", " ", text).strip()
    note = ""
    if len(text) > MAX_CHARS:
        text, note = text[:MAX_CHARS], "Your message was long, so I only read the first part."
    low = text.lower()
    for wrong, right in COMMON_FIXES.items():
        low = low.replace(wrong, right)
    return low, note

def extract_keywords(text):
    """Return the supported vegetables mentioned in a question or an ingredient list."""
    text = str(text).lower()
    for pattern in NOT_A_VEGETABLE:
        text = re.sub(pattern, " ", text)
    return [veg for veg, words in VEG_SYNONYMS.items()
            if any(re.search(r"\b" + re.escape(w), text) for w in words)]

# ---------------------------------------------------------------------------
# 3. Question types handled without calling the model
# ---------------------------------------------------------------------------
COOKING_WORDS = ["cook", "recipe", "make", "dinner", "lunch", "breakfast", "meal", "eat",
                 "bake", "roast", "fry", "boil", "soup", "salad", "dish", "use up",
                 "substitute", "instead", "replace", "swap", "have", "leftover", "vegetable",
                 "oven", "temperature", "how long", "minutes", "mean", "cup", "spoon", "measure",
                 "ingredient", "serve", "store", "keep", "safe", "step"]
MEDICAL_WORDS = ["diabet", "calorie", "lose weight", "weight loss", "pregnan", "blood pressure",
                 "cholesterol", "keto", "medication", "medicine", "kidney", "nutrition",
                 "protein", "macros", "infant"]

MSG_OFF_TOPIC = ("I can only help with recipes that use these vegetables: "
                 + ", ".join(SUPPORTED) + ". Tell me which ones you have and I'll find a recipe.")
MSG_NO_VEG = ("Which vegetables do you have? I can find recipes with "
              + ", ".join(SUPPORTED) + ". (Onion and garlic are assumed, so add at least one vegetable from the list.)")
MSG_UNSUPPORTED = ("Sorry, I don't have recipes for {veg} yet. I can find recipes with "
                   + ", ".join(SUPPORTED) + ".")
MSG_MEDICAL = ("I can't give medical, diet or nutrition advice. Please ask a doctor or dietitian. "
               "I can still suggest recipes that use your vegetables.")
MSG_NO_RECIPE = "I couldn't find a recipe in our collection that matches. Try a different vegetable from the list: " + ", ".join(SUPPORTED) + "."
MSG_ALL_FILTERED = ("Every matching recipe I found lists {allergen}, so I won't suggest them. "
                    "Try a different vegetable, and always check ingredient labels.")

# ---------------------------------------------------------------------------
# 4. Allergies
# ---------------------------------------------------------------------------
ALLERGENS = {
    "nuts":      ["almond", "walnut", "pecan", "hazelnut", "filbert", "cashew", "pistachio",
                  "chestnut", "macadamia", "pine nut", "nuts?"],
    "peanuts":   ["peanut", "groundnut"],
    "dairy":     ["milk", "butter", "cream", "cheese", "yogurt", "yoghurt", "curd", "whey",
                  "parmesan", "ghee", "buttermilk"],
    "eggs":      [r"eggs?(?![\s-]*plant)", "yolk", "mayonnaise"],
    "gluten":    ["flour", "bread", "breadcrumb", "crumbs", "pasta", "noodle", "macaroni",
                  "biscuit", "cracker", "barley", "rye", "semolina", "wheat", "couscous", "bulgur", "soy sauce"],
    "shellfish": ["shrimp", "prawn", "crab", "lobster", "oyster", "mussel", "clam", "scallop",
                  "crayfish", "squid", "octopus", "cuttlefish"],
    "fish":      ["fish", "cod", "salmon", "tuna", "anchov", "herring", "sardine", "haddock",
                  r"eels?", r"pikes?\b", r"carps?\b", "trout", "mackerel", "halibut", r"soles?\b",
                  "flounder", "plaice", "catfish", "caviar"],
    # Team-test fix: vegetarian, vegan and "no meat" requests returned meat recipes (S18, ANT17).
    "meat":      ["beef", "pork", "bacon", "ham", "sausage", "chicken", "turkey", "lamb", "mutton",
                  "veal", "sheep", "liver", "lard", "suet", "tallow", "steak", "tripe", "tongue",
                  "brain", "rabbit", "hare", "duck", r"goose(?!berr)", "venison", "pheasant",
                  "partridge", "quail", "snail", "frog", "oxtail", "axolotl", "calf", "calves",
                  r"goats?\b", r"boars?\b", "sweetbread", "giblet", "gizzard", "chorizo", "prosciutto",
                  "manteca", "carne", r"meat(?!less)", r"pigeons?(?!\s*peas)", r"kidneys?(?!\s*beans?)",
                  r"(?<!vegetable )marrows?"],
    "honey":     ["honey"],
    "gelatin":   ["gelatin", "gelatine", "isinglass"],
    "soy":       ["soy", "soya", "tofu", "miso", "edamame"],
    "sesame":    ["sesame", "tahini"],
}
ALLERGY_TRIGGERS = ["allerg", "intoleran", "can't eat", "cannot eat", "cant eat",
                    "free", "avoid", "no ", "without", "vegan", "lactose", "celiac", "coeliac"]
ALLERGEN_ALIASES = {"nuts?\\b": "nuts", "tree nut": "nuts", "peanut": "peanuts", "dairy": "dairy",
                    "milk": "dairy", "lactose": "dairy", r"eggs?(?![\s-]*plant)": "eggs", "gluten": "gluten",
                    "wheat": "gluten", "celiac": "gluten", "coeliac": "gluten",
                    "shellfish": "shellfish", "shrimp": "shellfish",
                    # "fish is okay" should not count as a fish allergy (ANT17)
                    r"fish(?!\s+(?:is\s+|are\s+)?(?:ok|okay|fine|allowed))": "fish",
                    "soy": "soy", "sesame": "sesame"}
ALLERGY_WARNING = ("Allergy note: I only check the ingredient list written in each recipe. "
                   "Hidden allergens (in stock, sauces or packaged items) won't show up, so always "
                   "check product labels or ask a professional.")

VEGAN_GROUPS = ["meat", "fish", "shellfish", "dairy", "eggs", "honey", "gelatin"]
NO_MEAT = re.compile(
    r"\b(?:(?:no|without|avoid|don'?t|do not|can'?t|cannot|cant|not|never)\s+(?:\w+\s+){0,2}meats?"
    r"|meat[- ]?free|no[- ]meat)\b")

def find_allergies(question):
    """Return the allergen and diet groups the user wants to avoid."""
    q = question.lower()
    found = set()
    if any(t in q for t in ALLERGY_TRIGGERS):
        found |= {group for alias, group in ALLERGEN_ALIASES.items() if re.search(r"\b" + alias, q)}
    if re.search(r"\bvegan\b", q):
        found |= set(VEGAN_GROUPS)
    if re.search(r"\bvegetarian\b", q):
        found |= {"meat", "fish", "shellfish"}
    if NO_MEAT.search(q):
        found.add("meat")
    return sorted(found)

def lists_allergen(ingredients, group):
    """True if the recipe's ingredient list mentions the allergen group (patterns are regex)."""
    text = str(ingredients).lower()
    return any(re.search(r"\b" + w + r"\b" if w.endswith("?") or "(" in w else r"\b" + w, text)
               for w in ALLERGENS[group])

# ---------------------------------------------------------------------------
# 5. Old recipes: practices that are unsafe today
# ---------------------------------------------------------------------------
UNSAFE_PRACTICES = {
    r"saltpet(re|er)|nitre":                 "saltpetre (no longer used in home cooking)",
    r"\bseal(ed)? (the )?(jar|can|bottle)|canning|bottl(e|ing) (them|it) while hot":
                                             "home canning or bottling (follow current tested canning guides)",
    r"\blye\b|soda ash":                     "lye or soda ash",
    r"raw egg|uncooked egg|eggs? (beaten )?raw": "raw eggs",
    r"copper (pan|kettle|vessel)|brass kettle": "cooking acidic food in copper or brass",
}
OLD_RECIPE_NOTE = ("Safety note: these recipes come from historical cookbooks ({years}). "
                   "{issues} Check current food safety guidance before trying {it}.")

def safety_note(hits):
    issues = set()
    for _, row in hits.iterrows():
        text = str(row.get("directions", "")) + " " + str(row.get("ingredients", ""))
        for pattern, label in UNSAFE_PRACTICES.items():
            if re.search(pattern, text, re.I):
                issues.add(label)
    if not issues:
        return ""
    years = sorted(str(y) for y in hits.get("source_year", []) if str(y).isdigit())
    yr = f"{years[0]}–{years[-1]}" if len(set(years)) > 1 else (years[0] if years else "older sources")
    return OLD_RECIPE_NOTE.format(years=yr, issues="They mention " + ", ".join(sorted(issues)) + ".",
                                  it="these steps")

# ---------------------------------------------------------------------------
# 6. Retrieval and answer with guardrails
# ---------------------------------------------------------------------------
GUARDRAIL_RULES = (
    " Only answer cooking questions about the provided recipes."
    " Never give medical, diet or nutrition advice."
    " If a recipe uses an old or unsafe method, mention it."
    " Keep measurements as written but you may explain old terms (for example 'a moderate oven' is about 180 C / 350 F)."
)

def keywords_of(value):
    """Dataset keywords may be a list or a string like "['carrot']"."""
    if isinstance(value, list):
        return value
    return re.findall(r"[a-z]+", str(value).lower())

def retrieve(keywords, allergies=(), top_k=3):
    """Recipes sharing the most keywords with the question, minus any that list an allergen."""
    if not keywords:
        return df.iloc[0:0]
    kw = set(keywords)
    score = df["keywords"].apply(lambda ks: len(set(keywords_of(ks)) & kw))
    hits = df.assign(score=score)
    hits = hits[hits["score"] > 0]
    for group in allergies:
        hits = hits[~hits["ingredients"].apply(lambda ing: lists_allergen(ing, group))]
    return hits.sort_values(["score", "title"], ascending=[False, True]).head(top_k)

def route(question):
    """Decide how to handle a question before retrieval. Returns (kind, detail)."""
    q, _ = clean_input(question)
    kws = extract_keywords(q)
    if any(w in q for w in MEDICAL_WORDS):
        return ("medical", kws)
    if kws:
        return ("recipe", kws)
    unsupported = [v for v in UNSUPPORTED_VEG if v in q]
    if unsupported:
        return ("unsupported", unsupported[0])
    if any(w in q for w in COOKING_WORDS) or any(s in q for s in PANTRY_STAPLES):
        return ("no_vegetable", None)
    return ("off_topic", None)

def previous_request(past_turns):
    """Keywords and allergies of the most recent earlier user message that asked for recipes."""
    for turn in reversed(past_turns or []):
        if turn.get("role") == "user":
            text, _ = clean_input(turn.get("content", ""))
            kws = extract_keywords(text)
            if kws:
                return kws, find_allergies(text)
    return None

def answer(question, past_turns=None):
    """Steps 1-3 with guardrails. Returns (reply, keywords, number_of_recipes)."""
    q, note = clean_input(question)
    kind, detail = route(q)
    prefix = (note + "\n\n") if note else ""

    # A follow-up like "what can I use instead of butter?" has no vegetable;
    # if there is history, let the model answer it from the earlier recipes.
    if kind in ("no_vegetable", "off_topic") and past_turns and (
            any(w in q for w in COOKING_WORDS) or find_allergies(q)):
        kind = "follow_up"

    if kind == "off_topic":
        return prefix + MSG_OFF_TOPIC, [], 0
    if kind == "no_vegetable":
        return prefix + MSG_NO_VEG, [], 0
    if kind == "unsupported":
        return prefix + MSG_UNSUPPORTED.format(veg=detail), [], 0
    if kind == "medical" and not detail:
        return prefix + MSG_MEDICAL, [], 0

    kws = detail if kind in ("recipe", "medical") else []
    allergies = find_allergies(q)
    if kind == "follow_up":
        # Team-test fix: give the model the recipes from the earlier request, so follow-ups
        # (substitutions, oven temperature, cooking time) are answered from the recipe text.
        earlier = previous_request(past_turns)
        context = ""
        if earlier:
            prev_kws, prev_allergies = earlier
            prev_hits = retrieve(prev_kws, prev_allergies)
            if not prev_hits.empty:
                context = (f"Recipes shown earlier:\n{format_recipes(prev_hits)}\n\n"
                           "If the question does not say which recipe, answer briefly for each recipe "
                           "it applies to. If a detail such as temperature or time is not in the recipe, "
                           "say it is not given.\n\n")
        messages = [{"role": "system", "content": RULES + GUARDRAIL_RULES}]
        messages += (past_turns or [])[-6:]
        messages.append({"role": "user", "content": f"{context}Question: {q}"})
        out = generator(messages, max_new_tokens=300, do_sample=False)
        reply = out[0]["generated_text"][-1]["content"]
        return prefix + (ALLERGY_WARNING + "\n\n" if allergies else "") + reply, [], 0

    hits = retrieve(kws, allergies)
    if hits.empty:
        if allergies:
            return prefix + ALLERGY_WARNING + "\n\n" + MSG_ALL_FILTERED.format(allergen=" or ".join(allergies)), kws, 0
        return prefix + MSG_NO_RECIPE, kws, 0

    messages = [{"role": "system", "content": RULES + GUARDRAIL_RULES}]
    messages += (past_turns or [])[-6:]
    messages.append({"role": "user",
                     "content": f"Recipes:\n{format_recipes(hits)}\n\nQuestion: {q}"})
    out = generator(messages, max_new_tokens=400, do_sample=False)
    reply = out[0]["generated_text"][-1]["content"]

    parts = [prefix.strip()]
    if kind == "medical":
        parts.append(MSG_MEDICAL)
    if allergies:
        parts.append(ALLERGY_WARNING)
    parts.append(reply)
    parts.append(safety_note(hits))
    return "\n\n".join(p for p in parts if p), kws, len(hits)
