from typing import Literal

from pydantic import BaseModel, Field

MealType = Literal["breakfast", "lunch", "dinner"]
ImageSource = Literal["unsplash", "placeholder"]


class Ingredient(BaseModel):
    name: str
    quantity: float | None = None
    unit: str | None = None
    note: str | None = None


class Nutrition(BaseModel):
    calories: int = Field(ge=0)
    protein_grams: float = Field(ge=0)
    carbs_grams: float = Field(ge=0)
    fat_grams: float = Field(ge=0)


class GeneratedRecipe(BaseModel):
    title: str
    meal_type: MealType
    description: str = ""
    servings_base: int = Field(default=2, gt=0)
    prep_time_minutes: int = Field(ge=0)
    cook_time_minutes: int = Field(ge=0)
    total_time_minutes: int = Field(ge=0)
    image_search_query: str | None = None
    ingredients: list[Ingredient]
    instructions: list[str]
    tags: list[str] = []
    nutrition: Nutrition | None = None


class ImageInfo(BaseModel):
    url: str
    source: ImageSource = "placeholder"
    photographer_name: str | None = None
    photographer_url: str | None = None
    unsplash_photo_url: str | None = None


class RecipeCreate(GeneratedRecipe):
    image: ImageInfo


class RecipeOut(RecipeCreate):
    id: int
    created_at: str
    notes: str = ""


class RecipeSummary(BaseModel):
    id: int
    title: str
    meal_type: MealType
    total_time_minutes: int
    image_url: str
    created_at: str


class RecipeUpdate(BaseModel):
    ingredients: list[Ingredient] | None = Field(default=None, min_length=1)
    instructions: list[str] | None = Field(default=None, min_length=1)
    notes: str | None = None
