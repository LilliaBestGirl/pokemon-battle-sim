from __future__ import annotations
from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from core.status import StatusCondition

def apply_status(user, target: Pokemon, status: StatusCondition):
    if target.status is not None:
        if target.status.is_immune(status, target):
            print(f"{target.name} is immune to {status.name}!")
            return
        
        target.status.status = status
        print(target.status.status.name)
        print(f"{target.name} is now {status}!")

def confuse_target(user, target: Pokemon, **kwargs):
    if not target.battle_flags.confused:
        target.status.apply_confusion()

def plant_seed(user, target: Pokemon, **kwargs):
    if not target.battle_flags.seeded:
        target.battle_flags.seeded = True

def boost_or_drop_stat(target: Pokemon, stats: List[str], amount: int):
    for stat in stats:
        target.stats.modify_stat(stat, amount)

def cause_flinch(user, target: Pokemon, **kwargs):
    if not target.battle_flags.substitute:
        target.battle_flags.flinched = True