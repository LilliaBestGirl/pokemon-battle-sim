from __future__ import annotations
from typing import TYPE_CHECKING
from moves.base import DamagingMove, DynamicPowerMove
from core.effects import boost_or_drop_stat
from core.status import Sleep
from core.damage import does_move_hit
from utils.enums_data import MoveBase

if TYPE_CHECKING:
    from core.pokemon import Pokemon

class KnockOff(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)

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

class SkyDrop(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if defender.weight >= 200:
            print(f"{attacker.name} can't lift {defender.name}!")
            return
        
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if does_move_hit(attacker, defender, self, battle):
            if not attacker.is_charging:
                attacker.battle_flags.is_charging = True
                attacker.battle_flags.semi_invulnerable = self.name
                attacker.battle_flags.locked_move = self.__class__(**self._copy_init_args())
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

class FakeOut(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.just_switched_in:
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

class Uproar(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=[MoveBase.SOUND]):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.locked_move is None:
            attacker.battle_flags.locked_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.locked_counter = 3
            attacker.battle_flags.uproar = True

            print(f"{attacker.name} is locked into {self.name}!")
        else:
            print(f"{attacker.name} continues to use {self.name}!")

        super().execute(attacker, defender, **kwargs)

class SpitUp(DynamicPowerMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def calculate_base_power(self, attacker: Pokemon, defender: Pokemon):
        stockpile_count = attacker.battle_flags.stockpile

        return 100 * stockpile_count
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        stockpile_count = attacker.battle_flags.stockpile

        if attacker.battle_flags.stockpile == 0:
            print(f"But {attacker.name} couldn't spit up a thing!")
            return
        
        super().execute(attacker, defender, battle, **kwargs)

        boost_or_drop_stat(attacker, "def", stockpile_count * -1)
        boost_or_drop_stat(attacker, "spdef", stockpile_count * -1)
        attacker.battle_flags.stockpile = 0

class Snore(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
    
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if isinstance(attacker.status.status, Sleep):
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

class FocusPunch(DamagingMove):
    can_be_copycat_called = False
    def __init__(
            self, name, move_type, category, pp=0,
            priority=-3, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy,
            base_power, effect_overrides,
            makes_contact, bases)
        
    def on_turn_start(self, user: Pokemon):
        user.battle_flags.focused = True
        print(f"{user.name} is tightening its focus!")
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.focused:
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print(f"{attacker.name} lost focus!")

class BeakBlast(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp=0,
            priority=-3, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def on_turn_start(self, user: Pokemon):
        user.battle_flags.heating_up = True
        print(f"{user.name} is heating up!")

class ShellTrap(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp=0,
            priority=-3, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def on_turn_start(self, user):
        user.battle_flags.shell_trap = True
        print(f"{user.name} set a trap!")

    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if defender.battle_flags.shell_trap_triggered:
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

class Belch(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_mirrored = False
    
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if defender.battle_flags.ate_a_berry:
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")