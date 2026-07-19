from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app import db
from app.models import MealType, RecipeCreate, RecipeOut, RecipeSummary, RecipeUpdate
from app.services.claude_client import RecipeGenerationError
from app.services.recipes import generate_recipe_with_image

router = APIRouter(prefix="/api/recipes", tags=["recipes"])

RECENT_TITLES_LIMIT = 8


class GenerateRequest(BaseModel):
    meal_type: MealType
    cuisine: str | None = None
    protein: str | None = None
    cooking_style: str | None = None
    hint: str | None = Field(default=None, max_length=200)


@router.post("/generate", response_model=RecipeCreate)
def generate(request: GenerateRequest) -> RecipeCreate:
    recent_titles = [
        r.title
        for r in db.list_recipes(meal_type=request.meal_type, limit=RECENT_TITLES_LIMIT)
    ]
    try:
        return generate_recipe_with_image(
            request.meal_type,
            cuisine=request.cuisine,
            protein=request.protein,
            cooking_style=request.cooking_style,
            hint=request.hint,
            recent_titles=recent_titles,
        )
    except RecipeGenerationError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.post("", response_model=RecipeOut, status_code=201)
def save(recipe: RecipeCreate) -> RecipeOut:
    return db.insert_recipe(recipe)


@router.get("", response_model=list[RecipeSummary])
def list_saved(meal_type: MealType | None = None) -> list[RecipeSummary]:
    return db.list_recipes(meal_type)


@router.get("/{recipe_id}", response_model=RecipeOut)
def get_one(recipe_id: int) -> RecipeOut:
    recipe = db.get_recipe(recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


@router.patch("/{recipe_id}", response_model=RecipeOut)
def update(recipe_id: int, update: RecipeUpdate) -> RecipeOut:
    recipe = db.update_recipe(
        recipe_id,
        ingredients=update.ingredients,
        instructions=update.instructions,
        notes=update.notes,
    )
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


@router.delete("/{recipe_id}", status_code=204)
def delete(recipe_id: int) -> None:
    if not db.delete_recipe(recipe_id):
        raise HTTPException(status_code=404, detail="Recipe not found")
