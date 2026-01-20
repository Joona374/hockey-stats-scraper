# get_season_series_stats.py

from dataclasses import dataclass
from typing import Optional
import requests
from .get_players_5 import Player
from .get_seasons_1 import Season
from utils import lkq_for_player, parse_float, parse_int, reformat_date

BASE_URL = "https://leijonat.fi"

@dataclass
class SkaterGame:
    game_date: str
    game_id: Optional[int] # Not actually but easier to handle as such
    home_team: str
    away_team: str
    goals: Optional[int]
    assists: Optional[int]
    points: Optional[int]
    pen_minutes: Optional[int]


@dataclass
class SkaterSerieStats:
    serie_id: Optional[int] # Not actually but easier to handle as such
    serie_name: str
    played_games: Optional[int]
    goals: Optional[int]
    assists: Optional[int]
    points: Optional[int]
    pen_minutes: Optional[int]
    team_names: list[str]
    games: list[SkaterGame]


@dataclass
class SkaterLevelStats:
    level_id: Optional[int] # Not actually but easier to handle as such
    level_name: str
    played_games: Optional[int]
    goals: Optional[int]
    assists: Optional[int]
    points: Optional[int]
    pen_minutes: Optional[int]
    team_names: list[str]
    series: list[SkaterSerieStats]


@dataclass
class SkaterSeriesSeasonStats:
    levels: list[SkaterLevelStats]
    all_games: list[SkaterGame]


@dataclass
class GoalieGame:
    game_date: str
    game_id: Optional[int]
    home_team: str
    away_team: str
    saves: Optional[int]
    goals_against: Optional[int]
    save_pct: Optional[float]
    season: int
    level_id: int


@dataclass
class GoalieSerieStats:
    serie_id: Optional[int]
    serie_name: str
    games_scheduled: Optional[int]  # InSerieGames
    games_played: Optional[int]  # InSeriePlayedGames
    saves: Optional[int]
    goals_against: Optional[int]
    save_pct: Optional[float]
    team_names: list[str]
    games: list[GoalieGame]


@dataclass
class GoalieLevelStats:
    level_id: Optional[int]
    level_name: str
    games_scheduled: Optional[int]  # InLevelGames
    games_played: Optional[int]  # InLevelPlayedGames
    saves: Optional[int]
    goals_against: Optional[int]
    save_pct: Optional[float]
    team_names: list[str]
    series: list[GoalieSerieStats]


@dataclass
class GoalieSeriesSeasonStats:
    levels: list[GoalieLevelStats]
    all_games: list[GoalieGame]  # flattened AllGoalieGames





def parse_skater_game(game_data: dict) -> SkaterGame:
    return SkaterGame(
        game_date=game_data.get("GameDate", ""),
        game_id=parse_int(game_data.get("GameID")),
        home_team=game_data.get("HomeTeamName", ""),
        away_team=game_data.get("AwayTeamName", ""),
        goals=parse_int(game_data.get("SkaterGoals")),
        assists=parse_int(game_data.get("SkaterAssists")),
        points=parse_int(game_data.get("SkaterPoints")),
        pen_minutes=parse_int(game_data.get("SkaterPenMinutes")),
    )


def parse_skater_serie(serie_data: dict) -> SkaterSerieStats:
    games_raw = serie_data.get("SerieGames", [])
    games = [parse_skater_game(g) for g in games_raw]

    team_names = [t.get("TeamName", "") for t in (serie_data.get("SerieTeams") or [])]

    return SkaterSerieStats(
        serie_id=parse_int(serie_data.get("SerieID")),
        serie_name=serie_data.get("SerieName", ""),
        played_games=parse_int(serie_data.get("PlayedSerieGames")),
        goals=parse_int(serie_data.get("SerieGoals")),
        assists=parse_int(serie_data.get("SerieAssists")),
        points=parse_int(serie_data.get("SeriePoints")),
        pen_minutes=parse_int(serie_data.get("SeriePenMinutes")),
        team_names=team_names,
        games=games,
    )


def parse_skater_level(level_data: dict) -> SkaterLevelStats:
    series_raw = level_data.get("LevelSeries", []) or []
    series = [parse_skater_serie(s) for s in series_raw]

    team_names = [t.get("TeamName", "") for t in (level_data.get("LevelTeams") or [])]

    return SkaterLevelStats(
        level_id=parse_int(level_data.get("LevelID")),
        level_name=level_data.get("LevelName", ""),
        played_games=parse_int(level_data.get("PlayedLevelGames")),
        goals=parse_int(level_data.get("LevelGoals")),
        assists=parse_int(level_data.get("LevelAssists")),
        points=parse_int(level_data.get("LevelPoints")),
        pen_minutes=parse_int(level_data.get("LevelPenMinutes")),
        team_names=team_names,
        series=series,
    )


def parse_all_skater_games(data: dict) -> list[SkaterGame]:
    games_raw = data.get("AllSkaterGames", [])
    return [parse_skater_game(g) for g in games_raw]


