from __future__ import annotations
from typing import TYPE_CHECKING
from moves.base import DamagingMove, DynamicPowerMove
from core.effects import boost_or_drop_stat
from core.status import Sleep

if TYPE_CHECKING:
    from core.pokemon import Pokemon

class KnockOff(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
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

class FakeOut(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.just_switched_in:
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

class SpitUp(DynamicPowerMove):
    def __init__(
            self, name, type, category, pp=0, priority=0,
            target="opponent", base_power=0, accuracy=100):
        super().__init__(
            name, type, category, pp, priority,
            target, base_power, accuracy)
        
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
            self, name, type, category, pp=0, priority=0,
            target="opponent", base_power=0, accuracy=100):        
        super().__init__(
            name, type, category, pp, priority,
            target, base_power, accuracy)
    
    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if isinstance(attacker.status.status, Sleep):
            super().execute(attacker, defender, battle, **kwargs)
        else:
            print("But it failed!")

class FocusPunch(DamagingMove):
    can_be_copycat_called = False
    def __init__(
            self, name, type, category, pp=0,
            priority=-3, target="opponent", base_power=0,
            accuracy=100):        
        super().__init__(
            name, type, category, pp, priority,
            target, base_power, accuracy)
        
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
    def __init__(
            self, name, move_type, category, pp=0,
            priority=-3, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact)
        
    def on_turn_start(self, user: Pokemon):
        user.battle_flags.heating_up = True
        print(f"{user.name} is heating up!")