# Recipe Generator

Generate quick, easy breakfast/lunch/dinner recipes on demand (via the Claude API),
scale ingredient quantities to any number of servings, and save the ones you like to a
local SQLite database for later browsing.

## Setup

```bash
pyenv local 3.12.13   # already set for this project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# then edit .env and fill in:
#   ANTHROPIC_API_KEY   - from https://console.anthropic.com
#   UNSPLASH_ACCESS_KEY - from https://unsplash.com/developers (an app's "Access Key")
```

## Run

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Open http://127.0.0.1:8000/

## Notes

- Without `ANTHROPIC_API_KEY`, recipe generation fails with a friendly error, but
  browsing/viewing/deleting already-saved recipes still works.
- Without `UNSPLASH_ACCESS_KEY` (or if a search returns no results), recipes fall back
  to a placeholder image.
- Saved recipes live in `data/recipes.db` (gitignored).
