from scraper.get_seasons_1 import get_seasons, Season
from scraper.get_levels_2 import get_levels, Level
from scraper.get_stats_group_3 import get_stat_groups, StatGroup
from scraper.get_teams_4 import get_teams_in_statgroup, Team
from scraper.get_players_5 import get_players_for_team, Player, get_goalies_in_series
from scraper.get_birth_years_6a import get_birth_years_for_players
from scraper.get_latest_club_6b import get_lastest_club_for_players
from scraper.get_seasons_with_stats_8 import (
    get_seasons_with_stats_for_player,
)
from scraper.get_season_series_stats_8b import get_player_series_stats, GoalieSeriesSeasonStats, SkaterSeriesSeasonStats, GoalieLevelStats, SkaterLevelStats, GoalieSerieStats
from scraper.get_all_game_on_season_8d import get_all_stats_for_player, GoalieSeason, SkaterSeason
from scraper.database import init_db, insert_players, get_all_players, insert_goalie_games
from utils import calculate_seasons_to_scrape_for_player, get_games_from_season_stats, DONT_SCRAPE_LEVELS
class FIHAScraper:

    def scrape_and_insert_birth_years_for_goalies_in_db(self, players: list[Player] | None = None):
        print("Scraping birth years for goalies missing birth year...")
        if not players:
            players = get_all_players()

        goalies_missing_birth_year: list[Player] = []
        for player in players:
            if player.role_name == "Maalivahti" and player.birth_year == 0:
                goalies_missing_birth_year.append(player)
        print(f"Goalies missing birth year: {len(goalies_missing_birth_year)}")

        get_birth_years_for_players(goalies_missing_birth_year, season=2026)

        insert_players(goalies_missing_birth_year)

    def scrape_and_insert_latest_clubs_for_players_in_db(self, players: list[Player] | None = None):
        print("Scraping latest clubs for players missing latest club...")
        if not players:
            players = get_all_players()

        get_lastest_club_for_players(players)

        insert_players(players)

    def scrape_and_insert_games_for_players_in_db(self, players: list[Player] | None = None):
        import time
        print("\nScraping games for players...")

        if not players:
            players = get_all_players()

        for idx, player in enumerate(players):
            if idx % 10 == 0:
                print(f"Scraping games for player {idx + 1}/{len(players)}: {player.first_name} {player.last_name} ({player.person_id})")
            scrape_start = time.time()
            stats = get_all_stats_for_player(player)
            if player.is_goalie:
                games = get_games_from_season_stats(stats)
                insert_goalie_games(player, games)  # type: ignore
                scrape_end = time.time()
                print(f"  Scraped stats in {scrape_end - scrape_start:.2f} seconds")

            else:
                raise NotImplementedError("Skater game insertion not implemented yet")

    def example_scrape(self):
        # 1) Just get a LIST of seasons on the FIHA site.
        # Season(number=2026, name='2025-2026')
        seasons = get_seasons()

        # 2) For each season get a LIST of levels available
        # Level(id=77, name='U20 SM-sarja'), Level(id=82, name='U18 Mestis'),
        levels_for_season = get_levels(season=seasons[0].number)

        # 3) For each level get a LIST of stat groups / serieses available
        # StatGroup(id=6590, name="U20 SM-sarja", season=2026, level_id=77)
        stat_groups_for_level = get_stat_groups(season=seasons[0].number, level_id=levels_for_season[11].id)

        # 4) For each stat group get a LIST of teams participating
        # Team(id=644217895, name="Pelicans", club_id=10114452, img_url="2026/10114452.png")
        teams_for_statgroup = get_teams_in_statgroup(season=seasons[0].number, statgroup_id=stat_groups_for_level[0].id)

        # 5) For each team get a LIST of players on the season
        # Player(person_id='40278965', birth_year=0, last_name='MEISERI', first_name='Niklas', jersey_number=72, role_name='Hyökkääjä')
        players_for_team = get_players_for_team(team_id=teams_for_statgroup[11].id, season=seasons[0].number, club_id=teams_for_statgroup[11].club_id or 0, only_goalies=True)

        # 6) For each player get their birth year
        get_birth_years_for_players(players_for_team, season=seasons[0].number)

        # 7) For each player we only scrape seasons where their biological age is U14-U21
        seasons_to_scrape = calculate_seasons_to_scrape_for_player(players_for_team[0], seasons)

        # 8) Find for which seasons (at which levels / serieses) the player as data in the FIHA site
        player_seasons = get_seasons_with_stats_for_player(players_for_team[0])
        print(f"Player seasons with stats for player {players_for_team[0].first_name} {players_for_team[0].last_name}:")
        for ps in player_seasons:
            print(ps)

    def scrape_goalies_to_db(self):

        # 1) Just get a LIST of seasons on the FIHA site.
        seasons = get_seasons()

        # 2) Init a dict to hold unique goalies found
        goalies_already_in_db: dict[str, Player] = {p.person_id: p for p in get_all_players() if p.role_name == "Maalivahti"}

        # 3) For each season get a LIST of levels available
        for season in seasons:
            new_goalies: dict[str, Player] = {}

            # Debug start time for season
            levels_for_season = get_levels(season=season.number)
            print(f"-------------- SEASON {season.name} --------------")
            for level in levels_for_season:

                if level.id in DONT_SCRAPE_LEVELS:
                    continue
                print(f"\n-------------- {level.name} --------------")
                new_goalies_on_level = []

                # 4) For each level get a LIST of stat groups / serieses available

                stat_groups_for_level = get_stat_groups(
                    season=season.number, level_id=level.id
                )

                for stat_group in stat_groups_for_level:

                    # 5) For each stat group get a LIST of teams participating
                    teams_for_statgroup = get_teams_in_statgroup(
                        season=season.number, statgroup_id=stat_group.id
                    )

                    # 6) For each team get a LIST of goalies on the season
                    for team in teams_for_statgroup:
                        teams_goalies = get_players_for_team(
                            team_id=team.id,
                            season=season.number,
                            club_id=team.club_id or 0,
                            only_goalies=True,
                        )

                        # 7) Add unique goalies to the dict
                        for goalie in teams_goalies:
                            if goalie.person_id not in goalies_already_in_db and goalie.person_id not in new_goalies:
                                new_goalies[goalie.person_id] = goalie
                                new_goalies_on_level.append(goalie)

                # 8) Insert new goalies into the database
                print(
                    f"Inserting {len(new_goalies_on_level)} new goalies from level {level.name}"
                )
                insert_players(new_goalies_on_level)
                print(f"Total so far: {len(goalies_already_in_db)}")

            goalies_already_in_db.update({g.person_id: g for g in new_goalies_on_level})
            goalies_to_add = list(new_goalies.values())
            print(f"Total new goalies this season: {len(goalies_to_add)}")
            print(f"Total goalies in DB so far: {len(goalies_already_in_db)}")
            self.scrape_and_insert_birth_years_for_goalies_in_db(goalies_to_add)
            self.scrape_and_insert_latest_clubs_for_players_in_db(goalies_to_add)
            self.scrape_and_insert_games_for_players_in_db(goalies_to_add)

        print("Finished scraping goalies to DB")

    def scrape_goalies_to_db_2(self):

        # 1) Just get a LIST of seasons on the FIHA site.
        seasons = get_seasons()

        # 2) Init a dict to hold unique goalies found
        goalies_already_in_db: dict[str, Player] = {
            p.person_id: p for p in get_all_players() if p.role_name == "Maalivahti"
        }

        # 3) For each season get a LIST of levels available
        for season in seasons:
            new_goalies: dict[str, Player] = {}

            # Debug start time for season
            levels_for_season = get_levels(season=season.number)
            print(f"-------------- SEASON {season.name} --------------")
            for level in levels_for_season:
                if level.id in DONT_SCRAPE_LEVELS:
                    continue

                print(f"\n-------------- {level.name} --------------")
                new_goalies_on_level = []

                # 4) For each level get a LIST of stat groups / serieses available
                stat_groups_for_level = get_stat_groups(
                    season=season.number, level_id=level.id
                )

                for stat_group in stat_groups_for_level:
                    # 5) For each stat group get a list of goalies participating
                    series_goalies = get_goalies_in_series(series_id=stat_group.id, season=season.number)

                    # 6) Add unique goalies to the dict
                    for goalie in series_goalies:
                        if (goalie.person_id not in goalies_already_in_db and goalie.person_id not in new_goalies):
                            new_goalies[goalie.person_id] = goalie
                            new_goalies_on_level.append(goalie)

                # 8) Insert new goalies into the database
                print(f"Inserting {len(new_goalies_on_level)} new goalies from level {level.name}")
                insert_players(new_goalies_on_level)
                print(f"Total so far: {len(goalies_already_in_db) + len(new_goalies_on_level)}")

                goalies_already_in_db.update({g.person_id: g for g in new_goalies_on_level})
        
            goalies_to_add = list(new_goalies.values())
            print(f"Total new goalies this season: {len(goalies_to_add)}")
            print(f"Total goalies in DB so far: {len(goalies_already_in_db)}\n")
            self.scrape_and_insert_games_for_players_in_db(goalies_to_add)

        print("Finished scraping goalies to DB")


def main():
    init_db()
    scraper = FIHAScraper()
    goalies_to_add = get_all_players()
    scraper.scrape_and_insert_games_for_players_in_db(goalies_to_add)


if __name__ == "__main__":
    main()
