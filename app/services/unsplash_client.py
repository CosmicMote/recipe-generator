import httpx

from app.config import settings
from app.models import ImageInfo

SEARCH_URL = "https://api.unsplash.com/search/photos"

PLACEHOLDER = ImageInfo(url="/static/img/placeholder.svg", source="placeholder")


def search_photo(query: str | None) -> ImageInfo:
    if not settings.unsplash_access_key or not query:
        return PLACEHOLDER

    try:
        response = httpx.get(
            SEARCH_URL,
            params={"query": query, "per_page": 1, "orientation": "landscape"},
            headers={"Authorization": f"Client-ID {settings.unsplash_access_key}"},
            timeout=10.0,
        )
        response.raise_for_status()
        results = response.json().get("results") or []
        if not results:
            return PLACEHOLDER

        photo = results[0]
        return ImageInfo(
            url=photo["urls"]["regular"],
            source="unsplash",
            photographer_name=photo["user"]["name"],
            photographer_url=(
                f'{photo["user"]["links"]["html"]}'
                "?utm_source=recipe_generator&utm_medium=referral"
            ),
            unsplash_photo_url=(
                f'{photo["links"]["html"]}?utm_source=recipe_generator&utm_medium=referral'
            ),
        )
    except (httpx.HTTPError, KeyError, ValueError):
        return PLACEHOLDER
