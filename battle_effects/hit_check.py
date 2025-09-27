from __future__ import annotations
from typing import TYPE_CHECKING
from battle_effects.battle_effect import BattleEffect

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move

class HitCheck(BattleEffect):
    def semi_invulnerable_hit_check(self, attacker: Pokemon, defender: Pokemon, move: Move):
        from utils.rules import SEMI_INVULNERABLE_STATES
        
        state = defender.battle_flags.semi_invulnerable
        overrides = getattr(move, "effect_overrides", [])

        if not state or state not in SEMI_INVULNERABLE_STATES:
            return True

        required_effect = SEMI_INVULNERABLE_STATES[state]["required_effect"]

        if state == "Phantom Force":
            if attacker.ability == "No Guard" or defender.ability == "No Guard":
                return True
            if getattr(defender, "locked_on", False):
                return True
            return False 

        if required_effect and required_effect in overrides:
            return True

        return False
    
    def check_always_hits(self, attacker: Pokemon, defender: Pokemon, move: Move):
        if attacker.ability == "No Guard" or defender.ability == "No Guard":
            return True

        return not move.accuracy or move.target == "self" or defender.battle_flags.has_effect("glaive-rush")