def parse_skater_series_season_stats(data: dict) -> SkaterSeriesSeasonStats:
    levels_raw = data.get("SkaterLevels", [])
    levels = [parse_skater_level(l) for l in levels_raw]
    all_games = parse_all_skater_games(data)
    return SkaterSeriesSeasonStats(levels=levels, all_games=all_games)


def get_skater_series_stats(lkq: str, season: int) -> SkaterSeriesSeasonStats:
    url = f"{BASE_URL}/modules/mod_playercardseriestats/helper/getplayerseriestats5.php"
    params = {
        "lkq": lkq,
        "age": 0,
        "season": season,
        "isgoalie": 0,
        "isskater": 1,
    }

    r = requests.post(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()

    return parse_skater_series_season_stats(data)


def parse_goalie_game(game_data: dict) -> GoalieGame:
    game_date=reformat_date(game_data.get("GameDate", ""))
    if not game_date:
        game_date = "0000-00-00"

    return GoalieGame(
        game_date=game_date,
        game_id=parse_int(game_data.get("GameID")),
        home_team=game_data.get("HomeTeamName", ""),
        away_team=game_data.get("AwayTeamName", ""),
        saves=parse_int(game_data.get("GoalieSaves")),
        goals_against=parse_int(game_data.get("GoalieGoalsAgainst")),
        save_pct=parse_float(game_data.get("GoalieSavePerc")),
        season=0000,
        level_id=0
    )


def parse_goalie_serie(serie_data: dict) -> GoalieSerieStats:
    games_raw = serie_data.get("SerieGames") or []
    games = [parse_goalie_game(g) for g in games_raw]

    team_names = [t.get("TeamName", "") for t in (serie_data.get("SerieTeams") or [])]

    return GoalieSerieStats(
        serie_id=parse_int(serie_data.get("SerieID")),
        serie_name=serie_data.get("SerieName", ""),
        games_scheduled=parse_int(serie_data.get("InSerieGames")),
        games_played=parse_int(serie_data.get("InSeriePlayedGames")),
        saves=parse_int(serie_data.get("SerieSaves")),
        goals_against=parse_int(serie_data.get("SerieGoalsAgainst")),
        save_pct=parse_float(serie_data.get("SerieSavePerc")),
        team_names=team_names,
        games=games,
    )


# def parse_goalie_level(level_data: dict) -> GoalieLevelStats:
#     series_raw = level_data.get("LevelSeries") or []
#     series = [parse_goalie_serie(s) for s in series_raw]

#     team_names = [t.get("TeamName", "") for t in (level_data.get("LevelTeams") or [])]

#     return GoalieLevelStats(
#         level_id=parse_int(level_data.get("LevelID")),
#         level_name=level_data.get("LevelName", ""),
#         games_scheduled=parse_int(level_data.get("InLevelGames")),
#         games_played=parse_int(level_data.get("InLevelPlayedGames")),
#         saves=parse_int(level_data.get("LevelSaves")),
#         goals_against=parse_int(level_data.get("LevelGoalsAgainst")),
#         save_pct=parse_float(level_data.get("LevelSavePerc")),
#         team_names=team_names,
#         series=series,
#     )


def parse_all_goalie_games(data: dict) -> list[GoalieGame]:
    games_raw = data.get("AllGoalieGames") or []
    return [parse_goalie_game(g) for g in games_raw]


def parse_player_series_season_stats(data: dict, player: Player) -> GoalieSeriesSeasonStats | SkaterSeriesSeasonStats:
    print(player)
    if player.is_goalie:
        levels_raw = data.get("GoalieLevels") or []
        levels = [parse_goalie_level(l) for l in levels_raw]
        all_games = parse_all_goalie_games(data)
        return GoalieSeriesSeasonStats(levels=levels, all_games=all_games)

    else:
        print("Parsing skater stats")
        levels_raw = data.get("SkaterLevels") or []
        levels = [parse_skater_level(l) for l in levels_raw]
        all_games = parse_all_skater_games(data)
        return SkaterSeriesSeasonStats(levels=levels, all_games=all_games)


def get_player_series_stats(player: Player, season: int) -> GoalieSeriesSeasonStats | SkaterSeriesSeasonStats:
    lkq = lkq_for_player(player)

    url = f"{BASE_URL}/modules/mod_playercardseriestats/helper/getplayerseriestats5.php"
    params = {
        "lkq": lkq,
        "age": 0,
        "season": season,
        "isgoalie": 1,
        "isskater": 0,
    }

    r = requests.post(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()

    return parse_player_series_season_stats(data, player)


def debug_player():
    test_goalie = Player(
        person_id="40382596",
        birth_year=2009,
        last_name="Vertti",
        first_name="Haataja",
        jersey_number=31,
        role_name="Maalivahti",
        current_club_name="HIFK",
        current_club_id=None,
        is_skater=0,
        is_goalie=1
    )

    test_skater = Player(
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

    season = 2026

    stats = get_player_series_stats(test_goalie, season)

    print(stats)
    print("\nAll games:")
    for game in stats.all_games:
        print(game)

if __name__ == "__main__":
    debug_player()
