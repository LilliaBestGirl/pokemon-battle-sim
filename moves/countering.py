from __future__ import annotations
from typing import TYPE_CHECKING
from moves.base import DamagingMove
from utils.decorators import register_move

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from battle import Battle

@register_move("counter")
class Counter(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp=0,
            priority=-5, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle: Battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        attack = attacker.battle_flags.hit_by
        damage_taken = attacker.battle_flags.damage_taken
        if attack:
            if attack.category == "Physical":
                if damage_taken == 0 or attacker.battle_flags.substitute:
                    print(f"But it failed (0 damage)!")
                    return

                damage = damage_taken * 2
                defender.take_damage(damage)
                print(f"{attacker.name} reflected the attack for {damage} damage!")

                attacker.battle_flags.damage_taken = 0
            else:
                print("But it failed!")
        else:
            print("But it failed!")

@register_move("mirror-coat")
class MirrorCoat(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp=0,
            priority=-5, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle: Battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        attack = attacker.battle_flags.hit_by
        damage_taken = attacker.battle_flags.damage_taken

        if attack:
            if attack.category == "Special":
                if damage_taken == 0 or attacker.battle_flags.substitute:
                    print(f"{attacker.name}'s Mirror Coat failed!")
                    return

                damage = damage_taken * 2
                defender.take_damage(damage)
                print(f"{attacker.name} reflected the attack for {damage} damage!")

                attacker.battle_flags.damage_taken = 0
            else:
                print("But it failed!")
        else:
            print("But it failed!")

@register_move("bide")
class Bide(DamagingMove):
    can_be_copycat_called = False
    can_be_assist_called = False
    can_be_called_by_sleep_talk = False
    can_be_mirrored = False

    def __init__(
            self, name, move_type, category, pp=0,
            priority=1, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker: Pokemon, defender: Pokemon, battle: Battle, **kwargs):
        if attacker.battle_flags.bide:
            attacker.battle_flags.bide_counter -= 1

            if attacker.battle_flags.bide_counter == 0:
                damage = attacker.battle_flags.damage_stored * 2
                print(f"{attacker.name} unleashed energy for {damage} damage!")

                if self.is_defender_protected(attacker, defender, self):
                    print(f"{defender.name} protected itself!")
                    return

                defender.take_damage(damage)
                attacker.battle_flags.damage_stored = 0
            else:
                print(f"{attacker.name} is storing energy...")
            return
        
        attacker.battle_flags.bide = True
        attacker.battle_flags.bide_counter = 2
        attacker.battle_flags.damage_stored = 0
        attacker.battle_flags.locked_move = self
        print(f"{attacker.name} began storing energy!")

@register_move("metal-burst")
@register_move("comeuppance")
class MetalBurst(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=-5, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if self.is_defender_protected(attacker, defender, self):
            print(f"{defender.name} protected itself!")
            return

        damage_taken = attacker.battle_flags.damage_taken

        damage = damage_taken * 1.5
        defender.take_damage(damage)