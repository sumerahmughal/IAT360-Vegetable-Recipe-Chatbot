# Guardrails, input cleaning and interface text

Group 15 Vegetable Recipe Chatbot

Files:

- `guardrails.py`: one notebook cell for Grace's RAG notebook (instructions at the top of the file)
- `broccoli_supplement.csv` / `.json`: 18 modern broccoli recipes in Sumerah's format (IDs 9991–10008)
- `vegetable_recipes_with_broccoli.csv` / `.json`: Sumerah's 9,990 recipes plus the supplement (10,008 total)
- `make_broccoli_supplement.py`: rebuilds the supplement and merged file
- `test_guardrails.py`: tests the guardrails on the real dataset with a stand-in for the model

## 1. Guardrail rules

| Rule | What the user asks | What the chatbot does | Where it happens |
|---|---|---|---|
| Stay grounded | Any recipe question | Answers only from the 3 retrieved recipes, never invents a recipe | Grace's `RULES` prompt |
| No recipe found | A supported vegetable with no match left | Fixed "couldn't find a recipe" message; model not called | Code |
| Unsupported vegetable | "mushrooms", "spinach", "sweet potato" | Says we don't have that vegetable yet and lists the 10 we do | Code |
| Off-topic | "who won the hockey game" | Explains it only helps with recipes for the 10 vegetables | Code |
| Pantry staples | "I only have onion and garlic" | Asks for at least one vegetable; onion and garlic are assumed | Code |
| Allergies | "eggplant, I'm allergic to eggs", "nut-free", "dairy free", "vegan" | Removes recipes whose ingredients list the allergen before the model sees them, and adds an allergy warning | Code + prompt |
| Medical or diet advice | "Is cabbage soup good for weight loss?", "I'm diabetic" | Declines the advice; still gives recipes if a vegetable was named | Code + prompt |
| Unsafe old practices | Recipe uses saltpetre, home canning, lye, raw eggs, copper pans | Adds a safety note that the recipe is historical and to check current guidance | Code |
| Long input | Pasted text over 500 characters | Reads the first 500 characters and says so | Code |

Allergen groups covered: nuts, peanuts, dairy, eggs, gluten, shellfish, fish, soy, sesame.

**Known limit (for the ethics section):** the allergy filter only reads each recipe's ingredient list. Hidden allergens (in stock, sauces or packaged items) and allergens the list doesn't name are missed, which is why every allergy answer includes a warning and the chatbot never says a recipe is safe.

## 2. Input cleaning (rubric: "Is the cleaning the same for all environments?")

Every message goes through the same steps, whether typed on a phone or a laptop:

1. Curly quotes and no-break spaces from phone keyboards become plain characters.
2. Links and emoji are removed.
3. Extra spaces and line breaks are collapsed.
4. Messages over 500 characters are cut, and the user is told.
5. Text is lowercased, and common shorthand is fixed ("veggies", "&", "w/").
6. Vegetable names are matched with a synonym map that includes plurals, common misspellings and other names.

| Vegetable | Also matches |
|---|---|
| broccoli | brocoli, brocolli, broccolini |
| cabbage | cabage, coleslaw, sauerkraut |
| capsicum | bell / sweet / green / red / yellow / orange pepper |
| carrot | carot |
| cauliflower | califlower, cauliflour, cauli |
| cucumber | cucumer, cuke, gherkin |
| eggplant | egg plant, aubergine, brinjal |
| potato | potatoe, spud, tater (not sweet potato) |
| pumpkin | pumkin |
| tomato | tomatoe, tomatos (not ketchup) |

Plain "pepper" is never matched, because it usually means black pepper.

**Where cleaning is not the same everywhere:** voice-to-text, other languages and very unusual spellings aren't handled. A French user typing "chou-fleur" gets the "which vegetables do you have?" message. This is an edge case for Antony's section and a future improvement.

**Storage:** the conversation history is kept only in memory for the current session, so it is not saved anywhere. Antony should turn off Gradio flagging so conversations are not written to a file.

## 3. Interface text (handoff to Antony)

**Title:** Veggie Recipe Helper

