from __future__ import annotations
from typing import TYPE_CHECKING
from core.damage import does_move_hit, calculate_damage
from utils.rules import SECONDARY_EFFECTS

if TYPE_CHECKING:
    from core.pokemon import Pokemon

class Move:
    name: str
    move_type: str
    secondary_type: str | None
    category: str
    accuracy: int
    pp: int
    priority: int
    target: str

    can_be_copycat_called = True
    can_be_assist_called = True
    can_be_called_by_sleep_talk = True
    can_be_copied_by_mimic = True
    can_be_sketch_copied = True
    can_be_mirrored = True

    def __init__(
            self, name, move_type, category,
            pp, priority=0, target="opponent",
            accuracy=100):
        self.name = name
        self.move_type = move_type
        self.category = category
        self.accuracy = accuracy
        self.pp = pp
        self.priority = priority
        self.target = target
        self.disabled = False

class DamagingMove(Move):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None, makes_contact=False):
        super().__init__(name, move_type, category, pp, priority, target, accuracy)

        self.base_power = base_power
        self.effect_overrides = effect_overrides or []
        self.makes_contact = makes_contact

    def on_turn_start(self, user: Pokemon):
        pass

    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self
        battle.turn_manager.last_used_move[attacker] = self

        if does_move_hit(attacker, defender, self, battle):
            self.apply_damage(attacker, defender, current_power=kwargs.get("calculated_power", None), battle=battle)
            if defender.battle_flags.focused:
                defender.battle_flags.focused = False
        else:
            print("But it missed!")
            return

        secondary_effects = SECONDARY_EFFECTS.get(self.name, None)
        if secondary_effects:
            self.apply_secondary_effects(attacker, defender, secondary_effects, has_sheer_force=attacker.ability == "Sheer Force")

    def apply_damage(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        power = kwargs.get("current_power") or self.base_power
        damage, modifier, is_crit = calculate_damage(attacker, defender, self, battle, base_power_override=power)

        if modifier == 0:
            print(f"It doesn't affect {defender.name}...")
        elif modifier > 1:
            print("It's super effective!")
        elif modifier < 1:
            print("It's not very effective...")

        if is_crit:
            print("A critical hit!")

        if defender.battle_flags.substitute and attacker.ability != "Infiltrator":
            defender.battle_flags.substitute[0] -= damage
            if defender.battle_flags.substitute[0] <= 0:
                print(f"{defender.name}'s substitute fainted!")
                defender.battle_flags.substitute = None
            else:
                print(f"{defender.name}'s substitute took {damage} damage!")
        else:
            defender.take_damage(damage)

        return damage
    
    def apply_secondary_effects(self, user, target, effect, has_sheer_force):
        if has_sheer_force and not effect.kwargs.get("bypass_sheer_force", False):
            return
        effect.apply(user, target)

    def __str__(self):
        return f"{self.name}, Power: {self.base_power}, Accuracy: {self.accuracy}"

class NonDamagingMove(Move):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(name, move_type, category, pp, priority, target, accuracy)

        self.effect_overrides = effect_overrides or []

    def execute(self, attacker: Pokemon, defender: Pokemon, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if attacker.battle_flags.timed_flags["taunted"]["active"]:
            print(f"{attacker.name} couldn't use {self.name} after the taunt!")
            return
        
        if defender.battle_flags.substitute and attacker.ability != "Infiltrator":
            attacker.battle_flags.last_used_move = self
            battle.turn_manager.last_move = self
            print(f"{defender.name}'s substitute blocked {self.name}!")
            return
     
        attacker.battle_flags.last_used_move = self
        battle.turn_manager.last_move = self
        
class DynamicPowerMove(Move):
    def __init__(self, name, move_type, category, pp, priority=0, target="opponent", accuracy=100):
        super().__init__(name, move_type, category, pp, priority, target, accuracy)

    def calculate_base_power(self, attacker, defender):
        raise NotImplementedError("Function must be implemented by its subclasses")
    
    def execute(self, attacker, defender, battle, **kwargs):
        calculated_power = self.calculate_base_power(attacker, defender)
        attacker.battle_flags.last_used_move = self
        battle.turn_manager.last_move = self
        super().execute(attacker, defender, battle, calculated_power=calculated_power)