import time

import requests
from django.conf import settings
from django.core.exceptions import ValidationError

from characters.models import Character


def scrape_characters() -> list[Character]:
    next_url_to_scrape = settings.RICK_AND_MORTY_API_CHARACTERS_URL
    characters = []

    while next_url_to_scrape is not None:
        char_response = requests.get(next_url_to_scrape).json()

        for char_info in char_response["results"]:
            characters.append(
                Character(
                    api_id=char_info["id"],
                    name=char_info["name"],
                    status=char_info["status"],
                    species=char_info["species"],
                    gender=char_info["gender"],
                    image=char_info["image"],
                )
            )

        next_url_to_scrape = char_response["info"]["next"]
        time.sleep(0.5)

    return characters


def save_characters(characters: list[Character]) -> None:
    try:
        Character.objects.bulk_create(characters)
    except Exception as e:
        raise ValidationError(f"Character save error: {e}") from e


def sync_characters_with_api() -> None:
    characters = scrape_characters()
    save_characters(characters)