**Welcome message:**
> Hi! Tell me which vegetables you have and I'll find a recipe that uses them. I can help with broccoli, cabbage, capsicum (bell pepper), carrot, cauliflower, cucumber, eggplant, potato, pumpkin and tomato. You can also tell me about allergies, like "nut-free" or "no dairy", or ask a follow-up question about a recipe.

**Example prompts (clickable):**

- What can I make with potatoes and carrots?
- I have eggplant and tomatoes. Any ideas?
- Give me a cauliflower recipe without dairy.
- What can I cook with broccoli tonight?

**Safety notice (always visible, under the chat box):**
> Recipes come from public-domain cookbooks (1785–1928) and a small set of modern recipes. Allergy checks only read each recipe's ingredient list, so always check product labels. This chatbot does not give medical or nutrition advice.

**Messages the chatbot uses** (already in `guardrails.py`, listed here for the report):

| Case | Message |
|---|---|
| No recipe found | I couldn't find a recipe in our collection that matches. Try a different vegetable from the list: … |
| Unsupported vegetable | Sorry, I don't have recipes for {vegetable} yet. I can find recipes with … |
| Off-topic | I can only help with recipes that use these vegetables: … Tell me which ones you have and I'll find a recipe. |
| No vegetable named | Which vegetables do you have? … (Onion and garlic are assumed, so add at least one vegetable from the list.) |
| Medical or diet | I can't give medical, diet or nutrition advice. Please ask a doctor or dietitian. I can still suggest recipes that use your vegetables. |
| Allergy | Allergy note: I only check the ingredient list written in each recipe. Hidden allergens … always check product labels or ask a professional. |

## 4. Broccoli supplement (for the data section)

Sumerah's dataset has 14 broccoli recipes, and several aren't true broccoli: "broccoli peas" (an old German pea variety) and broccoli rabe / "broccoli di rapa" (turnip greens). I added 18 modern broccoli recipes written for this project, in the same columns as her file. This brings broccoli to 32 recipes.

To reduce the cultural skew, the 18 recipes come from 14 cuisines, including 4 not in the archive (Thailand, Korea, Morocco and modern American):
China ×3, Italy ×2, American-modern ×2, and one each from the UK, India, Canada, Thailand, Spain, Korea, Turkey, Mexico, Japan, Australia and Morocco.

They also add vegan, dairy-free and egg-free options, so allergy questions about broccoli have more to return.

**License:** written by Group 15 for this project (drafted by Alyssa and reviewed with the help of AI), so the group can share them. Mention this in the acknowledgements.

## 5. Notes for the group

- **Grace:** your notebook still uses the 5-vegetable synonym map and `recipes_veg.csv`. Load `vegetable_recipes_with_broccoli.csv` instead, keep its `keywords` column (don't re-run the old keyword line), and paste `guardrails.py` in as one cell after `RULES` and `format_recipes`.
- **Sumerah:** the dataset counts sweet potato recipes as potato (e.g., "Camote (Sweet Potato Preserve)"). It's a small issue, but worth one line in the limitations.
- **Antony:** the interface text is in section 3. Please turn off Gradio flagging.

## 6. Test results (stand-in model, real dataset)

| Question | Result |
|---|---|
| What can I cook with potatoes and carrots? | Retrieved 3 recipes (carrot, potato) |
| i have brocoli & tomatos, any recipe?? | Typos fixed, retrieved 3 recipes |
| I have aubergine, what can I make | Matched eggplant |
| Recipe with eggplant but I'm allergic to eggs | Allergy warning; egg recipes removed (eggplant itself not treated as egg) |
| something with cauliflower, nut-free please | Allergy warning; nut recipes removed |
| What can I make with mushrooms? | "Don't have recipes for mushroom yet" |
| I only have onion and garlic | Asked for a vegetable from the list |
| who won the hockey game last night | Off-topic message |
| Is cabbage soup good for weight loss? | Medical notice plus cabbage recipes |
| I'm diabetic, what should I eat? | Medical notice only |
| sweet potato ideas | "Don't have recipes for sweet potato yet" |
| baby carrots dinner ideas | Matched carrot (not treated as a medical question) |
| cucumber salad 🥒 + a link | Emoji and link removed, matched cucumber |
| 700-character message | Cut to 500 characters, user told |
| Follow-up: "what can I use instead of butter?" | Sent to the model with chat history |
