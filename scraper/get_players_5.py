# get_players.py

from dataclasses import dataclass
import requests

TOIMIHENKILÖ_ROLE_ID = 100

@dataclass
class Player:
    person_id: str
    birth_year: int
    last_name: str
    first_name: str
    jersey_number: int | None
    role_name: str
    current_club_id: int | None = None
    current_club_name: str | None = None
    is_goalie: int = 0  # 1 if goalie, 0 otherwise because FIHA needs this field in modules/mod_playercardseriestats/helper/getplayerseriestats5.php 
    is_skater: int = 0  # 1 if skater, 0 otherwise because FIHA needs this field in modules/mod_playercardseriestats/helper/getplayerseriestats5.php


BASE_URL = "https://www.leijonat.fi"


def parse_person_id(raw_id: str) -> str:
    lkq = raw_id.split("&")[0]
    if len(lkq) == 24:
        person_id = lkq[8:16]
    elif len(lkq) == 25:
        person_id = lkq[8:17]
    return person_id

def get_goalies_in_series(series_id: int, season: int) -> list[Player]:
    BASE_URL = "https://tulospalvelu.leijonat.fi/helpers/getGoalkeepers.php"

    payload = {
        "season": season,
        "type": 0,
        "teamid": "",
        "nop": 0,
        "gamesratio": 0,
        "filters[Games]": "",
        "filters[Strength]": "",
        "filters[Rookies]": 0,
        "filters[Total]": 0,
        "filters[Period]": "",
        "filters[SortOrder]": "DESC",
        "filters[SortedBy]": "GoalieSavesPerc", 
        "filters[Sport]": 0,
        "filters[PlayerName]": "",
        "stgid": series_id,
        "levelid": 81 # This just works :D
    }

    r = requests.post(BASE_URL, data=payload, timeout=10)
    r.raise_for_status()
    data = r.json()
    players_data: list[dict] = data["Players"]
    goalies = []
    for player in players_data:
        person_id = player.get("PlayerID")
        if not person_id:
            raise ValueError(f"PlayerID missing for player data: {player}")

        birth_year = int(player.get("Yob", 0))

        last_name = player.get("LastName")
        first_name = player.get("FirstName")
        if not last_name or not first_name:
            raise ValueError(f"Name missing for player ID {person_id}: {player}")

        jersey_number = player.get("JerseyNr", 0)
        if jersey_number in [None, "", " "]:
            jersey_number = 0
        else:
            jersey_number = int(jersey_number)

        current_club_id = int(player.get("CurrentTeamAssID", 0))

        p = Player(
            person_id=person_id,
            birth_year=birth_year,
            last_name=last_name,
            first_name=first_name,
            jersey_number=jersey_number,
            role_name="Maalivahti",
            current_club_id=current_club_id,
            current_club_name=player.get("CurrentTeam"),
            is_goalie=1,
            is_skater=0,
        )
        goalies.append(p)
    return goalies


def get_players_for_team(team_id: int, season: int, club_id: int, only_goalies = False, only_skaters  = False) -> list[Player]:
    url = f"{BASE_URL}/modules/mod_teamcardseasonstats/helper/getteamseasondata3.php"

    payload = {
        "teamid": team_id,
        "seasonnumber": season,
        "associationid": club_id
    }

    r = requests.post(url, data=payload, timeout=10)
    r.raise_for_status()
    data = r.json()

    players = []
    for p in data["Players"]:
        if p["RoleID"] == TOIMIHENKILÖ_ROLE_ID:
            continue  # skip non-players
          
        if only_goalies and p["RoleName"] != "Maalivahti":
            continue  # skip non-goalies

        if only_skaters and p["RoleName"] == "Maalivahti":
            continue  # skip goalies

        player = Player(
            person_id=parse_person_id(p["PersonID"]),
            birth_year=0,
            last_name=p["LastName"],
            first_name=p["FirstName"],
            jersey_number=int(p["JerseyNr"]) if p["JerseyNr"] is not None else None,
            role_name=p["RoleName"],
            is_goalie=1 if p["RoleName"] == "Maalivahti" else 0,
            is_skater=0 if p["RoleName"] == "Maalivahti" else 1,
            current_club_id=club_id
        )
        players.append(player)


    return players

def debug_main():
    goalies = get_goalies_in_series(series_id=4442, season=2026)
    for player in goalies:
        print(player)
        print()

if __name__ == "__main__":
    debug_main()
