# get_seasons_total_stats.py

from dataclasses import dataclass
from pyparsing import Opt
import requests 
from typing import Optional

@dataclass
class SeasonTeam:
    name: str
    team_id: int

@dataclass
class SeasonTeams:
    level_name: str
    teams: list[SeasonTeam]

@dataclass
class PlayerSeasonStats:
    pass

@dataclass
class GoalieSeasonStats:
    GoalieGames: Optional[int]
    GoaliePlayedGames: Optional[int]
    GoalieGoalsAgainst: Optional[int]
    GoalieToi: Optional[float]
    GoalieGaa: Optional[float]
    GoaliePoints: Optional[int]
    GoaliePenaltyMinutes: Optional[int]
    SeasonTeams: list[SeasonTeams]


@dataclass
class SkaterSeasonStats(PlayerSeasonStats):
    SkaterGames: Optional[int]
    SkaterGoals: Optional[int]
    SkaterGoalsPP: Optional[int]
    SkaterGoalsSH: Optional[int]
    SkaterGoalsWS: Optional[int]
    SkaterAssists: Optional[int]
    SkaterPoints: Optional[int]
    SkaterPenaltyMinutes: Optional[int]
    SeasonTeams: list[SeasonTeams]


BASE_URL = "https://leijonat.fi"


def parse_int(val) -> Optional[int]:
    if val in (None, "", " "):
        return None
    try:
        return int(val)
    except ValueError:
        return None


def parse_float(val) -> Optional[float]:
    if val in (None, "", " "):
        return None
    try:
        return float(val)
    except ValueError:
        return None


def toi_to_float(toi_str: str) -> Optional[float]:
    if not toi_str:
        return None

    parts = toi_str.split(":")
    if len(parts) != 2:
        return None
    
    minutes = int(parts[0])
    seconds = int(parts[1])
    total_minutes = minutes + seconds / 60.0
    return round(total_minutes, 2)


def parse_season_teams(data: dict) -> list[SeasonTeams]:
    result: list[SeasonTeams] = []

    for st in data.get("SeasonTeams", []):
        level_name = st.get("LevelName", "")
        teams_obj = st.get("Teams") or {}

        team_names = teams_obj.get("TeamName") or []
        team_ids = teams_obj.get("TeamID") or []

        # defensive: lengths might mismatch in weird data
        teams: list[SeasonTeam] = []
        for name, tid in zip(team_names, team_ids):
            teams.append(SeasonTeam(name=name, team_id=tid))

        result.append(SeasonTeams(level_name=level_name, teams=teams))

    return result


def parse_goalie_season_stats(data: dict) -> GoalieSeasonStats:
    season_teams = parse_season_teams(data)

    return GoalieSeasonStats(
        GoalieGames=parse_int(data.get("GoalieGames")),
        GoaliePlayedGames=parse_int(data.get("GoaliePlayedGames")),
        GoalieGoalsAgainst=parse_int(data.get("GoalieGoalsAgainst")),
        GoalieToi=toi_to_float(data.get("GoalieToi", "")),
        GoalieGaa=parse_float(data.get("GoalieGaa")),
        GoaliePoints=parse_int(data.get("GoaliePoints")),
        GoaliePenaltyMinutes=parse_int(data.get("GoaliePenaltyMinutes")),
        SeasonTeams=season_teams,
    )


def parse_skater_season_stats(data: dict) -> SkaterSeasonStats:
    season_teams = parse_season_teams(data)

    return SkaterSeasonStats(
        SkaterGames=parse_int(data.get("SkaterGames")),
        SkaterGoals=parse_int(data.get("SkaterGoals")),
        SkaterGoalsPP=parse_int(data.get("SkaterGoalsPP")),
        SkaterGoalsSH=parse_int(data.get("SkaterGoalsSH")),
        SkaterGoalsWS=parse_int(data.get("SkaterGoalsWS")),
        SkaterAssists=parse_int(data.get("SkaterAssists")),
        SkaterPoints=parse_int(data.get("SkaterPoints")),
        SkaterPenaltyMinutes=parse_int(data.get("SkaterPenaltyMinutes")),
        SeasonTeams=season_teams,
    )


def get_seasons_stats(lkq: str, season: int) -> GoalieSeasonStats | PlayerSeasonStats | None:
    """
    Fetch season-wide totals (GoalieGames, SkaterGames, SeasonTeams, etc.)
    for a single player in one season.
    """
    url = f"{BASE_URL}/modules/mod_playercardallstats/helper/getplayerallstats5.php"
    params = {
        "lkq": lkq,
        "age": 0,
        "season": season,
    }

    r = requests.post(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    if data["IsGoalieStats"] == "1":
        stats = parse_goalie_season_stats(data)
        return stats
    elif data["IsSkaterStats"] == "1":
        stats = parse_skater_season_stats(data)
        return stats
    else:
        raise ValueError("Unknown player type (not goalie or skater)")

def debug_main_goalie():
    stats = get_seasons_stats("254188654027658546758307", 2026)
    print(stats)


def debug_main_skater():
    stats = get_seasons_stats("361148704043430777370667", 2026)
    print(stats)


if __name__ == "__main__":
    debug_main_skater()