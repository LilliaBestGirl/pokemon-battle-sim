from __future__ import annotations
from typing import TYPE_CHECKING
from math import floor
from moves.base import NonDamagingMove
from moves.utility import StatChangingMove
from core.effects import boost_or_drop_stat
from core.status import Sleep

if TYPE_CHECKING:
    from core.pokemon import Pokemon

class Geomancy(StatChangingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, 
            effect_overrides, stats)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        # TODO: add item check for Power Herb
        if not attacker.is_charging:
            attacker.battle_flags.is_charging = True
            attacker.battle_flags.locked_move = self
            attacker.battle_flags.cannot_switch = True
            print(f"{attacker.name} is charging up!")
        else:
            for stat, amount in self.stats.items():
                attacker.stats.modify_stats(stat, amount)
                attacker.battle_flags.is_charging = False
                attacker.battle_flags.locked_move = None

class Yawn(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if defender.status is None:
            defender.battle_flags["drowsy"]["active"] = True
            defender.battle_flags["drowsy"]["counter"] = 2
            print(f"{defender.name} became drowsy!")
        else:
            print("But it failed!")

class TopsyTurvy(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        # * Reverses all current stat stages (-1 -> +1, +2 -> -2, etc.)
        for stat in defender.stats.stat_changes.keys():
            defender.stats.stat_changes[stat] *= -1
            print(f"{defender.name}'s stat changes have been reversed!")

class Curse(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        # TODO: Add a check for when there is no target/defender
        super().execute(attacker, defender, battle, **kwargs)

        if ["Ghost"] in attacker.types:
            if defender.battle_flags.cursed or defender.battle_flags.semi_invulnerable:
                print("But it failed!")
                return
            attacker.stats.current_hp = attacker.stats.max_hp // 2
            defender.battle_flags.cursed = True
        else:
            stat_changes = {
                "spd": -1,
                "atk": 1,
                "def": 1,
            }

            for stat, amount in stat_changes.items():
                boost_or_drop_stat(attacker, stat, amount)

class Stockpile(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        stockpile_count = attacker.battle_flags.stockpile

        boost_or_drop_stat(attacker, "def", stockpile_count)
        boost_or_drop_stat(attacker, "spdef", stockpile_count)
        attacker.battle_flags.stockpile = 0

class Swallow(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        stockpile_count = attacker.battle_flags.stockpile
        heal_percentage = 0.0

        if attacker.battle_flags.stockpile == 0:
            print(f"But {attacker.name} couldn't swallow a thing!")
            return
        
        if attacker.battle_flags.stockpile == 1:
            heal_percentage = 0.25
        elif attacker.battle_flags.stockpile == 2:
            heal_percentage = 0.50
        elif attacker.battle_flags.stockpile == 3:
            heal_percentage = 1.0

        attacker.stats.current_hp = min(attacker.stats.max_hp, attacker.stats.current_hp + floor(attacker.stats.max_hp * heal_percentage))

        boost_or_drop_stat(attacker, "def", stockpile_count * -1)
        boost_or_drop_stat(attacker, "spdef", stockpile_count * -1)
        attacker.battle_flags.stockpile = 0

class DestinyBond(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if not attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = True
        else:
            print("But it failed!")
            attacker.battle_flags.destiny_bond = False

class Substitute(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if not attacker.battle_flags.substitute:
            substitute_hp = floor(attacker.stats.max_hp // 4)
            if attacker.stats.max_hp <= substitute_hp:
                print(f"{attacker.name} is too weak to make a substitute!")
                return
            
            attacker.stats.current_hp -= substitute_hp
            print(f"{attacker.name} made a substitute!")
            attacker.battle_flags.substitute = (substitute_hp, substitute_hp)

class PerishSong(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if not defender.battle_flags["perish_song"]["active"] or attacker.battle_flags["perish_song"]["active"]:
            # TODO: Add a check for Soundproof
            for pokemon in [attacker, defender]:
                if "Ghost" not in pokemon.types:
                    pokemon.battle_flags["perish_song"]["active"] = True
                    pokemon.battle_flags["perish_song"]["counter"] = 3

            print("All pokemon who heard the song will perish in 3 turns!")
        else:
            print("But it failed!")

class Rest(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if attacker.stats.current_hp == attacker.stats.max_hp:
            print(f"{attacker.name}'s HP is full!")
            return
        attacker.stats.current_hp = attacker.stats.max_hp
        attacker.status.status = Sleep()
        print(f"{attacker.name} rested and restored its HP!")

class MatBlock(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=5, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.just_switched_in:
            attacker.battle_flags.protected = True
            attacker.battle_flags.active_protect_move = self
        else:
            print("But it failed!")

class Metronome(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        # TODO: The last move to implement, since this requires every move to be implemented
        pass