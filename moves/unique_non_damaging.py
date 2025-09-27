from __future__ import annotations
from typing import TYPE_CHECKING
from math import floor
from random import choice, randint
from moves.base import NonDamagingMove
from moves.utility import StatChangingMove
from moves.healing import HealingMove
from core.status import Sleep
from core.effects import boost_or_drop_stat, apply_drowsy
from core.status import Paralysis, Burn, Poison, BadlyPoisoned
from utils.data import TYPE_EFFECTIVENESS
from utils.decorators import register_move

if TYPE_CHECKING:
    from core.pokemon import Pokemon

@register_move("defense-curl")
class DefenseCurl(StatChangingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="self", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, 
            effect_overrides, bases, stats)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        attacker.battle_flags.rollout_state["defense_curl"] = True

@register_move("haze")
class Haze(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="all", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, 
            effect_overrides, bases, stats)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        for stat in attacker.stats.stat_changes.keys():
            attacker.stats.stat_changes[stat] = 0

        for stat in defender.stats.stat_changes.keys():
            defender.stats.stat_changes[stat] = 0

        attacker.stats.crit_stage = 0
        defender.stats.crit_stage = 0

        print("Both active pokemon's stat changes have been reset!")

@register_move("minimize")
class Minimize(StatChangingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="self", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, 
            effect_overrides, bases, stats)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        attacker.battle_flags.add_effect("minimize")

@register_move("focus-energy")
class FocusEnergy(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="self", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, 
            effect_overrides, bases, stats)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if attacker.stats.crit_stage == 2:
            attacker.stats.crit_stage += 2
        else:
            print("But it failed!")

@register_move("geomancy")
class Geomancy(StatChangingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="self", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, 
            effect_overrides, bases, stats)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if attacker.battle_flags.timed_flags["taunted"]["active"]:
            print(f"{attacker.name} couldn't use {self.name} after the taunt!")
            return False
        
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())
        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        
        if defender.battle_flags.substitute and attacker.ability != "Infiltrator":
            print(f"{defender.name}'s substitute blocked {self.name}!")
            return False
        
        # TODO: add item check for Power Herb
        if not attacker.is_charging:
            self.current_pp -= 1
            attacker.battle_flags.is_charging = True
            attacker.battle_flags.locked_move = self
            attacker.battle_flags.cannot_switch = True
            print(f"{attacker.name} is charging up!")
        else:
            for stat in self.stats:
                attacker.stats.modify_stats(stat["stat"], stat["change"])
                attacker.battle_flags.is_charging = False
                attacker.battle_flags.locked_move = None

@register_move("belly-drum")
class BellyDrum(NonDamagingMove):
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

        if attacker.stats.current_hp <= attacker.stats.current_hp // 2:
            print("But it failed!")
            return
        
        attacker_stat_changes = {**attacker.stats.stat_changes}

        if attacker_stat_changes["attack"] == 6:
            print("But it failed!")
            return

        attacker.stats.current_hp //= 2
        print(f"{attacker.name}'s current HP: {attacker.stats.current_hp}/{attacker.stats.max_hp}")
        attacker.stats.modify_stat("attack", 6)
        print(f"{attacker.name} maximized its attack!")

