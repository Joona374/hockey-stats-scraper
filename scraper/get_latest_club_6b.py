import requests
from scraper.get_players_5 import Player

def get_latest_club_for_player(player: Player) -> str | None:
    BASE_URL = "https://www.leijonat.fi/modules/mod_playercardmain/helper/getplayerbasicdata6.php"
    lkq = f"00000000{player.person_id}00000000"

    print(f"Getting latest club for player {player.first_name} {player.last_name} (ID: {player.person_id})")

    payload = {
        "lkq": lkq,
    }

    # 1. Make request
    r = requests.post(BASE_URL, data=payload, timeout=10)
    r.raise_for_status()
    data = r.json()

    club = data.get("AssociationName", None)
    return club


def fill_missing_latest_clubs(players_without_club: dict[str, Player]) -> None:
    for i, player in enumerate(players_without_club.values()):
        if i > 0 and i % 10 == 0:
            print(f"Processed {i}/{len(players_without_club)} players for latest club...")

        latest_club = get_latest_club_for_player(player)
        if latest_club is not None:
            player.current_club_name = latest_club


def get_lastest_club_for_players(players: list[Player]) -> None:
    players_without_club: dict[str, Player] = {player.person_id: player for player in players if player.current_club_name == "" or player.current_club_name is None}
    fill_missing_latest_clubs(players_without_club)

