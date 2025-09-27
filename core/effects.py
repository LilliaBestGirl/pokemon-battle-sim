from __future__ import annotations
from typing import TYPE_CHECKING, Dict, List

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from core.status import StatusCondition

def apply_status(user, target: Pokemon, status: StatusCondition):
    if target.status is not None:
        if target.status.is_immune(status, target):
            return False
        
        target.status.status = status()
        print(f"{target.name} is now {status.name}!")
        return True

def boost_or_drop_stat(target: Pokemon, stats: List[Dict[str, int]]):
    for stat in stats:
        target.stats.modify_stat(stat["stat"], stat["change"])

        if stat["change"]:
            target.battle_flags.stats_dropped = True

def plant_seed(user, target: Pokemon, **kwargs):
    if target.battle_flags.has_effect("leech_seed"):
        target.battle_flags.add_effect("leech_seed")
        print(f"{target.name} was seeded!")
        return True
    
    return False

def confuse_target(user, target: Pokemon, **kwargs):
    if not target.battle_flags.confused:
        target.status.apply_confusion()
        return True
    
    return False

def cause_flinch(user, target: Pokemon, **kwargs):
    if not target.battle_flags.substitute:
        target.battle_flags.flinched = True
        return True
    
    return False

def apply_drowsy(user, target: Pokemon, **kwargs):
    if not target.battle_flags.drowsy:
        target.battle_flags.drowsy = True
        target.battle_flags.drowsy_counter = 2
        print(f"{target.name} became drowsy!")

        return True
    
    return False

def infatuate_target(user, target: Pokemon, **kwargs):
    if not target.battle_flags.has_effect("infatuated"):    
        target.battle_flags.add_effect("infatuated")
        print(f"{target.name} became infatuated with {user.name}!")

def set_entry_hazard(target: Pokemon, hazard, **kwargs):
    battle = kwargs.get("battle", None)

    if not battle:
        return

    battle.hazard_manager.set_hazard(hazard, target)