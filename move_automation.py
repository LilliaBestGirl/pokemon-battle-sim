import requests, json, os

BASE_URL = "https://pokeapi.co/api/v2/move/"
base_dir = os.path.dirname(__file__)
path = os.path.join(base_dir, "json_config/moves/")

def get_move_results(offset):
    move_response = requests.get(f"{BASE_URL}/?offset={offset}&limit=100")
    move_data = move_response.json()
    return move_data["results"]

move_results = get_move_results(900)

def get_move_data(url):
    move_response = requests.get(url)
    move_data = move_response.json()
    return move_data

def get_move_archetype(info):
    from utils.rules import MOVE_ARCHETYPES

    for archetype in MOVE_ARCHETYPES:
        if MOVE_ARCHETYPES[archetype](info):
            return archetype

def construct_json():
    from utils.rules import EFFECT_OVERRIDES
    from utils.decorators import MOVE_REGISTRY

    moves_list = []
    move_archetype = None

    for move in move_results:
        specific_move_data = get_move_data(move["url"])
        print(specific_move_data["name"])

        if len(specific_move_data["effect_entries"]) > 0 and specific_move_data["meta"]:
            archetype_info = {
                "power": specific_move_data["power"],
                "short_effect": specific_move_data["effect_entries"][0]["short_effect"],
                "meta": specific_move_data["meta"]
            }

            move_archetype = get_move_archetype(archetype_info)

        if specific_move_data["name"] in MOVE_REGISTRY:
            move_archetype = specific_move_data["name"]
            print(f"Move archetype: {move_archetype}")

        move_info = {
            "name": specific_move_data["name"].replace("-", " ").title(),
            "type": specific_move_data["type"]["name"].capitalize(),
            "category": specific_move_data["damage_class"]["name"].capitalize(),
            "meta_category": specific_move_data["meta"]["category"]["name"] if specific_move_data["meta"] else None,
            "target": specific_move_data["target"]["name"],
            "power": specific_move_data["power"],
            "accuracy": specific_move_data["accuracy"],
            "priority": specific_move_data["priority"],
            "pp": specific_move_data["pp"],
            "crit_rate": specific_move_data["meta"]["crit_rate"] if specific_move_data["meta"] else 0,
            "makes_contact": False,

            "drain_fraction": specific_move_data["meta"]["drain"] / 100 if specific_move_data["meta"] else 0,
            "recoil_fraction": specific_move_data["meta"]["drain"] / 100 if specific_move_data["meta"] else 0,
            "min_hits": specific_move_data["meta"]["min_hits"] if specific_move_data["meta"] else None,
            "max_hits": specific_move_data["meta"]["max_hits"] if specific_move_data["meta"] else None,
            "min_turns": specific_move_data["meta"]["min_turns"] if specific_move_data["meta"] else None,
            "max_turns": specific_move_data["meta"]["max_turns"] if specific_move_data["meta"] else None,

            "bases": [],
            "secondary_effects": {
                "chance": specific_move_data["effect_chance"],
                "status": specific_move_data["meta"]["ailment"]["name"] if specific_move_data["meta"] else None,
                "stat_changes": [{
                    "stat": stat_change["stat"]["name"],
                    "change": stat_change["change"]
                } for stat_change in specific_move_data["stat_changes"]],
            },
            "effect_overrides": [override for override, moves in EFFECT_OVERRIDES.items() if specific_move_data["name"] in moves],
            "archetype": move_archetype if move_archetype else specific_move_data["name"],
        }

        moves_list.append(move_info)

    with open(f"{path}moves-10.json", "w") as f:
        print("Writing moves-10.json...")
        json.dump(moves_list, f, indent=2)

construct_json()