from __future__ import annotations
from typing import TYPE_CHECKING
from math import ceil
from moves.base import DamagingMove
from moves.multistrike import RandomMultistrikeMove
from core.effects import boost_or_drop_stat, apply_status
from core.status import Sleep, Burn
from core.damage import does_move_hit
from core.effects import cause_flinch
from utils.enums_data import MoveBase
from utils.decorators import register_move

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from battle import Battle

@register_move("knock-off")
class KnockOff(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)

    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, **kwargs)

        """
            * Boost power by 50% if item can be knocked off
            TODO: Remove all held items unless:
                * Mega Stone or Z-Crystal
                * Red/Blue Orb from Groudon/Kyogre
                * Memories from Silvally
                * Plates from Arceus
                * Rusted Sword/Shield from Zacian/Zamazenta
                * Masks from Ogerpon
                * Booster Energy from Paradox Pokemon
                * Pokemon has the ability Sticky Hold
                * Target is behind a substitute
        """

@register_move("rollout")
class Rollout(DamagingMove):
    def __init__(
            self, name="Rollout", move_type="Rock",
            category="Physical", pp=10, crit_rate=0,
            priority=0, target="opponent", accuracy=90,
            bases=None, base_power=30, effect_overrides=None,
            makes_contact=True):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def reset(self, user: Pokemon):
        user.battle_flags.locked_move = None
        self.base_power = 30
        user.battle_flags.rollout_state = {
            "active": False,
            "count": 0,
            "base_power": self.base_power,
            "defense_curl": False
        }

    def execute(self, attacker, defender, battle, **kwargs):
        state = attacker.battle_flags.rollout_state

        if not state["active"]:
            state["active"] = True
            state["count"] = 1
            state["base_power"] = self.base_power * (2 if state["defense_curl"] else 1)
        else:
            state["count"] += 1
            state["base_power"] *= 2

        self.base_power = state["base_power"]

        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            self.reset(attacker)
            return

        attacker.battle_flags.locked_move = self.__class__(**self._copy_init_args())

        if state["counter"] == 5:
            self.reset(attacker)

@register_move("ice-ball")
class IceBall(Rollout):
    def __init__(
            self, name="Ice Ball", move_type="Ice",
            category="Physical", pp=10, crit_rate=0,
            priority=0, target="opponent", accuracy=90,
            bases=None, base_power=0, effect_overrides=None,
            makes_contact=True):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        state = attacker.battle_flags.rollout_state

        if not state["active"]:
            state["active"] = True
            state["count"] = 1
            state["base_power"] = self.base_power
        else:
            state["count"] += 1
            state["base_power"] *= 2

        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            self.reset(attacker)
            return

        attacker.battle_flags.locked_move = self.__class__(**self._copy_init_args())

        if state["counter"] == 5:
            self.reset(attacker)

@register_move("brick-break")
@register_move("psychic-fangs")
class ScreenShatteringMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        trainer = battle.get_trainer_of(attacker)
        battle.screen_manager.shatter_screens(trainer)
        print("The screens were shattered!")

        super().execute(attacker, defender, battle, **kwargs)

