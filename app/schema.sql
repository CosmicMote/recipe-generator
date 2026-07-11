CREATE TABLE IF NOT EXISTS recipes (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    title               TEXT NOT NULL,
    meal_type           TEXT NOT NULL CHECK (meal_type IN ('breakfast','lunch','dinner')),
    description         TEXT NOT NULL DEFAULT '',
    servings_base       INTEGER NOT NULL DEFAULT 2 CHECK (servings_base > 0),
    prep_time_minutes   INTEGER NOT NULL DEFAULT 0,
    cook_time_minutes   INTEGER NOT NULL DEFAULT 0,
    total_time_minutes  INTEGER NOT NULL DEFAULT 0,
    ingredients_json    TEXT NOT NULL,
    instructions_json   TEXT NOT NULL,
    tags_json           TEXT NOT NULL DEFAULT '[]',
    nutrition_json      TEXT,
    notes               TEXT NOT NULL DEFAULT '',
    image_url           TEXT,
    image_source        TEXT NOT NULL DEFAULT 'placeholder' CHECK (image_source IN ('unsplash','placeholder')),
    photographer_name   TEXT,
    photographer_url    TEXT,
    unsplash_photo_url  TEXT,
    created_at          TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_recipes_meal_type ON recipes(meal_type);
