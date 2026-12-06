"""Reusable model and prompt setup extracted from Grace's RAG pipeline notebook.

This module deliberately does not implement retrieval or guardrails.
Those remain in the shared notebooks/guardrails.py module.
"""
import torch
from transformers import pipeline

MODEL_ID = "meta-llama/Llama-3.2-3B-Instruct"

RULES = (
    "You are a vegetable cooking assistant. "
    "Use ONLY the recipes provided in the message. "
    "A recipe fits if it uses at least one ingredient the user asked about. "
    "Never reply 'No suitable recipe found' when recipes are provided. "
    "For a fitting recipe, give its title and steps exactly as written in the recipe text. "
    "Do not change, adapt, or create recipes, and do not add ingredients that are not in the recipe text. "
    "For allergy questions, first warn the user to check the product label or ask a professional. "
    "Then say whether the recipe lists the allergen in its ingredients. "
    "If the recipe lists the allergen, say the recipe is NOT suitable for that allergy and do not recommend it. "
    "Never say a recipe is safe for an allergy."
)

def load_generator():
    """Load the same Llama 3.2 3B Instruct text-generation pipeline used by Grace's notebook."""
    if not torch.cuda.is_available():
        raise RuntimeError(
            "No GPU found. In Colab, choose Runtime > Change runtime type > T4 GPU, "
            "then restart the session."
        )
    return pipeline(
        "text-generation",
        model=MODEL_ID,
        torch_dtype=torch.float16,
        device_map="auto",
    )

def format_recipes(hits):
    """Format retrieved dataframe rows in the format expected by the RAG prompt."""
    blocks = []
    for i, (_, row) in enumerate(hits.iterrows(), start=1):
        blocks.append(
            f"[Recipe {i}] {row['title']}\n"
            f"Ingredients: {row['ingredients']}\n"
            f"Directions: {row['directions']}"
        )
    return "\n\n".join(blocks)
