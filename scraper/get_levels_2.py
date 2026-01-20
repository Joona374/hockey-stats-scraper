# get_levels.py

import requests
from dataclasses import dataclass

BASE_URL = "https://tulospalvelu.leijonat.fi"

@dataclass
class Level:
    id: int
    name: str


def get_levels(season: int) -> list[Level]:
    """
    Fetch levels for a specific season (e.g. season=2026).
    """
    url = f"{BASE_URL}/helpers/getLevels.php"
    payload = {"season": season}  # sent as application/x-www-form-urlencoded
    r = requests.post(url, data=payload, timeout=10)
    r.raise_for_status()
    data = r.json()
    return [Level(int(l["LevelID"]), l["LevelName"]) for l in data]


def debug_main():
    levels = get_levels(2025)
    for level in levels:
        print(level)

if __name__ == "__main__":
    debug_main()    