def debug_main():
    players_without_club = {
        '40123956': Player(person_id='40123956', birth_year=0, last_name='LATTU', first_name='Jasper', jersey_number=30, role_name='Maalivahti'),
        '40278988': Player(person_id='40278988', birth_year=0, last_name='UOTILA', first_name='Jaakko', jersey_number=31, role_name='Maalivahti'),
        '60862726': Player(person_id='60862726', birth_year=0, last_name='POLETIN', first_name='Frantisek', jersey_number=33, role_name='Maalivahti'),
        '40211562': Player(person_id='40211562', birth_year=0, last_name='HONKANEN', first_name='Juuso', jersey_number=None, role_name='Puolustaja'),
        '40425652': Player(person_id='40425652', birth_year=0, last_name='PANTSARI', first_name='Veikka', jersey_number=None, role_name='Puolustaja'),
        '60860887': Player(person_id='60860887', birth_year=0, last_name='HUZEVKA', first_name='Samuel', jersey_number=3, role_name='Puolustaja'),
        '33684419': Player(person_id='33684419', birth_year=0, last_name='NURMI', first_name='Valtteri', jersey_number=4, role_name='Puolustaja'),
        '40207145': Player(person_id='40207145', birth_year=0, last_name='PERÄAHO', first_name='Elmer', jersey_number=5, role_name='Puolustaja'),
        '40078140': Player(person_id='40078140', birth_year=0, last_name='MATTILA', first_name='Lauri', jersey_number=6, role_name='Puolustaja'),
        '40331151': Player(person_id='40331151', birth_year=0, last_name='ALALAURI', first_name='Samu', jersey_number=8, role_name='Puolustaja'),
        '40199934': Player(person_id='40199934', birth_year=0, last_name='RANTANEN', first_name='Lauri', jersey_number=12, role_name='Puolustaja'),
        '40127470': Player(person_id='40127470', birth_year=0, last_name='VAUHKONEN', first_name='Verneri', jersey_number=18, role_name='Puolustaja'),
        '40453756': Player(person_id='40453756', birth_year=0, last_name='KASURINEN', first_name='Mici', jersey_number=23, role_name='Puolustaja'),
        '40209283': Player(person_id='40209283', birth_year=0, last_name='SINISALO', first_name='Noa', jersey_number=25, role_name='Puolustaja'),
        '40180881': Player(person_id='40180881', birth_year=0, last_name='AMHAMDI', first_name='Onni', jersey_number=49, role_name='Puolustaja'),
        '40044761': Player(person_id='40044761', birth_year=0, last_name='UUSIKARTANO', first_name='Roope', jersey_number=77, role_name='Puolustaja'),
        '40046634': Player(person_id='40046634', birth_year=0, last_name='PAQVALIN', first_name='Arttu', jersey_number=81, role_name='Puolustaja'),
        '40218056': Player(person_id='40218056', birth_year=0, last_name='NIKULA', first_name='Arttu', jersey_number=None, role_name='Hyökkääjä'),
        '40342814': Player(person_id='40342814', birth_year=0, last_name='TORVINEN', first_name='Joakim', jersey_number=None, role_name='Hyökkääjä'),
        '40185186': Player(person_id='40185186', birth_year=0, last_name='KONTIO', first_name='Joel', jersey_number=9, role_name='Hyökkääjä'),
        '34367379': Player(person_id='34367379', birth_year=0, last_name='KOKKO', first_name='Aatu', jersey_number=10, role_name='Hyökkääjä'),
        '40127461': Player(person_id='40127461', birth_year=0, last_name='KOSKINEN', first_name='Leevi', jersey_number=14, role_name='Hyökkääjä'),
        '40195543': Player(person_id='40195543', birth_year=0, last_name='PIETILÄINEN', first_name='Onni', jersey_number=15, role_name='Hyökkääjä'),
        '40202771': Player(person_id='40202771', birth_year=0, last_name='SIVONEN', first_name='Vilho', jersey_number=16, role_name='Hyökkääjä'),
        '40179812': Player(person_id='40179812', birth_year=0, last_name='HAIKALA', first_name='Vertti', jersey_number=19, role_name='Hyökkääjä'),
        '40300803': Player(person_id='40300803', birth_year=0, last_name='SIPILÄ', first_name='Severi', jersey_number=20, role_name='Hyökkääjä'),
        '40053035': Player(person_id='40053035', birth_year=0, last_name='BÄF', first_name='Jooa', jersey_number=22, role_name='Hyökkääjä'),
        '40050364': Player(person_id='40050364', birth_year=0, last_name='PAQVALIN', first_name='Joonas', jersey_number=24, role_name='Hyökkääjä'),
        '40068324': Player(person_id='40068324', birth_year=0, last_name='RINTALA', first_name='Aleksi', jersey_number=28, role_name='Hyökkääjä'),
        '40040845': Player(person_id='40040845', birth_year=0, last_name='KETTUNEN', first_name='Anton', jersey_number=28, role_name='Hyökkääjä'),
        '40118458': Player(person_id='40118458', birth_year=0, last_name='ARKKO', first_name='Luka', jersey_number=29, role_name='Hyökkääjä'),
        '40266040': Player(person_id='40266040', birth_year=0, last_name='LAIPIO', first_name='Otto', jersey_number=45, role_name='Hyökkääjä'),
        '40036871': Player(person_id='40036871', birth_year=0, last_name='CHRONS', first_name='Aaro', jersey_number=57, role_name='Hyökkääjä'),
        '40278965': Player(person_id='40278965', birth_year=0, last_name='MEISERI', first_name='Niklas', jersey_number=72, role_name='Hyökkääjä'),
        '40054832': Player(person_id='40054832', birth_year=0, last_name='TEUTARI', first_name='Eelis', jersey_number=74, role_name='Hyökkääjä'),
        '40048873': Player(person_id='40048873', birth_year=0, last_name='KOSKINEN', first_name='Lauri', jersey_number=75, role_name='Hyökkääjä'),
        '40053029': Player(person_id='40053029', birth_year=0, last_name='KOLEHMAINEN', first_name='Eerik', jersey_number=89, role_name='Hyökkääjä'),
        '40080302': Player(person_id='40080302', birth_year=0, last_name='POHJALAINEN', first_name='Aatu', jersey_number=91, role_name='Hyökkääjä'),
        '40048869': Player(person_id='40048869', birth_year=0, last_name='SAHARINEN', first_name='Santeri', jersey_number=96, role_name='Hyökkääjä')
    }
    fill_missing_latest_clubs(players_without_club)
    for player in players_without_club.values():
        print(f"Player {player.first_name} {player.last_name} latest club: {player.current_club_name}")

if __name__ == "__main__":
    debug_main()
