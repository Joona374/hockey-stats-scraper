# get_teams.py

import requests
from dataclasses import dataclass

@dataclass
class Team:
    id: int
    name: str
    club_id: int | None = None
    img_url: str | None = None

BASE_URL = "https://tulospalvelu.leijonat.fi"


def get_teams_in_statgroup(season: int, statgroup_id: int) -> list[Team]:
    url = f"{BASE_URL}/serie/helpers/getStatGroup.php"
    payload = {
        "season": season,
        "stgid": statgroup_id,
        "teamid": "",  # UI sends empty for whole league
    }

    r = requests.post(url, data=payload, timeout=10)
    r.raise_for_status()
    data = r.json()

    teams = [Team(int(team["TeamID"]), team["TeamAbbrv"], int(team["TeamAssociation"]), team.get("TeamImg")) for team in data["Teams"]]
    return teams

def debug_main():
    teams = get_teams_in_statgroup(2026, 4442)
    for team in teams:
        print(team)

if __name__ == "__main__":
    debug_main()