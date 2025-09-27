from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move
    from battle import Battle

def freeze_dry_check(attacker: Pokemon, defender: Pokemon, move: Move, battle: Battle):
    from utils.data import TYPE_EFFECTIVENESS

    defender_types = defender.types
    move_type = move.get_type(attacker, defender, battle)

    if "freeze_dry_override" in getattr(move, "effect_overrides", []):
        multiplier = 1.0
        for dtype in defender_types:
            if dtype == "Water":
                multiplier *= 2.0
            else:
                multiplier *= TYPE_EFFECTIVENESS.get(move_type, {}).get(dtype, 1.0)
        return multiplier
    return None
    
def grounded_check(attacker: Pokemon, defender: Pokemon, move: Move, battle: Battle):
    from utils.data import TYPE_EFFECTIVENESS

    defender_types = defender.types
    move_type = move.get_type(attacker, defender, battle)
    overrides = getattr(move, "effect_overrides", [])

    if move_type != "Ground":
        return None

    has_flying = "Flying" in defender_types
    is_grounded = defender.is_grounded()
    ignore_flying = "hits_through_flying" in overrides

    if has_flying and not is_grounded and not ignore_flying:
        return 0.0

    if ignore_flying or (has_flying and is_grounded) or is_grounded:
        multiplier = 1.0
        for dtype in defender_types:
            if dtype == "Flying":
                continue
            multiplier *= TYPE_EFFECTIVENESS.get("Ground", {}).get(dtype, 1.0)
        return multiplier
    
    return None
        
def flying_press_check(attacker: Pokemon, defender: Pokemon, move: Move, battle: Battle):
    from utils.data import TYPE_EFFECTIVENESS

    defender_types = defender.types
    move_type = move.get_type(attacker, defender, battle)

    if "flying_type_secondary" in getattr(move, "effect_overrides", []):
        combined_multiplier = 1.0
        secondary_type = "Flying"

        if not secondary_type:
            return 1.0

        for dtype in defender_types:
            m1 = TYPE_EFFECTIVENESS.get(move_type, {}).get(dtype, 1.0)
            m2 = TYPE_EFFECTIVENESS.get(secondary_type, {}).get(dtype, 1.0)
            
            combined_multiplier *= m1 * m2

        return combined_multiplier
    return None
    
def foresight_check(attacker: Pokemon, defender: Pokemon, move: Move, battle: Battle):
    from utils.data import TYPE_EFFECTIVENESS

    defender_types = defender.types
    move_type = move.get_type(attacker, defender, battle)

    if move_type not in ["Normal", "Fighting"]:
        return None

    if defender.battle_flags.has_effect("identified"):
        multiplier = 1.0
        for dtype in defender_types:
            if dtype == "Ghost" and (move_type == "Normal" or move_type == "Fighting"):
                multiplier *= 1.0
            else:
                multiplier *= TYPE_EFFECTIVENESS.get(dtype, {}).get(dtype, 1.0)
        return multiplier
    return None

TYPE_CHART_HELPERS = [
    freeze_dry_check,
    grounded_check,
    flying_press_check,
    foresight_check
]