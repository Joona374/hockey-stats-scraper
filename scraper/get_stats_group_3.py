# get_stats_group.py

import requests
from dataclasses import dataclass

BASE_URL = "https://tulospalvelu.leijonat.fi"

@dataclass
class StatGroup:
    id: int
    name: str
    season: int
    level_id: int


def get_stat_groups(
    season: int, level_id: int, district_id: int = 0
) -> list[StatGroup]:
    url = f"{BASE_URL}/serie/helpers/getStatGroups.php"
    data = {
        "season": season,
        "levelid": level_id,
        "districtid": district_id,  # 0 = whole country in your example
    }
    r = requests.post(url, data=data, timeout=10)
    r.raise_for_status()
    arr = r.json()
    return [
        StatGroup(int(sg["StatGroupID"]), sg["StatGroupName"], season, level_id)
        for sg in arr
    ]

def debug_main():
    stat_groups = get_stat_groups(2026, 81)
    for sg in stat_groups:
        print(sg)

if __name__ == "__main__":
    debug_main()