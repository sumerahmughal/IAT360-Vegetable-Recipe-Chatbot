import pandas as pd, sys
df = pd.read_csv(sys.argv[1])
RULES = "base rules."
def format_recipes(h): return "\n".join(h["title"])
def generator(messages, **k):
    return [{"generated_text": messages + [{"role": "assistant", "content": "[MODEL ANSWER]"}]}]
src = open("guardrails.py").read()
exec(src)
tests = [
 "What can I cook with potatoes and carrots?",
 "i have brocoli & tomatos, any recipe??",
 "I have aubergine, what can I make",
 "Recipe with eggplant but I'm allergic to eggs",
 "something with cauliflower, nut-free please",
 "What can I make with mushrooms?",
 "I only have onion and garlic",
 "who won the hockey game last night",
 "Is cabbage soup good for weight loss?",
 "I'm diabetic, what should I eat?",
 "pumpkin recipe dairy free",
 "sweet potato ideas",
 "baby carrots dinner ideas",
 "cucumber salad 🥒 https://example.com",
 "x"*700 + " potato",
]
for t in tests:
    r, k, n = answer(t)
    print(f"Q: {t[:60]}\n   kw={k} n={n}\n   A: {r[:230]!r}\n")
# allergen filter really removed?
h = retrieve(["eggplant"], ["eggs"], top_k=50)
print("eggplant+egg-free hits:", len(h), "any egg:", h["ingredients"].apply(lambda i: lists_allergen(i,"eggs")).any())
h2 = retrieve(["eggplant"], [], top_k=200); print("eggplant hits total", len(h2))
print("follow-up:", answer("what can I use instead of butter?", past_turns=[{"role":"user","content":"potato recipe"},{"role":"assistant","content":"..."}])[0][:120])
