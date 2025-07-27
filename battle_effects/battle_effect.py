from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move

class BattleEffect:
    def modify_accuracy(self, attacker: Pokemon, defender: Pokemon, move: Move, base_accuracy):
        return base_accuracy

    def semi_invulnerable_hit_check(self, attacker: Pokemon, defender: Pokemon, move: Move):
        return False

    def modify_attack_stat(self, user: Pokemon, move: Move, base_stat):
        return base_stat

    def modify_defense_stat(self, target: Pokemon, move: Move, base_stat):
        return base_stat

    def modify_damage(self, attacker: Pokemon, defender: Pokemon, move: Move, damage):
        return damage
