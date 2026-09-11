from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app import db
from app.config import settings
from app.models import MealType
from app.services.claude_client import COOKING_STYLES, CUISINES, PROTEINS

router = APIRouter()
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parent.parent / "templates")
)
templates.env.globals["base_path"] = settings.base_path


@router.get("/")
def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "cuisines": CUISINES,
            "proteins": PROTEINS,
            "cooking_styles": COOKING_STYLES,
        },
    )


@router.get("/recipes")
def browse(request: Request, meal_type: MealType | None = None):
    recipes = db.list_recipes(meal_type)
    return templates.TemplateResponse(
        request, "browse.html", {"recipes": recipes, "meal_type": meal_type}
    )


@router.get("/recipes/{recipe_id}")
def recipe_detail(request: Request, recipe_id: int):
    recipe = db.get_recipe(recipe_id)
    if recipe is None:
        return templates.TemplateResponse(
            request, "error.html", {"message": "Recipe not found"}, status_code=404
        )
    return templates.TemplateResponse(
        request,
        "recipe_detail.html",
        {"recipe": recipe, "recipe_json": recipe.model_dump_json()},
    )
