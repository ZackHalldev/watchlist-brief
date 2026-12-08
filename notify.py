import os

import requests

DISCORD_LIMIT = 2000


def post_to_discord(text):
    url = os.environ["DISCORD_WEBHOOK_URL"]
    for start in range(0, len(text), DISCORD_LIMIT):
        response = requests.post(url, json={"content": text[start:start + DISCORD_LIMIT]}, timeout=10)
        response.raise_for_status()