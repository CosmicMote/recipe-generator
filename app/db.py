import json
import sqlite3
from pathlib import Path

from app.config import settings
from app.models import (
    ImageInfo,
    Ingredient,
    Nutrition,
    RecipeCreate,
    RecipeOut,
    RecipeSummary,
)

DB_PATH = Path(settings.db_path)
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

_MIGRATIONS = [
    ("nutrition_json", "ALTER TABLE recipes ADD COLUMN nutrition_json TEXT"),
    ("notes", "ALTER TABLE recipes ADD COLUMN notes TEXT NOT NULL DEFAULT ''"),
]


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _apply_migrations(conn: sqlite3.Connection) -> None:
    existing = {row["name"] for row in conn.execute("PRAGMA table_info(recipes)")}
    for column, ddl in _MIGRATIONS:
        if column not in existing:
            conn.execute(ddl)


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(SCHEMA_PATH.read_text())
        _apply_migrations(conn)
        conn.commit()
    finally:
        conn.close()


def _row_to_recipe_out(row: sqlite3.Row) -> RecipeOut:
    return RecipeOut(
        id=row["id"],
        title=row["title"],
        meal_type=row["meal_type"],
        description=row["description"],
        servings_base=row["servings_base"],
        prep_time_minutes=row["prep_time_minutes"],
        cook_time_minutes=row["cook_time_minutes"],
        total_time_minutes=row["total_time_minutes"],
        ingredients=[Ingredient(**i) for i in json.loads(row["ingredients_json"])],
        instructions=json.loads(row["instructions_json"]),
        tags=json.loads(row["tags_json"]),
        nutrition=Nutrition(**json.loads(row["nutrition_json"])) if row["nutrition_json"] else None,
        image=ImageInfo(
            url=row["image_url"],
            source=row["image_source"],
            photographer_name=row["photographer_name"],
            photographer_url=row["photographer_url"],
            unsplash_photo_url=row["unsplash_photo_url"],
        ),
        created_at=row["created_at"],
        notes=row["notes"] or "",
    )


def insert_recipe(recipe: RecipeCreate) -> RecipeOut:
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO recipes (
                title, meal_type, description, servings_base,
                prep_time_minutes, cook_time_minutes, total_time_minutes,
                ingredients_json, instructions_json, tags_json, nutrition_json,
                image_url, image_source, photographer_name, photographer_url, unsplash_photo_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                recipe.title,
                recipe.meal_type,
                recipe.description,
                recipe.servings_base,
                recipe.prep_time_minutes,
                recipe.cook_time_minutes,
                recipe.total_time_minutes,
                json.dumps([i.model_dump() for i in recipe.ingredients]),
                json.dumps(recipe.instructions),
                json.dumps(recipe.tags),
                json.dumps(recipe.nutrition.model_dump()) if recipe.nutrition else None,
                recipe.image.url,
                recipe.image.source,
                recipe.image.photographer_name,
                recipe.image.photographer_url,
                recipe.image.unsplash_photo_url,
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM recipes WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return _row_to_recipe_out(row)
    finally:
        conn.close()


def list_recipes(
    meal_type: str | None = None, limit: int | None = None
) -> list[RecipeSummary]:
    conn = get_connection()
    try:
        query = "SELECT id, title, meal_type, total_time_minutes, image_url, created_at FROM recipes"
        params: list = []
        if meal_type:
            query += " WHERE meal_type = ?"
            params.append(meal_type)
        query += " ORDER BY created_at DESC"
        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)
        rows = conn.execute(query, params).fetchall()
        return [
            RecipeSummary(
                id=row["id"],
                title=row["title"],
                meal_type=row["meal_type"],
                total_time_minutes=row["total_time_minutes"],
                image_url=row["image_url"],
                created_at=row["created_at"],
            )
            for row in rows
        ]
    finally:
        conn.close()


def get_recipe(recipe_id: int) -> RecipeOut | None:
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
        return _row_to_recipe_out(row) if row else None
    finally:
        conn.close()


def update_recipe(
    recipe_id: int,
    ingredients: list[Ingredient] | None = None,
    instructions: list[str] | None = None,
    notes: str | None = None,
) -> RecipeOut | None:
    existing = get_recipe(recipe_id)
    if existing is None:
        return None

    new_ingredients = ingredients if ingredients is not None else existing.ingredients
    new_instructions = instructions if instructions is not None else existing.instructions
    new_notes = notes if notes is not None else existing.notes

    conn = get_connection()
    try:
        conn.execute(
            "UPDATE recipes SET ingredients_json = ?, instructions_json = ?, notes = ? WHERE id = ?",
            (
                json.dumps([i.model_dump() for i in new_ingredients]),
                json.dumps(new_instructions),
                new_notes,
                recipe_id,
            ),
        )
        conn.commit()
    finally:
        conn.close()
    return get_recipe(recipe_id)


def delete_recipe(recipe_id: int) -> bool:
    conn = get_connection()
    try:
        cursor = conn.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()
