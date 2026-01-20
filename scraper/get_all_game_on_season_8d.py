from ast import parse
import time

from scraper.get_seasons_1 import Season, get_seasons
from .get_players_5 import Player

from utils import calculate_seasons_to_scrape_for_player, reformat_date, parse_int, lkq_for_player, TEST_GOALIE
import requests
from concurrent.futures import ThreadPoolExecutor
import aiohttp
import asyncio

from dataclasses import dataclass

@dataclass
class GoalieGame:
    game_id: int
    game_date: str
    away_team_name: str
    home_team_name: str

    goals_against: int
    saves: int
    save_perc: float

    level_id: int
    level_name: str

    serie_id: int
    serie_name: str

@dataclass
class GoalieSeries:
    serie_id: int
    serie_name: str
    games: list[GoalieGame]

@dataclass
class GoalieLevel:
    level_id: int
    level_name: str
    series: list[GoalieSeries]

@dataclass
class GoalieSeason:
    season: int
    season_name: str
    levels: list[GoalieLevel]

@dataclass
class SkaterGame:
    game_id: int
    game_date: str
    away_team_name: str
    home_team_name: str

    goals: int
    assists: int
    points: int

    level_id: int
    level_name: str


@dataclass
class SkaterSeason:
    season: int
    season_name: str
    levels: list[GoalieLevel]


def parse_goalie_game(game_data: dict, level_id: int, level_name: str, series_id: int, series_name: str) -> GoalieGame:
    game_id = parse_int(game_data.get("GameID"))
    if game_id is None:
        raise ValueError(f"Invalid GameID in goalie game game_data: {game_data}")

    game_date = reformat_date(game_data.get("GameDate"))
    if game_date is None:
        raise ValueError(f"Invalid GameDate in goalie game game_data: {game_data}")

    home_team = game_data.get("HomeTeamName")
    away_team = game_data.get("AwayTeamName")
    if home_team is None or away_team is None:
        raise ValueError(f"Invalid team names in goalie game game_data: {game_data}")

    goals_against = parse_int(game_data.get("GoalieGoalsAgainst"))
    saves = parse_int(game_data.get("GoalieSaves"))

    if goals_against is None or saves is None:
        raise ValueError(f"Invalid goalie stats in goalie game game_data: {game_data}")
    
    save_perc = (saves / (saves + goals_against) * 100) if (saves + goals_against) > 0 else 0.0

    return GoalieGame(
        game_id=game_id,
        game_date=game_date,
        away_team_name=away_team,
        home_team_name=home_team,
        goals_against=goals_against,
        saves=saves,
        save_perc=save_perc,
        level_id=level_id,
        level_name=level_name,
        serie_id=series_id,
        serie_name=series_name,
    )

def parse_goalies_games_on_series(serie_games: list[dict], level_id: int, level_name: str, serie_id: int, serie_name: str) -> list[GoalieGame]:
    games_on_series: list[GoalieGame] = []
    for game in serie_games:
        try:
            games_on_series.append(parse_goalie_game(game, level_id, level_name, serie_id, serie_name))
        except ValueError as e:
            continue

    return games_on_series


def parse_goalies_series_on_level(series: list[dict], level_id: int, level_name: str) -> list[GoalieSeries]:
    goalie_series: list[GoalieSeries] = []

    for serie_data in series:
        serie_id = parse_int(serie_data.get("SerieID"))
        serie_name = serie_data.get("SerieName")
        serie_games = serie_data.get("SerieGames", [])

        if serie_id is None or serie_name is None:
            raise ValueError(f"Invalid serie data in player serie stats: {serie_data}")
        
        goalie_serie = GoalieSeries(
            serie_id=serie_id,
            serie_name=serie_name,
            games=parse_goalies_games_on_series(serie_games, level_id, level_name, serie_id, serie_name)
        )
        goalie_series.append(goalie_serie)

    return goalie_series


def parse_goalie_levels_on_season(levels: list[dict], season: int) -> list[GoalieLevel]:
    goalie_levels: list[GoalieLevel] = []

    for level_data in levels:
        level_id = parse_int(level_data.get("LevelID"))
        level_name = level_data.get("LevelName")
        level_series = level_data.get("LevelSeries", [])

        if level_id is None or level_name is None:
            raise ValueError(f"Invalid level data in player level stats: {level_data}")

        goalie_level = GoalieLevel(
            level_id=level_id,
            level_name=level_name,
            series=parse_goalies_series_on_level(level_series, level_id, level_name),
        )
        goalie_levels.append(goalie_level)

    return goalie_levels

BASE_URL = "https://www.leijonat.fi/modules/mod_playercardseriestats/helper/getplayerseriestats5.php"


async def _fetch_season_data_async(session, player, season_number):
    params = {
        "lkq": lkq_for_player(player),
        "age": 0,
        "season": season_number,
        "isgoalie": player.is_goalie,
        "isskater": player.is_skater,
    }
    async with session.post(BASE_URL, params=params) as resp:
        resp.raise_for_status()
        return await resp.json()


def _fetch_season_data(player: Player, season_number: int) -> dict:
    params = {
        "lkq": lkq_for_player(player),
        "age": 0,
        "season": season_number,
        "isgoalie": player.is_goalie,
        "isskater": player.is_skater,
    }

    for attempt in range(3):
        try:
            r = requests.post(BASE_URL, params=params, timeout=10)
            r.raise_for_status()
            return r.json()
        except requests.HTTPError as e:
            if r.status_code in (502, 503, 504):
                time.sleep(0.4 * (attempt + 1))  # simple backoff
                continue
            raise

    raise RuntimeError(f"Failed to fetch season {season_number} after retries")

def get_season_stats_for_player(player: Player, season: Season) -> GoalieSeason | SkaterSeason:
    data = _fetch_season_data(player, season.number)

    if player.is_goalie:
        levels_on_season = data.get("GoalieLevels", [])
        if not levels_on_season:
            return GoalieSeason(
                season=season.number,
                season_name=season.name,
                levels=[]
            )

        return GoalieSeason(
            season=season.number,
            season_name=season.name,
            levels=parse_goalie_levels_on_season(levels_on_season, season.number),
        )

    else:
        return SkaterSeason(
            season=season.number,
            season_name=season.name,
            levels=[],
        )


async def get_season_stats_for_player_async(session, player: Player, season: Season):
    data = await _fetch_season_data_async(session, player, season.number)

    if player.is_goalie:
        levels_on_season = data.get("GoalieLevels", [])
        if not levels_on_season:
            return GoalieSeason(
                season=season.number, season_name=season.name, levels=[]
            )

        return GoalieSeason(
            season=season.number,
            season_name=season.name,
            levels=parse_goalie_levels_on_season(levels_on_season, season.number),
        )

    else:
        return SkaterSeason(
            season=season.number,
            season_name=season.name,
            levels=[],
        )


def get_all_stats_for_player(player: Player) -> list[GoalieSeason | SkaterSeason]:
    seasons_to_scrape = calculate_seasons_to_scrape_for_player(player, get_seasons())

    def fetch(season):
        return get_season_stats_for_player(player, season)

    # Tune max_workers to number of seasons (5–10 is usually fine)
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(fetch, seasons_to_scrape))

    return results


async def get_all_stats_for_player_async(player):
    seasons = calculate_seasons_to_scrape_for_player(player, get_seasons())

    async with aiohttp.ClientSession() as session:
        tasks = [get_season_stats_for_player_async(session, player, s) for s in seasons]
        return await asyncio.gather(*tasks)


def debug_main():
    get_all_stats_for_player(TEST_GOALIE)

if __name__ == "__main__":
    debug_main()