@register_move("fillet-away")
class FilletAway(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="self", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if attacker.stats.current_hp <= attacker.stats.current_hp // 2:
            print("But it failed!")
            return
        
        attacker_stat_changes = {**attacker.stats.stat_changes}

        if attacker_stat_changes["attack"] == 6 and attacker_stat_changes["speed"] == 6:
            print("But it failed!")
            return

        attacker.stats.current_hp //= 2
        print(f"{attacker.name}'s current HP: {attacker.stats.current_hp}/{attacker.stats.max_hp}")
        attacker.stats.modify_stat("attack", 2)
        attacker.stats.modify_stat("speed", 2)
        print(f"{attacker.name} maximized its attack!")

@register_move("encore")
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
        success = super().execute(attacker, defender, battle, **kwargs)
        
        if not success:
            return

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

@register_move("topsy-turvy")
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
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        for stat in defender.stats.stat_changes.keys():
            defender.stats.stat_changes[stat] *= -1
            print(f"{defender.name}'s stat changes have been reversed!")

@register_move("attract")
class Attract(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        if attacker.gender == defender.gender or defender.gender == "Genderless" or attacker.gender == "Genderless":
            print("But it failed!")
            return
        
        # ! Placeholder, change during implementing abilities
        if defender.ability == "Oblivious":
            print("But it failed!")
            return
        
        defender.battle_flags.add_effect("infatuated", data={"source": attacker})
        print(f"{defender.name} became infatuated with {attacker.name}!")

@register_move("curse")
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
            attacker.stats.current_hp = max(0, attacker.stats.current_hp - (attacker.stats.max_hp // 2))
            defender.battle_flags.add_effect("curse")
            print(f"{attacker.name} put a curse on {defender.name}!")
        else:
            stat_changes = {
                "speed": -1,
                "attack": 1,
                "defense": 1,
            }

            boost_or_drop_stat(attacker, stat_changes)

@register_move("stockpile")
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

        if attacker.battle_flags.stockpile >= 3:
            print("But it failed!")
            return

        attacker.battle_flags.stockpile += 1
        stockpile_count = attacker.battle_flags.stockpile

        boost_or_drop_stat(attacker, {"defense": stockpile_count})
        boost_or_drop_stat(attacker, {"special-defense": stockpile_count})

@register_move("swallow")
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

        boost_or_drop_stat(attacker, {"defense": stockpile_count * -1})
        boost_or_drop_stat(attacker, {"special-defense": stockpile_count * -1})
        attacker.battle_flags.stockpile = 0

@register_move("destiny-bond")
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
        if attacker.battle_flags.timed_flags["taunted"]["active"]:
            print(f"{attacker.name} couldn't use {self.name} after the taunt!")
            return False
        
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())
        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        
        if defender.battle_flags.substitute and attacker.ability != "Infiltrator":
            print(f"{defender.name}'s substitute blocked {self.name}!")
            return False
        
        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return False

        self.current_pp -= 1

        if not attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = True
        else:
            print("But it failed!")
            attacker.battle_flags.destiny_bond = False

@register_move("substitute")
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

@register_move("shed-tail")
class ShedTail(NonDamagingMove):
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
        available_pokemon = [pokemon for pokemon in trainer.team if not pokemon.is_fainted() and pokemon != attacker]

        if attacker.battle_flags.substitute:
            print("But it failed!")
            return
        
        if attacker.stats.current_hp <= attacker.stats.max_hp // 2:
            print("But it failed!")
            return
        
        if not available_pokemon:
            print("There are no available Pokemon to switch into!")
            return

        sacrificed_hp = attacker.stats.max_hp // 2

        substitute_hp = attacker.stats.max_hp // 4
        substitute = (substitute_hp, substitute_hp)
        attacker.stats.current_hp -= sacrificed_hp

        
        incoming_pokemon = trainer.choose_switch()
        trainer.switch_pokemon(incoming_pokemon)
        incoming_pokemon.battle_flags.substitute = substitute
        print(f"{incoming_pokemon.name} was given a substitute!")

@register_move("perish-song")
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
                else:
                    print(f"{pokemon.name} is immune to Perish Song!")

            print("All pokemon who heard the song will perish in 3 turns!")
        else:
            print("But it failed!")

@register_move("rest")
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

        if battle.terrain_manager.terrain and battle.terrain_manager.terrain.name == "Electric Terrain":
            print("But it failed!")
            return

        if attacker.stats.current_hp == attacker.stats.max_hp:
            print(f"{attacker.name}'s HP is full!")
            return
        attacker.stats.current_hp = attacker.stats.max_hp
        attacker.status.status = Sleep()
        print(f"{attacker.name} rested and restored its HP!")

@register_move("disable")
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
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        defender_last_used_move = defender.battle_flags.last_used_move
        defender_disabled_moves = [move["move"] for move in defender.battle_flags.disabled_moves]

        if not defender_last_used_move:
            print("But it failed!")
            return
        
        if defender_last_used_move in defender_disabled_moves:
            print(f"{defender.name}'s {defender_last_used_move} is already disabled!")
            return

        defender.battle_flags.disable_move(defender_last_used_move)

        print(f"{defender.name}'s {defender_last_used_move.name} was disabled!")

@register_move("mat-block")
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

@register_move("gravity")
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

@register_move("magnet-rise")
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
            if attacker.battle_flags.has_effect("grounded"):
                attacker.battle_flags.remove_effect("grounded")
            print(f"{attacker.name} rose into the air!")
        else:
            print("But it failed!")


@register_move("telekinesis")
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
            if attacker.battle_flags.has_effect("grounded"):
                attacker.battle_flags.remove_effect("grounded")
            print(f"{defender.name} was lifted into the air!")
        else:
            print("But it failed!")

@register_move("roost")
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

@register_move("conversion")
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

@register_move("conversion-2")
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

@register_move("transform")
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
        
        if not attacker.original_state:
            attacker.battle_flags.add_effect("transformed")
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

@register_move("imprison")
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

@register_move("torment")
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
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        defender.battle_flags.tormented = True
        print(f"{defender.name} was subjected to torment!")

@register_move("heal-bell")
@register_move("aromatherapy")
class TeamStatusCuringMove(NonDamagingMove):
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

@register_move("mud-sport")
class MudSport(NonDamagingMove):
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

        battle.field_flags.mud_sport = True
        battle.field_flags.mud_sport_counter = randint(5, 7)
        print("Electric's power has been dampened!")

@register_move("water-sport")
class WaterSport(NonDamagingMove):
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

        battle.field_flags.water_sport = True
        battle.field_flags.water_sport_counter = randint(5, 7)
        print("Fire's power has been weakened!")

@register_move("refresh")
class Refresh(NonDamagingMove):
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

        if any(isinstance(status) in [Paralysis, Poison, BadlyPoisoned, Burn] for status in attacker.status.status):
            attacker.status.status = None
            print(f"{attacker.name}'s status was cured!")
        else:
            print("But it failed!")

@register_move("miracle-eye")
class MiracleEye(NonDamagingMove):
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

        defender.battle_flags.miracle_eye = True

@register_move("power-swap")
class PowerSwap(NonDamagingMove):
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

        defender_stat_changes = {
            "attack": defender.stats.stat_changes["attack"],
            "sp-attack": defender.stats.stat_changes["sp-attack"],
        }

        attacker_stat_changes = {
            "attack": attacker.stats.stat_changes["attack"],
            "sp-attack": attacker.stats.stat_changes["sp-attack"],
        }

        attacker.stats.stat_changes = defender_stat_changes
        defender.stats.stat_changes = attacker_stat_changes 

        print(f"{attacker.name}'s offensive stat changes were swapped with {defender.name}'s!")

@register_move("guard-swap")
class GuardSwap(NonDamagingMove):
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

        defender_stat_changes = {
            "defense": defender.stats.stat_changes["defense"],
            "sp-defense": defender.stats.stat_changes["sp-defense"],
        }

        attacker_stat_changes = {
            "defense": attacker.stats.stat_changes["defense"],
            "sp-defense": attacker.stats.stat_changes["sp-defense"],
        }

        attacker.stats.stat_changes = defender_stat_changes
        defender.stats.stat_changes = attacker_stat_changes 

        print(f"{attacker.name}'s defensive stat changes were swapped with {defender.name}'s!")

@register_move("heart-swap")
class HeartSwap(NonDamagingMove):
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

        defender_stat_changes = {
            **defender.stats.stat_changes
        }

        attacker_stat_changes = {
            **attacker.stats.stat_changes
        }

        attacker.stats.stat_changes = defender_stat_changes
        defender.stats.stat_changes = attacker_stat_changes 

        print(f"{attacker.name}'s stat changes were swapped with {defender.name}'s!")

class Acupressure(NonDamagingMove):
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

        stats = ["attack", "defense", "sp-attack", "sp-defense", "speed", "accuracy", "evasion"]

        chosen_stat = choice(stats)

        attacker.stats.modify_stat(chosen_stat, 1)
        print(f"{attacker.name}'s {chosen_stat} rose!")

@register_move("nightmare")
class Nightmare(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        if isinstance(defender.status.status, Sleep):
            defender.battle_flags.add_effect("nightmare")
            print(f"{defender.name}'s began having nightmares!")
        else:
            print("But it failed!")

@register_move("psycho-shift")
class PsychoShift(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        attacker_status = attacker.status.status

        defender.status.status = attacker_status
        attacker.status.status = None

        print(f"{attacker.name}'s status effect was transferred to {defender.name}!")

@register_move("autotomize")
class Autotomize(NonDamagingMove):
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

        attacker.modify_stat("speed", 2)
        attacker.stats.current_weight = max(0.1, attacker.stats.current_weight - 100)
        print(f"{attacker.name}'s speed rose!")

@register_move("reflect-type")
class ReflectType(NonDamagingMove):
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

        attacker.types = defender.types
        print(f"{attacker.name}'s type was changed to match {defender.name}'s!")

@register_move("bestow")
class Bestow(NonDamagingMove):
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

        if not attacker.held_item or not defender.held_item or not defender.battle_flags.substitute:
            defender.held_item = attacker.held_item
            attacker.held_item = None
            print(f"{attacker.name} gave {defender.name} {defender.held_item}!")
        else:
            print("But it failed!")

@register_move("ion-deluge")
class IonDeluge(NonDamagingMove):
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

        if not battle.field_flags.ion_deluge:
            battle.field_flags.ion_deluge = True
            print(f"{attacker.name} electrified the field!")
        else:
            print("But it failed!")

@register_move("venom-drench")
class VenomDrench(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        if isinstance(defender.status.status, Poison) or isinstance(defender.status.status, BadlyPoisoned):
            defender.stats.modify_stat("attack", -1)
            defender.stats.modify_stat("special-attack", -1)
            defender.stats.modify_stat("speed", -1)
        else:
            print("But it failed!")

@register_move("powder")
class Powder(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):        
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
    
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        defender.battle_flags.add_effect("powder")
        print(f"{defender.name} was covered in powder!")

@register_move("tar-shot")
class TarShot(NonDamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None):        
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        defender.stats.modify_stat("speed", -1)

        if defender.battle_flags.has_effect("tar_shot"):
            return

        defender.battle_flags.add_effect("tar_shot")
        print(f"{defender.name} was covered in tar!")

@register_move("metronome")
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

@register_move("no-retreat")
class NoRetreat(StatChangingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases, stats)

    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.has_effect("no_retreat"):
            print("But it failed!")
            return

        super().execute(attacker, defender, battle, **kwargs)

        attacker.battle_flags.add_effect("no_retreat")
        attacker.battle_flags.cannot_switch = True

class Octolock(NonDamagingMove):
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

        defender.battle_flags.add_effect("octolock")
        defender.battle_flags.cannot_switch = True
        print(f"{defender.name} was locked into an octolock!")

@register_move("power-shift")
@register_move("power-trick")
class PowerTrickOrShift(NonDamagingMove):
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

        attacker.battle_flags.add_effect("power_trick")
        print(f"{attacker.name} swapped its attack stats with their defense stats!")

@register_move("take-heart")
class TakeHeart(StatChangingMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None, bases=None, stats=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            effect_overrides, bases, stats)

    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if attacker.status.status:
            attacker.status.status = None
            print(f"{attacker.name} was cured of its status condition!")

@register_move("swagger")
class Swagger(NonDamagingMove):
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

        defender.stats.modify_stat("attack", 2)
        defender.status.apply_confusion()

@register_move("flatter")
class Flatter(NonDamagingMove):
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

        defender.stats.modify_stat("special-attack", 1)
        defender.status.apply_confusion()