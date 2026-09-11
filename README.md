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

## Run with Docker

```bash
cp .env.example .env   # then fill in your API keys as above

docker build -t recipe-generator .
docker run -d --restart unless-stopped -p 8000:8000 \
  --env-file .env \
  -v "$(pwd)/data:/app/data" \
  recipe-generator
```

Open http://127.0.0.1:8000/

The `-v` mount persists `data/recipes.db` on your host so saved recipes survive
container restarts; drop it if you don't need persistence.

## Running behind a reverse proxy

If the app is served under a URL path prefix (e.g. `https://example.com/recipes/`
via a reverse proxy that forwards the full path without stripping it), set `BASE_PATH`
so generated links, static assets, and API calls all account for the prefix:

```bash
BASE_PATH=/recipes
```

Leave it unset (the default) to run the app at the root of the URL.

## Notes

- Without `ANTHROPIC_API_KEY`, recipe generation fails with a friendly error, but
  browsing/viewing/deleting already-saved recipes still works.
- Without `UNSPLASH_ACCESS_KEY` (or if a search returns no results), recipes fall back
  to a placeholder image.
- Saved recipes live in `data/recipes.db` (gitignored).
