from __future__ import annotations
from typing import TYPE_CHECKING
from moves.base import NonDamagingMove
from utils.decorators import register_move

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from battle import Battle

@register_move("baton-pass")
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

@register_move("healing-wish")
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

@register_move("lunar-dance")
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

@register_move("wish")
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

@register_move("revival-blessing")
class RevivalBlessing(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        trainer = battle.get_trainer_of(attacker)
        
        attacker.stats.max_hp = 0

        incoming_pokemon = trainer.choose_fainted_pokemon(attacker)

        incoming_pokemon.stats.current_hp += incoming_pokemon.stats.max_hp // 4

        trainer.switch_pokemon(incoming_pokemon)
        print(f"{incoming_pokemon.name} was revived!")