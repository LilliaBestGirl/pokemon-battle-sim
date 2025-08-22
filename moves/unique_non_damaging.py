from __future__ import annotations
from typing import TYPE_CHECKING
from math import floor
from random import choice
from moves.base import NonDamagingMove
from moves.utility import StatChangingMove, HealingMove
from core.status import Sleep
from core.effects import boost_or_drop_stat
from core.damage import does_move_hit
from utils.data import TYPE_EFFECTIVENESS

if TYPE_CHECKING:
    from core.pokemon import Pokemon

class Geomancy(StatChangingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, 
            effect_overrides, bases, stats)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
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
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if defender.status is None:
            defender.battle_flags.drowsy = True
            defender.battle_flags.drowsy_counter = 2
            print(f"{defender.name} became drowsy!")
        else:
            print("But it failed!")

class Encore(NonDamagingMove):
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
        move = defender.battle_flags.last_used_move

        if not move.can_be_encored:
            print("But it failed!")
            return
        
        if defender.battle_flags.timed_flags["encored"]["active"]:
            print("But it failed!")
            return
        
        defender.battle_flags.timed_flags["encored"]["active"] = True
        defender.battle_flags.timed_flags["encored"]["counter"] = 4
        defender.battle_flags.locked_move = move
        print(f"{defender.name} received an encore!")

class TopsyTurvy(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        # * Reverses all current stat stages (-1 -> +1, +2 -> -2, etc.)
        for stat in defender.stats.stat_changes.keys():
            defender.stats.stat_changes[stat] *= -1
            print(f"{defender.name}'s stat changes have been reversed!")

class Curse(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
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
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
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
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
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
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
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
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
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
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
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
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        if attacker.stats.current_hp == attacker.stats.max_hp:
            print(f"{attacker.name}'s HP is full!")
            return
        attacker.stats.current_hp = attacker.stats.max_hp
        attacker.status.status = Sleep()
        print(f"{attacker.name} rested and restored its HP!")

class Disable(NonDamagingMove):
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

        defender_last_used_move = defender.battle_flags.last_used_move
        defender_disabled_moves = [move["move"] for move in defender.battle_flags.disabled_moves]

        if not defender_last_used_move:
            print("But it failed!")
            return
        
        if defender_last_used_move in defender_disabled_moves:
            print(f"{defender.name}'s {defender_last_used_move} is already disabled!")
            return

        if does_move_hit(attacker, defender, self, battle):
            defender.battle_flags.disable_move(defender_last_used_move)

            print(f"{defender.name}'s {defender_last_used_move.name} was disabled!")
        else:
            print("But it missed!")
            return

class MatBlock(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=5, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.just_switched_in:
            attacker.battle_flags.protected = True
            attacker.battle_flags.active_protect_move = self
        else:
            print("But it failed!")

class Gravity(NonDamagingMove):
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
        battle.field_flags.gravity = True
        battle.field_flags.gravity_counter = 5

        print("Intense gravity has been activated!")

class MagnetRise(NonDamagingMove):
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
        if not attacker.battle_flags.ingrained or not battle.field_flags.gravity:
            attacker.battle_flags.timed_flags["Magnet Rise"]["active"] = True
            attacker.battle_flags.timed_flags["Magnet Rise"]["counter"] = 5
            attacker.battle_flags.grounded = False
            print(f"{attacker.name} rose into the air!")
        else:
            print("But it failed!")


class Telekinesis(NonDamagingMove):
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
        if not defender.battle_flags.ingrained or defender.held_item == "Iron Ball":
            defender.battle_flags.timed_flags["Telekinesis"]["active"] = True
            defender.battle_flags.timed_flags["Telekinesis"]["counter"] = 3
            print(f"{defender.name} was lifted into the air!")
        else:
            print("But it failed!")

class Roost(HealingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="self", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if "Flying" in attacker.types:
            attacker.types.remove("Flying")
            attacker.battle_flags.roosting = True
            attacker.battle_flags.grounded = True

            if not attacker.types:
                attacker.types.append("Normal")

            if not attacker.is_grounded():
                attacker.battle_flags.grounded = True

class Conversion(NonDamagingMove):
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
        attacker.types = [attacker.moves[0].move_type]
        print(f"{attacker.name} converted to a {attacker.types[0]} type!")

class Conversion2(NonDamagingMove):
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
        
        defender_last_move = defender.battle_flags.last_used_move
        move_type_resists = TYPE_EFFECTIVENESS[defender_last_move.move_type]

        type_resists = [mtype for mtype in move_type_resists.keys() if move_type_resists[mtype] < 1.0]

        attacker.types = [choice(type_resists)]
        print(f"{attacker.name} converted to a {attacker.types[0]} type!")

class Transform(NonDamagingMove):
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
        
        if does_move_hit(attacker, defender, self, battle):
            if not attacker.original_state:
                original_state = {
                    "types": attacker.types.copy(),
                    "ability": attacker.ability,
                    "gender": attacker.gender,
                    "base_stats": {k: v for k, v in attacker.stats.base_stats.copy().items() if k != "hp"},
                    "stat_changes": attacker.stats.stat_changes.copy(),
                    "weight": attacker.stats.weight,
                    "moves": attacker.moves.copy(),
                }
                attacker.original_state = original_state

            attacker.types = defender.types.copy()
            attacker.ability = defender.ability
            attacker.gender = defender.gender
            attacker.stats.base_stats = {
                "hp": attacker.stats.base_stats["hp"],
                **{k: v for k, v in defender.stats.base_stats.copy().items() if k != "hp"}
                }
            attacker.stats.stat_changes = defender.stats.stat_changes.copy()
            attacker.stats.weight = defender.stats.weight
            attacker.moves = [move.copy_move() for move in defender.moves]

            print(f"{attacker.name} transformed into {defender.name}!")
        else:
            print("But it failed!")

class Imprison(NonDamagingMove):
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

        if attacker.battle_flags.imprison:
            print("But it failed!")
            return
        
        attacker.battle_flags.imprison = True
        
        opposing_trainer = battle.get_opposing_trainer(attacker)
        opposing_active_pokemon = opposing_trainer.active_pokemon
        
        for move in attacker.moves:
            for opponent_move in opposing_active_pokemon.moves:
                if move.name == opponent_move.name:
                    opponent_move.sealed = True
        
        print(f"{attacker.name} sealed its moves!")

class Torment(NonDamagingMove):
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

        defender.battle_flags.tormented = True
        print(f"{defender.name} was subjected to torment!")

class Aromatherapy(NonDamagingMove):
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

        for pokemon in trainer.team:
            if pokemon.status.status:
                pokemon.status.status = None
        
        print(f"{trainer.name}'s team was cured of all status effects!")

class Metronome(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        # TODO: The last move to implement, since this requires every move to be implemented
        pass