import sqlite3
from contextlib import contextmanager
from typing import Generator
from scraper.get_players_5 import Player
from scraper.get_all_game_on_season_8d import GoalieGame

DATABASE_PATH = "data.db"


def init_db():
    """Initialize the database with the players table."""
    conn = sqlite3.connect(DATABASE_PATH)
    # Ensure SQLite enforces foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            person_id TEXT PRIMARY KEY,
            birth_year INTEGER NOT NULL,
            last_name TEXT NOT NULL,
            first_name TEXT NOT NULL,
            jersey_number INTEGER,
            role_name TEXT NOT NULL,
            current_club_id INTEGER,
            current_club_name TEXT,
            is_goalie INTEGER NOT NULL,
            is_skater INTEGER NOT NULL
        )
    """)

    # TODO: Add a foreign key relationship between players and games tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skater_games (
            person_id TEXT NOT NULL,
            game_date TEXT NOT NULL,
            game_id INTEGER,
            home_team TEXT NOT NULL,
            away_team TEXT NOT NULL,
            goals INTEGER,
            assists INTEGER,
            points INTEGER,
            pen_minutes INTEGER,
            FOREIGN KEY(person_id) REFERENCES players(person_id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS goalie_games (
            person_id TEXT NOT NULL,
            game_date TEXT NOT NULL,
            game_id INTEGER,
            home_team TEXT NOT NULL,
            away_team TEXT NOT NULL,
            saves INTEGER,
            goals_against INTEGER,
            save_perc REAL,
            level_id INTEGER,
            level_name TEXT,
            serie_id INTEGER,
            serie_name TEXT,
            FOREIGN KEY(person_id) REFERENCES players(person_id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


@contextmanager
def get_db_connection() -> Generator[sqlite3.Connection, None, None]:
    """Context manager for database connections."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


############# PLAYER FUNCTIONS #############

def insert_player(player: Player):
    """Insert a single player into the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO players 
            (person_id, birth_year, last_name, first_name, jersey_number, role_name)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            player.person_id,
            player.birth_year,
            player.last_name,
            player.first_name,
            player.jersey_number,
            player.role_name
        ))
        conn.commit()


def insert_players(players: list[Player]):
    """Insert multiple players into the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.executemany("""
            INSERT OR REPLACE INTO players 
            (person_id, birth_year, last_name, first_name, jersey_number, role_name, current_club_id, current_club_name, is_goalie, is_skater)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [(
            p.person_id,
            p.birth_year,
            p.last_name,
            p.first_name,
            p.jersey_number,
            p.role_name,
            p.current_club_id,
            p.current_club_name,
            p.is_goalie,
            p.is_skater
        ) for p in players])
        conn.commit()


def get_player(person_id: str) -> Player | None:
    """Retrieve a player by person_id."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT person_id, birth_year, last_name, first_name, jersey_number, role_name
            FROM players
            WHERE person_id = ?
        """, (person_id,))
        row = cursor.fetchone()
        
        if row:
            return Player(
                person_id=row[0],
                birth_year=row[1],
                last_name=row[2],
                first_name=row[3],
                jersey_number=row[4],
                role_name=row[5],
                current_club_id=row[6],
                current_club_name=row[7],
                is_goalie=row[8],
                is_skater=row[9]
            )
        return None


def get_all_players() -> list[Player]:
    """Retrieve all players from the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT person_id, birth_year, last_name, first_name, jersey_number, role_name, current_club_id, current_club_name, is_goalie, is_skater
            FROM players
        """)
        rows = cursor.fetchall()
        
        return [Player(
            person_id=row[0],
            birth_year=row[1],
            last_name=row[2],
            first_name=row[3],
            jersey_number=row[4],
            role_name=row[5],
            current_club_id=row[6] or None,
            current_club_name=row[7] or None,
            is_goalie=row[8],
            is_skater=row[9]
        ) for row in rows]


def delete_player(person_id: str):
    """Delete a player by person_id."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM players WHERE person_id = ?", (person_id,))
        conn.commit()


def clear_all_players():
    """Delete all players from the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM players")
        conn.commit()

############# PLAYER FUNCTIONS #############


############# GOALIE GAME FUNCTIONS #############
def insert_goalie_game(player:Player, game: GoalieGame):
    """Insert a single goalie game into the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO goalie_games 
            (person_id, game_date, game_id, home_team, away_team, saves, goals_against, save_perc, level_id, level_name, serie_id, serie_name)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
         """, (
            player.person_id,
            game.game_date,
            game.game_id,
            game.home_team_name,
            game.away_team_name,
            game.saves,
            game.goals_against,
            game.save_perc,
            game.level_id,
            game.level_name,
            game.serie_id,
            game.serie_name
         ))
        conn.commit()

def insert_goalie_games(player: Player, games: list[GoalieGame]):
    """Insert multiple goalie games into the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.executemany("""
            INSERT INTO goalie_games 
            (person_id, game_date, game_id, home_team, away_team, saves, goals_against, save_perc, level_id, level_name, serie_id, serie_name)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
         """, [(
            player.person_id,
            g.game_date,
            g.game_id,
            g.home_team_name,
            g.away_team_name,
            g.saves,
            g.goals_against,
            g.save_perc,
            g.level_id,
            g.level_name,
            g.serie_id,
            g.serie_name
            ) for g in games])
        conn.commit()

def get_all_goalie_games() -> list[GoalieGame]:
    """Retrieve all goalie games from the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT game_date, game_id, home_team, away_team, saves, goals_against, save_perc, level_id, level_name, serie_id, serie_name
            FROM goalie_games
        """)
        rows = cursor.fetchall()
        
        return [GoalieGame(
            game_date=row[0],
            game_id=row[1],
            home_team_name=row[2],
            away_team_name=row[3],
            saves=row[4],
            goals_against=row[5],
            save_perc=row[6],
            level_id=row[7],
            level_name=row[8],
            serie_id=row[9],
            serie_name=row[10]
        ) for row in rows]

def get_goalie_games_by_player(player: Player) -> list[GoalieGame]:
    """Retrieve goalie games for a specific player by person_id."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT gg.game_date, gg.game_id, gg.home_team, gg.away_team, gg.saves, gg.goals_against, gg.save_pct
            FROM goalie_games gg
            JOIN players p ON gg.person_id = p.person_id
            WHERE p.person_id = ? AND p.is_goalie = 1
        """, (player.person_id,))
        rows = cursor.fetchall()

        return [
            GoalieGame(
                game_date=row[0],
                game_id=row[1],
                home_team_name=row[2],
                away_team_name=row[3],
                saves=row[4],
                goals_against=row[5],
                save_perc=row[6],
                level_id=row[7],
                level_name=row[8],
                serie_id=row[9],
                serie_name=row[10],
            )
            for row in rows
        ]

############# GOALIE GAME FUNCTIONS #############