@register_move("raging-bull")
class RagingBull(ScreenShatteringMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_type(self, attacker, defender, battle):
        if "Fire" in attacker.types: return "Fire"
        if "Water" in attacker.types: return "Water"
        if "Fighting" in attacker.types: return "Fighting"

        return "Normal"
    
@register_move("super-fang")
@register_move("ruination")
class SuperFang(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        from utils.rules import TYPE_EFFECTIVENESS

        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        for defender_type in defender.types:
            if TYPE_EFFECTIVENESS.get(self.type, {}).get(defender_type, 1.0) == 0.0:
                print("But it failed!")
                return

        if does_move_hit(attacker, defender, self, battle):
            defender.battle_flags.hit_by = self.__class__(**self._copy_init_args())
            defender.battle_flags.was_hit = True
            defender.battle_flags.times_hit += 1
            attacker.battle_flags.last_hit_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.move_failed_last_turn = False
            
            damage = defender.stats.current_hp - (defender.stats.current_hp // 2)

            defender.take_damage(damage)
            
            if damage == 0:
                return False
        else:
            attacker.battle_flags.last_hit_move = None
            attacker.battle_flags.move_failed_last_turn = True
            print("But it missed!")
            return False

        if defender.battle_flags.focused:
            defender.battle_flags.focused = False

        if defender.battle_flags.heating_up and self.makes_contact:
            apply_status(attacker, defender, Burn())

        if defender.battle_flags.shell_trap and self.category == "Physical":
            defender.battle_flags.shell_trap_triggered = True
            battle.turn_manager.action_manager.move_to_front(defender)

@register_move("throat-chop")
class ThroatChop(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if not attacker.battle_flags.timed_flags["throat_chop"]["active"]:
            attacker.battle_flags.timed_flags["throat_chop"]["active"] = True
            attacker.battle_flags.timed_flags["throat_chop"]["counter"] = 3

@register_move("endeavor")
class Endeavor(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if does_move_hit(attacker, defender, self, battle):
            if self.is_defender_protected(attacker, defender, self):
                print(f"{defender.name} protected itself!")
                return False

            defender.battle_flags.hit_by = self.__class__(**self._copy_init_args())
            defender.battle_flags.was_hit = True
            defender.battle_flags.times_hit += 1
            attacker.battle_flags.last_hit_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.move_failed_last_turn = False

            if defender.stats.current_hp == attacker.stats.current_hp:
                print("But it failed!")
                return False

            defender.stats.current_hp = attacker.stats.current_hp
        else:
            attacker.battle_flags.last_hit_move = None
            print("But it missed!")
            return False

        if defender.battle_flags.focused:
            defender.battle_flags.focused = False

        if defender.battle_flags.heating_up and self.makes_contact:
            apply_status(attacker, defender, Burn())

        if defender.battle_flags.shell_trap and self.category == "Physical":
            defender.battle_flags.shell_trap_triggered = True
            battle.turn_manager.action_manager.move_to_front(defender)

@register_move("sucker-punch")
@register_move("thunderclap")
class SuckerPunch(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=2, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
    
    def execute(self, attacker, defender, battle, **kwargs):
        from utils.enums_data import ActionType

        actions = battle.turn_manager.action_manager.actions

        defender_action = next(
            (a for a in actions if a.pokemon is defender),
            None
        )

        print("Defender Action", defender_action.action_type)

        if not defender_action or defender_action.action_type != ActionType.MOVE:
            print("But it failed!")
            return
        
        if not isinstance(defender_action.move, DamagingMove):
            print("But it failed!")
            return

        super().execute(attacker, defender, battle, **kwargs)

@register_move("upper-hand")
class UpperHand(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        from utils.enums_data import ActionType

        actions = battle.turn_manager.action_manager.actions

        defender_action = next(
            (a for a in actions if a.pokemon is defender),
            None
        )

        if not defender_action or not defender_action.action_type != ActionType.MOVE:
            print("But it failed!")
            return
        
        if not isinstance(defender_action.move, DamagingMove):
            print("But it failed!")
            return
        
        if defender_action.move.get_priority(attacker, defender, battle) < 1 and defender_action.move.get_priority(attacker, defender, battle) > 3:
            print("But it failed!")
            return

        super().execute(attacker, defender, battle, **kwargs)
        cause_flinch(attacker, defender)

@register_move("sky-drop")
class SkyDrop(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if defender.weight >= 200:
            print(f"{attacker.name} can't lift {defender.name}!")
            return
        
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if does_move_hit(attacker, defender, self, battle):
            if self.is_defender_protected(attacker, defender, self):
                print(f"{defender.name} protected itself!")
                return False

            if not attacker.is_charging:
                attacker.battle_flags.is_charging = True
                attacker.battle_flags.semi_invulnerable = self.name
                attacker.battle_flags.locked_move = self.__class__(**self._copy_init_args())
                attacker.battle_flags.move_failed_last_turn = False
                attacker.battle_flags.cannot_switch = True

                defender.battle_flags.sky_drop_suppressed = True
            else:
                if attacker.semi_invulnerable:
                    attacker.battle_flags.semi_invulnerable = None

                attacker.battle_flags.is_charging = False
                attacker.battle_flags.locked_move = None
                attacker.battle_flags.cannot_switch = False

                defender.battle_flags.sky_drop_suppressed = False

                super().execute(attacker, defender, battle, **kwargs)

@register_move("fake-out")
class FakeOut(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.just_switched_in:
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

@register_move("uproar")
class Uproar(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=[MoveBase.SOUND], base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.locked_move is None:
            attacker.battle_flags.locked_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.locked_counter = 3
            attacker.battle_flags.uproar = True

            print(f"{attacker.name} is locked into {self.name}!")
        else:
            print(f"{attacker.name} continues to use {self.name}!")

        super().execute(attacker, defender, **kwargs)

@register_move("spit-up")
class SpitUp(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker: Pokemon, defender: Pokemon):
        stockpile_count = attacker.battle_flags.stockpile

        return 100 * stockpile_count
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        stockpile_count = attacker.battle_flags.stockpile

        if attacker.battle_flags.stockpile == 0:
            print(f"But {attacker.name} couldn't spit up a thing!")
            return
        
        super().execute(attacker, defender, battle, **kwargs)

        boost_or_drop_stat(attacker, {"def": stockpile_count * -1})
        boost_or_drop_stat(attacker, {"spdef": stockpile_count * -1})
        attacker.battle_flags.stockpile = 0

@register_move("snore")
class Snore(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=[MoveBase.SOUND], base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
    
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if isinstance(attacker.status.status, Sleep):
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

@register_move("focus-punch")
class FocusPunch(DamagingMove):
    can_be_copycat_called = False
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=-3, target="opponent",
            accuracy=100, bases=[MoveBase.PUNCHING], base_power=150,
            effect_overrides=None, makes_contact=True):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def on_turn_start(self, user: Pokemon):
        user.battle_flags.focused = True
        print(f"{user.name} is tightening its focus!")
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.focused:
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print(f"{attacker.name} lost focus!")

@register_move("beak-blast")
class BeakBlast(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=-3, target="opponent",
            accuracy=100, bases=None, base_power=100,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def on_turn_start(self, user: Pokemon):
        user.battle_flags.heating_up = True
        print(f"{user.name} is heating up!")

@register_move("shell-trap")
class ShellTrap(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=-3, target="opponent",
            accuracy=100, bases=None, base_power=150,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def on_turn_start(self, user):
        user.battle_flags.shell_trap = True
        print(f"{user.name} set a trap!")

    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if defender.battle_flags.shell_trap_triggered:
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

@register_move("feint")
class Feint(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=2, target="opponent",
            accuracy=100, bases=None, base_power=30,
            effect_overrides=["bypasses_protect"],
            makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
    
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if defender.battle_flags.protected:
            defender.battle_flags.protected = False
            defender.battle_flags.active_protect_move = None
            print(f"{defender.name} is no longer protected!")

@register_move("weather-ball")
class WeatherBall(DamagingMove):
    def __init__(
            self, name, move_type="Normal", category="Special",
            pp=15, crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=[MoveBase.BALL_OR_BOMB], base_power=50,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_type(self, battle: Battle):
        from utils.rules import WEATHER_EFFECTS

        weather = battle.weather_manager.weather

        if weather and WEATHER_EFFECTS[weather.name].get("weather_ball_mod", None):
            mod = WEATHER_EFFECTS[weather.name]["weather_ball_mod"][0]
            return mod
        
        return self.move_type
    
    def get_base_power(self, attacker: Pokemon, defender: Pokemon, battle: Battle):
        from utils.rules import WEATHER_EFFECTS

        weather = battle.weather_manager.weather

        if weather and WEATHER_EFFECTS[weather.name].get("weather_ball_mod", None):
            mod = WEATHER_EFFECTS[weather.name]["weather_ball_mod"][1]
            return mod
        
        return self.base_power

@register_move("terrain-pulse")
class TerrainPulse(DamagingMove):
    def __init__(
            self, name="Terrain Pulse", move_type="Normal",
            category="Special", pp=10, crit_rate=0, priority=0,
            target="opponent", accuracy=100, bases=None,
            base_power=50, effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_type(self, battle):
        from utils.rules import TERRAIN_EFFECTS

        terrain = battle.terrain_manager.terrain
        
        if terrain:
            return TERRAIN_EFFECTS[terrain.name]["terrain_pulse_mod"][0]
        
        return self.move_type
    
    def get_base_power(self, attacker: Pokemon, defender: Pokemon, battle: Battle):
        from utils.rules import TERRAIN_EFFECTS

        terrain = battle.terrain_manager.terrain
        
        if terrain:
            return TERRAIN_EFFECTS[terrain.name]["terrain_pulse_mod"][1]
        
        return self.base_power

@register_move("secret-power")
class SecretPower(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        from utils.rules import TERRAIN_EFFECTS

        super().execute(attacker, defender, battle, **kwargs)
    
        terrain = battle.terrain_manager.terrain
        
        if terrain:
            secondary_effect = TERRAIN_EFFECTS[terrain.name]["secret_power_secondary"]

            self.apply_secondary_effects(attacker, defender, secondary_effect, has_sheer_force=attacker.ability == "Sheer Force")

@register_move("clear-smog")
class ClearSmog(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=50,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        for stat in defender.stats.stat_changes.keys():
            defender.stats.stat_changes[stat] = 0

        print(f"{defender.name}'s stat changes have been reset!")

@register_move("final-gambit")
class FinalGambit(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if does_move_hit(attacker, defender, self, battle):
            if self.is_defender_protected(attacker, defender, self):
                print(f"{defender.name} protected itself!")
                return False
            
            defender.battle_flags.hit_by = self.__class__(**self._copy_init_args())
            defender.battle_flags.was_hit = True
            defender.battle_flags.times_hit += 1
            attacker.battle_flags.last_hit_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.move_failed_last_turn = False
            
            attacker_current_hp = attacker.stats.current_hp
            defender.take_damage(attacker_current_hp)
            attacker.stats.current_hp = 0
        else:
            print("But it missed!")

@register_move("fell-stinger")
class FellStinger(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=50,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)

        if defender.is_fainted():
            attacker.stats.modify_stat("attack", 3)

@register_move("skull-bash")
class SkullBash(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=100,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        if not attacker.battle_flags.is_charging:
            attacker.battle_flags.is_charging = True
            attacker.battle_flags.semi_invulnerable = self.name
            attacker.battle_flags.locked_move = self
            attacker.battle_flags.cannot_switch = True
            attacker.stats.modify_stat("defense", 1)

        else:
            if attacker.battle_flags.semi_invulnerable:
                attacker.battle_flags.semi_invulnerable = None
                attacker.battle_flags.is_charging = False
                attacker.battle_flags.locked_move = None
                attacker.battle_flags.cannot_switch = False

                super().execute(attacker, defender, battle, **kwargs)

@register_move("dream-eater")
class DreamEater(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=100,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        if isinstance(defender.status.status, Sleep):
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

@register_move("salt-cure")
class SaltCure(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=20,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        defender.battle_flags.add_effect("salt_cure")
        print(f"{defender.name} was affected by Salt Cure!")

@register_move("revelation-dance")
class RevelationDance(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=80,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
    
    def get_type(self, attacker, defender, battle):
        # NOTE: Move is unique to Oricorio
        return attacker.types[0]
    
@register_move("jaw-lock")
class JawLock(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=80,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        defender.battle_flags.add_effect("jaw_lock", {"source": attacker})
        print(f"{defender.name} became trapped!")

@register_move("scale-shot")
class ScaleShot(RandomMultistrikeMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        attacker.stats.modify_stat("defense", -1)

@register_move("shell-side-arm")
class ShellSideArm(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=90,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_category(self, attacker, defender, battle):
        from core.damage import calculate_damage

        self.category = "Physical"
        physical_damage = calculate_damage(attacker, defender, battle, self)
        self.category = "Special"
        special_damage = calculate_damage(attacker, defender, battle, self)

        if physical_damage > special_damage:
            return "Physical"
        else:
            return "Special"
        
@register_move("grassy-glide")
class GrassyGlide(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=55,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_priority(self, attacker, defender, battle):
        if battle.terrain_manager.terrain.name == "Grassy Terrain":
            return self.priority + 1
        
        return self.priority
    
@register_move("burning-jealousy")
class BurningJealousy(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=70,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        if defender.battle_flags.stats_raised:
            defender.status.status = Burn()

@register_move("alluring-voice")
class AlluringVoice(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=75,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        if defender.battle_flags.stats_raised:
            defender.status.apply_confusion()

@register_move("poltergeist")
class Poltergeist(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=90,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if not defender.held_item:
            print("But it failed!")
            return

        if does_move_hit(attacker, defender, self, battle):
            defender.battle_flags.hit_by = self.__class__(**self._copy_init_args())
            defender.battle_flags.was_hit = True
            defender.battle_flags.times_hit += 1
            attacker.battle_flags.last_hit_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.move_failed_last_turn = False
            
            damage = self.apply_damage(attacker, defender, battle=battle)
            
            if damage == 0:
                return False
        else:
            attacker.battle_flags.last_hit_move = None
            attacker.battle_flags.move_failed_last_turn = True
            print("But it missed!")
            return False


@register_move("chloroblast")    
class Chloroblast(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=150,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success =  super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        # check for Rock Head/Magic Guard
        attacker.stats.current_hp -= ceil(attacker.stats.max_hp / 2)
        print(f"{attacker.name} took damage in recoil!")

@register_move("ice-spinner")
class IceSpinner(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=80,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        battle.terrain_manager.remove_terrain()

@register_move("glaive-rush")
class GlaiveRush(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=120,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        attacker.battle_flags.add_effect("glaive_rush")

@register_move("collision-course")
@register_move("electro-drift")
class CollisionCourse(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=100,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def apply_damage(self, attacker, defender, battle, **kwargs):
        from core.damage import calculate_damage

        if self.is_defender_protected(attacker, defender, self):
            attacker.battle_flags.move_failed_last_turn = True
            print(f"{defender.name} protected itself!")
            return False

        damage, modifier, is_crit = calculate_damage(attacker, defender, self, battle)

        if modifier == 0:
            print(f"It doesn't affect {defender.name}...")
        elif modifier > 1:
            print("It's super effective!")
        elif modifier < 1:
            print("It's not very effective...")

        if modifier > 1:
            damage *= 0.33

        if modifier > 0 and is_crit:
            print("A critical hit!")

        if defender.battle_flags.substitute and attacker.ability != "Infiltrator":
            defender.battle_flags.substitute[0] -= damage
            if defender.battle_flags.substitute[0] <= 0:
                print(f"{defender.name}'s substitute fainted!")
                defender.battle_flags.substitute = None
            else:
                print(f"{defender.name}'s substitute took {damage} damage!")
        elif self.check_defender_survival(defender, damage):
            defender.battle_flags.damage_taken += damage
            defender.stats.current_hp = 1
        else:
            defender.battle_flags.damage_taken = damage
            defender.take_damage(damage)

        return damage
    
@register_move("syrup-bomb")
class SyrupBomb(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=100,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        attacker.battle_flags.add_effect("syrup_bomb", {"counter": 3})

@register_move("psychic-noise")
class PsychicNoise(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=100,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        attacker.battle_flags.timed_flags["heal_block"]["active"] = True
        attacker.battle_flags.timed_flags["heal_block"]["counter"] = 3