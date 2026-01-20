from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scraper.get_all_game_on_season_8d import (
        GoalieSeason,
        SkaterSeason,
        GoalieGame,
        SkaterGame,
    )

from scraper.get_players_5 import Player
from scraper.get_seasons_1 import Season    

def lkq_for_player(player: Player) -> str:
    return f"00000000{player.person_id}00000000"


def reformat_date(date_str: str | None) -> str | None:
    if date_str is None:
        return None

    parts = date_str.split(".")
    if len(parts) != 3:
        return date_str  # Return as is if format is unexpected
    day, month, year = parts
    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"


def parse_int(val) -> int | None:
    if val in (None, "", " "):
        return None
    try:
        return int(val)
    except ValueError:
        return None


def parse_float(val) -> float | None:
    if val in (None, "", " "):
        return None
    try:
        return float(val)
    except ValueError:
        return None

def calculate_seasons_to_scrape_for_player(player: Player, seasons: list[Season]) -> list[Season]:
    seasons_to_scrape = []
    for season in seasons:
        age_in_season = season.number - player.birth_year
        if 14 <= age_in_season <= 21:
            seasons_to_scrape.append(season)
    return seasons_to_scrape

def get_games_from_season_stats(season_stats: list[GoalieSeason | SkaterSeason]) -> list[GoalieGame] | list[SkaterGame]:
    games: list[GoalieGame] | list[SkaterGame] = []
    for season in season_stats:
        for level in season.levels:
            for serie in level.series:
                for game in serie.games:
                    games.append(game) # type: ignore
    return games

TEST_GOALIE = Player(
    person_id="40382596",
    birth_year=2009,
    last_name="Vertti",
    first_name="Haataja",
    jersey_number=31,
    role_name="Maalivahti",
    current_club_name="HIFK",
    current_club_id=None,
    is_skater=0,
    is_goalie=1,
)

TEST_SKATER = Player(
    person_id="40185186",
    birth_year=2009,
    last_name="Joel",
    first_name="Kontio",
    jersey_number=31,
    role_name="Maalivahti",
    current_club_name="HIFK",
    current_club_id=None,
    is_skater=1,
    is_goalie=0,
)

# Ids of levels we DO NOT want to scrape (beer leagues, young kids, womens leagues, etc)
DONT_SCRAPE_LEVELS = [
    4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 37,
    38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 
    48, 49, 50, 53, 54, 55, 56, 57, 58, 61, 
    62, 63, 65, 66, 67, 68, 69, 70, 71, 72, 73, 
    74, 75, 76, 84, 101, 102, 103, 104, 105, 106, 
    107, 108, 109, 110, 111, 112, 113, 116, 
    117, 118, 119, 120, 121, 124, 125, 126, 127,
    133, 134, 136, 137, 139, 140, 141, 142, 
    143, 145, 146, 150, 151, 152, 153, 154,
    128, 130, 131, 132, 123, 135 #NATIONAL TEAMS
    ] # fmt: skip