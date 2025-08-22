from __future__ import annotations
from typing import TYPE_CHECKING
from moves.base import NonDamagingMove

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from battle import Battle

class BatonPass(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)

    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        
        trainer = battle.get_trainer_of(attacker)

        if not trainer._get_available_indices():
            print("But it failed!")
            return
        
        payload = attacker.battle_flags.build_baton_pass_payload()
        
        attacker.battle_flags.on_switch_out()
        attacker.status.on_switch_out()
        incoming_pokemon = trainer.send_out_pokemon()

        battle.hazard_manager.on_switch_in(incoming_pokemon, trainer)

        incoming_pokemon.battle_flags.receive_baton_pass_payload(incoming_pokemon, payload, battle)

        print(f"{attacker.name} passed its stats to {incoming_pokemon.name}!")

class HealingWish(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        attacker.stats.current_hp = 0

        trainer = battle.get_trainer_of(attacker)
        battle.turn_manager.heals[trainer].append({
            "heal_type": "healing_wish",
            "counter": 0,
        })

class LunarDance(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        attacker.stats.current_hp = 0

        trainer = battle.get_trainer_of(attacker)
        battle.turn_manager.heals[trainer].append({
            "heal_type": "lunar_dance",
            "counter": 0,
        })

class Wish(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        trainer = battle.get_trainer_of(attacker)

        battle.turn_manager.heals[trainer].append({
            "heal_type": "wish",
            "counter": 2
        })
        print(f"{attacker.name} made a wish!")