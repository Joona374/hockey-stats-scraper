# get_seasons.py

import requests
from dataclasses import dataclass

BASE_URL = "https://tulospalvelu.leijonat.fi"


@dataclass
class Season:
    number: int  # 2026
    name: str  # "2025-2026"


def get_seasons() -> list[Season]:
    url = f"{BASE_URL}/helpers/getSeasons.php"
    r = requests.post(url, timeout=10)
    r.raise_for_status()
    data = r.json()
    return [Season(int(s["SeasonNumber"]), s["SeasonName"]) for s in data]

def debug_main():
    seasons = get_seasons()
    for season in seasons:
        print(season)

if __name__ == "__main__":
    debug_main()