import json, os, inspect, pathlib, moves
from utils.rules import ARCHETYPES_CLASS_MAP
from utils.decorators import MOVE_REGISTRY
from factories.secondary_effects_factory import create_secondary_effect

base_dir = os.path.dirname(__file__)
json_dir = os.path.join(base_dir, "..", "json_config", "moves")

class MoveFactory:
    _moves_cache = None

    @classmethod
    def create(cls, name: str):
        if not cls._moves_cache:
            cls._moves_cache = cls._load_all_moves()
        
        moves = cls._moves_cache

        move_data = moves.get(name.lower(), None)

        if not move_data:
            raise ValueError("Move does not exist.")

        payload = cls._build_payload(move_data)

        move_cls = MOVE_REGISTRY.get(payload["archetype"], None)

        if not move_cls:
            move_cls = ARCHETYPES_CLASS_MAP[payload["archetype"]]

        if not move_cls:
            raise ValueError("Move or archetype does not exist.")

        move = cls._instantiate_filter(move_cls, payload)

        secondary_effects_data = {
            **payload["secondary_effects"],
            "name": payload["name"],
            "meta_category": payload["meta_category"],
            "status": payload["status"],
            "stat_changes": payload["stats"],
            "hazard": payload["hazard"],
        }

        move = cls._attach_secondary_effects(move, secondary_effects_data)

        return move

    @staticmethod
    def _build_payload(move_data):
        from utils.registries import (STATUS_EFFECTS, HAZARDS, WEATHER,
                                      TERRAIN, SCREENS, MOVE_BASES,
                                      STATUS_APPLYING_FUNCTIONS)
        from core.effects import apply_status

        return {
            "name": move_data["name"],
            "move_type": move_data["type"],
            "category": move_data["category"],
            "meta_category": move_data["meta_category"],
            "base_power": move_data["power"],
            "accuracy": move_data["accuracy"],
            "target": move_data["target"],
            "priority": move_data["priority"],
            "pp": move_data["pp"],
            "crit_rate": move_data["crit_rate"],
            "makes_contact": move_data["makes_contact"],
            "drain_fraction": move_data["drain_fraction"],
            "recoil_fraction": move_data["recoil_fraction"],
            "min_hits": move_data["min_hits"],
            "max_hits": move_data["max_hits"],
            "min_turns": move_data["min_turns"],
            "max_turns": move_data["max_turns"],
            "bases": [MOVE_BASES.get(base, None) for base in move_data["bases"]],
            "effect_overrides": move_data["effect_overrides"],
            "secondary_effects": move_data["secondary_effects"],
            "stats": move_data["secondary_effects"]["stat_changes"],
            "status": STATUS_EFFECTS.get(move_data["secondary_effects"]["status"], None),
            "status_condition": {
                "status": STATUS_EFFECTS.get(move_data["secondary_effects"]["status"], None),
                "function": STATUS_APPLYING_FUNCTIONS.get(move_data["secondary_effects"]["status"], apply_status)
            },
            "fixed_damage": move_data.get("damage", 0),
            "hazard": HAZARDS.get(move_data.get("hazard", "none"), None),
            "weather": WEATHER.get(move_data.get("weather", "none"), None),
            "terrain": TERRAIN.get(move_data.get("terrain", "none"), None),
            "screen": SCREENS.get(move_data.get("screen", "none"), None),
            "room": move_data.get("room", None),
            "archetype": move_data["archetype"]
        }

    @staticmethod
    def _attach_secondary_effects(move, effects_data):
        if not effects_data["chance"] and effects_data["status"] == "none" and not effects_data["stat_changes"]:
            return []

        secondary_effects = create_secondary_effect(effects_data)

        move.secondary_effects = secondary_effects

        return move

    @staticmethod
    def _load_all_moves():
        moves = {}

        path = pathlib.Path(json_dir)

        for file in path.glob("*.json"):
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)
                for move in data:
                    name = move["name"].lower()
                    moves[name.lower()] = move

        return moves

    @staticmethod
    def _instantiate_filter(move_cls, payload: dict):
        sig = inspect.signature(move_cls.__init__)
        valid = set(sig.parameters.keys()) - {'self', "args", "kwargs"}
        filtered = {k: v for k, v in payload.items() if k in valid}
        return move_cls(**filtered)