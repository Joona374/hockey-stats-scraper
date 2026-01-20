# get_seasons_with_stats.py

from typing import List
from .get_players_5 import Player
from utils import lkq_for_player, TEST_GOALIE, calculate_seasons_to_scrape_for_player
from data import PlayerSeasonParticipation, Club


import requests

BASE_URL = "https://www.leijonat.fi"

def get_seasons_with_stats_for_player(player: Player) -> list[PlayerSeasonParticipation]:
    url = f"{BASE_URL}/modules/mod_playercardmain/helper/getseasonstatsdata.php"
    lkq = lkq_for_player(player)

    payload = {
        "lkq": lkq,
        "filters[All]": 1,
        "filters[Series]": 0,
        "filters[Games]": 0,
        "filters[SeasonNumber]": 0,
    }

    r = requests.post(url, data=payload, timeout=10)
    r.raise_for_status()
    data = r.json()

    entries = data["Skater"] # For some stupid reason the key is always "Skater" even for goalies
    results: list[PlayerSeasonParticipation] = []
    for e in entries:
        season_number = int(e["SeasonNumber"])
        season_name = e["SeasonName"]
        level_id = int(e["LevelID"])
        level_name = e["LevelName"]
        role_id = int(e["RoleID"])

        clubs: List[Club] = []

        for t in e.get("LevelTeams", []):
            clubs.append(Club(int(t["TeamID"]), t.get("TeamAbbrv") or t.get("AssAbbrv") or ""))

        results.append(
            PlayerSeasonParticipation(
                season_number=season_number,
                season_name=season_name,
                level_id=level_id,
                level_name=level_name,
                role_id=role_id,
                level_clubs=clubs,
            )
        )

    seasons_to_scrape = calculate_seasons_to_scrape_for_player(player, results)
    print(seasons_to_scrape)

    return seasons_to_scrape


def debug_main():
    print("\nSkater seasons:")
    skater_seasons = get_seasons_with_stats_for_player(TEST_GOALIE)
    for season in skater_seasons:
        print(season)

if __name__ == "__main__":
    debug_main()
