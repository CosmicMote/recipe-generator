from app.models import MealType, RecipeCreate
from app.services import claude_client, unsplash_client


def generate_recipe_with_image(
    meal_type: MealType,
    cuisine: str | None = None,
    protein: str | None = None,
    cooking_style: str | None = None,
    hint: str | None = None,
    recent_titles: list[str] | None = None,
) -> RecipeCreate:
    recipe = claude_client.generate_recipe(
        meal_type,
        cuisine=cuisine,
        protein=protein,
        cooking_style=cooking_style,
        hint=hint,
        recent_titles=recent_titles,
    )
    image = unsplash_client.search_photo(recipe.image_search_query)
    return RecipeCreate(**recipe.model_dump(), image=image)
