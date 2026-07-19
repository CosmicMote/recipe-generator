import random

from anthropic import Anthropic
from pydantic import ValidationError

from app.config import settings
from app.models import GeneratedRecipe, MealType

MAX_TOTAL_TIME_MINUTES = 60

CUISINES = [
    "Italian", "Mexican", "Thai", "Indian", "Mediterranean", "Japanese",
    "Chinese", "Korean", "French", "American", "Middle Eastern", "Vietnamese",
    "Greek", "Spanish", "Cajun/Southern", "Caribbean",
]
PROTEINS = [
    "chicken", "beef", "pork", "shrimp or other seafood", "fish",
    "tofu or tempeh", "beans or lentils", "eggs", "turkey", "chickpeas",
]
COOKING_STYLES = [
    "stir-fry", "sheet-pan / one-pan", "soup or stew", "tacos or wraps",
    "pasta or noodles", "grain bowl", "salad", "curry", "skillet",
    "stuffed vegetables", "grilled", "casserole", "sandwich or toast",
]

RECIPE_TOOL = {
    "name": "generate_recipe",
    "description": "Return one complete, structured, easy home-cooked recipe for the requested meal type.",
    "input_schema": {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "meal_type": {"type": "string", "enum": ["breakfast", "lunch", "dinner"]},
            "description": {
                "type": "string",
                "description": "1-2 sentence summary of the dish",
            },
            "servings_base": {"type": "integer", "minimum": 1},
            "prep_time_minutes": {"type": "integer", "minimum": 0},
            "cook_time_minutes": {"type": "integer", "minimum": 0},
            "total_time_minutes": {"type": "integer", "minimum": 0},
            "image_search_query": {
                "type": "string",
                "description": (
                    "2-5 word phrase, no punctuation, ideal for searching a stock "
                    "photo site for a picture of this finished dish"
                ),
            },
            "ingredients": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "quantity": {"type": ["number", "null"]},
                        "unit": {"type": ["string", "null"]},
                        "note": {"type": ["string", "null"]},
                    },
                    "required": ["name", "quantity", "unit", "note"],
                },
            },
            "instructions": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "string"},
            },
            "tags": {
                "type": "array",
                "items": {"type": "string"},
                "description": (
                    "include which of carb/protein/fruit_or_vegetable are covered, "
                    "plus freeform tags like vegetarian, one-pan, under-30-min"
                ),
            },
            "nutrition": {
                "type": "object",
                "description": (
                    "Rough nutrition estimate for a SINGLE serving (recipe total "
                    "divided by servings_base), based on the actual ingredient "
                    "quantities - not a generic dish average."
                ),
                "properties": {
                    "calories": {"type": "integer", "minimum": 0},
                    "protein_grams": {"type": "number", "minimum": 0},
                    "carbs_grams": {"type": "number", "minimum": 0},
                    "fat_grams": {"type": "number", "minimum": 0},
                },
                "required": ["calories", "protein_grams", "carbs_grams", "fat_grams"],
            },
        },
        "required": [
            "title",
            "meal_type",
            "description",
            "servings_base",
            "prep_time_minutes",
            "cook_time_minutes",
            "total_time_minutes",
            "image_search_query",
            "ingredients",
            "instructions",
            "tags",
            "nutrition",
        ],
    },
}

SYSTEM_PROMPT = """You generate a single easy home-cooked recipe per request.

Hard rules:
- total_time_minutes MUST be <= 45 (prep_time_minutes + cook_time_minutes). Never propose
  recipes requiring hours of prep or cooking. Prefer simple, quick, everyday cooking
  techniques.
- servings_base MUST be 2 unless the user explicitly asks for a different base.
- ingredients must be a COMPLETE shopping list covering everything referenced in
  instructions.
- Set quantity/unit to null ONLY for to-taste items (salt, pepper, garnish) and explain
  in `note` (e.g. "to taste"). Every other ingredient must have a numeric quantity and a
  unit.
- nutrition must be a rough per-serving estimate (recipe total divided by servings_base),
  derived from the actual ingredient quantities in this recipe - not a generic average
  for the dish type.

Soft guideline (not required every time): aim for a mix of a carb, a protein, and a
fruit/vegetable; tag which of these are present, but it's fine to skip one occasionally
for variety.

Each request includes a cuisine/protein/cooking-style combination as inspiration -
either chosen by the user or picked at random. Treat it as a strong starting point and
commit to it rather than drifting back toward a generic default dish - real variety
across requests matters. Only deviate from a suggested element if it genuinely doesn't
fit the meal type (e.g. skip "soup" for a handheld breakfast), and in that case pick a
sensible substitute yourself.

If a request includes a specific dish request from the user (e.g. "a good burger",
"chicken sandwich"), that request takes priority over everything else - the cuisine/
protein/cooking-style inspiration becomes optional accent only, and should be ignored
wherever it would conflict with what the user specifically asked for.

If a request lists recently saved dishes to avoid repeating, treat that as a firm
constraint, not just soft inspiration - the new recipe must be distinctly different from
every dish in that list.

Always respond by calling the generate_recipe tool exactly once with the complete
recipe - no other commentary."""


class RecipeGenerationError(RuntimeError):
    pass


def generate_recipe(
    meal_type: MealType,
    cuisine: str | None = None,
    protein: str | None = None,
    cooking_style: str | None = None,
    hint: str | None = None,
    recent_titles: list[str] | None = None,
) -> GeneratedRecipe:
    if not settings.anthropic_api_key:
        raise RecipeGenerationError(
            "ANTHROPIC_API_KEY is not configured. Add it to your .env file."
        )

    client = Anthropic(api_key=settings.anthropic_api_key)
    last_error: str | None = None

    for _ in range(2):
        chosen_cuisine = cuisine if cuisine in CUISINES else random.choice(CUISINES)
        chosen_protein = protein if protein in PROTEINS else random.choice(PROTEINS)
        chosen_style = (
            cooking_style if cooking_style in COOKING_STYLES else random.choice(COOKING_STYLES)
        )
        user_message = (
            f"Generate a {meal_type} recipe. Inspiration for this one: {chosen_cuisine} "
            f"cuisine, featuring {chosen_protein} as the main protein, prepared "
            f"{chosen_style} style."
        )
        if hint and hint.strip():
            user_message += (
                f"\n\nSpecific request from the user: \"{hint.strip()}\". This takes "
                f"priority over the cuisine/protein/cooking-style inspiration above."
            )
        if recent_titles:
            user_message += (
                f"\n\nRecently saved {meal_type} recipes to avoid repeating (make this "
                f"one distinctly different): {'; '.join(recent_titles)}"
            )
        try:
            response = client.messages.create(
                model=settings.anthropic_model,
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
                tools=[RECIPE_TOOL],
                tool_choice={"type": "tool", "name": "generate_recipe"},
            )
            tool_use = next(
                block for block in response.content if block.type == "tool_use"
            )
            recipe = GeneratedRecipe.model_validate(tool_use.input)
            if recipe.total_time_minutes <= MAX_TOTAL_TIME_MINUTES:
                return recipe
            last_error = "generated recipe exceeded the time budget"
        except (StopIteration, ValidationError) as exc:
            last_error = str(exc)
        except Exception as exc:  # anthropic SDK errors, network issues, etc.
            last_error = str(exc)

    raise RecipeGenerationError(f"Recipe generation failed: {last_error}")
