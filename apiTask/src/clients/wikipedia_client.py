import requests
from models import WikipediaSummary
from exceptions import CityNotFoundError, AmbiguousCityError, WikipediaClientError


class WikipediaClient:
    BASE_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"

    def get_summary(self, search_term: str) -> WikipediaSummary:
        url = f"{self.BASE_URL}{search_term}"

        headers = {
            "User-Agent": "wikipedia",
            "Accept": "application/json",
        }

        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 404:
            raise CityNotFoundError("City not found")

        if response.status_code != 200:
            raise WikipediaClientError(
                f"Wikipedia API error: {response.status_code}"
            )

        data = response.json()

        if data.get("type") == "disambiguation":
            raise AmbiguousCityError("Search term is ambiguous")

        return WikipediaSummary(
            title=data.get("title", ""),
            extract=data.get("extract", ""),
            page_type=data.get("type"),
        )