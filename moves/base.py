from __future__ import annotations
from typing import TYPE_CHECKING
from core.damage import does_move_hit, calculate_damage
from core.effects import apply_status
from core.status import Burn
from utils.enums_data import SinglesMoveTargets

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from battle import Battle

class Move:
    # name: str
    # move_type: str
    # secondary_type: str | None
    # category: str
    # accuracy: int
    # pp: int
    # priority: int
    # target: str

    can_be_copycat_called = True
    can_be_assist_called = True
    can_be_called_by_sleep_talk = True
    can_be_copied_by_mimic = True
    can_be_sketch_copied = True
    can_be_mirrored = True
    can_be_encored = True

    mimicked = False
    snatched = False
    sealed = False

    def __init__(
            self, name, move_type, category,
            pp, priority, target, accuracy, bases):
        self.name = name
        self.move_type = move_type
        self.category = category
        self.accuracy = accuracy
        self.priority = priority
        self.raw_target = SinglesMoveTargets(target)
        self.target = self.resolve_target(self.raw_target)
        self.bases = bases or []

        self.max_pp = pp
        self.current_pp = pp

    def get_base_power(self, attacker: Pokemon, defender: Pokemon, battle: Battle):
        return self.base_power
    
    def get_category(self, attacker: Pokemon, defender: Pokemon, battle: Battle):
        return self.category
    
    def get_priority(self, attacker: Pokemon, defender: Pokemon, battle: Battle):
        return self.priority
    
    def resolve_target(self, target):
        from utils.enums_data import SinglesMoveTargets

        if target in {SinglesMoveTargets.ALL_OPPONENTS, SinglesMoveTargets.ALL_OTHER_POKEMON, SinglesMoveTargets.RANDOM_OPPONENT}:
            return SinglesMoveTargets.SELECTED_POKEMON
        
        return target

    def is_defender_protected(self, attacker: Pokemon, defender: Pokemon, move):
        if not defender.battle_flags.protected:
            return False

        if "bypasses_protect" in move.effect_overrides or attacker.ability == "Unseen Fist":
            return False
            
        from utils.rules import PROTECTION_RULES
        from utils.registries import PROTECTION_CONDITIONS, PROTECTION_EXTRA_EFFECTS

        active_protect_move = defender.battle_flags.active_protect_move
        rule = PROTECTION_RULES[active_protect_move.name]

        if rule:
            blocked = PROTECTION_CONDITIONS[rule["condition"]](attacker, defender, active_protect_move)

            if blocked:
                if PROTECTION_EXTRA_EFFECTS[rule["extra_effect"]]:
                    PROTECTION_EXTRA_EFFECTS[rule["extra_effect"]](attacker, defender, active_protect_move)
                
                return True
            
        return False
    
    def reset(self, user: Pokemon):
        pass

class DamagingMove(Move):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority, target, accuracy,
            bases, base_power, effect_overrides,
            makes_contact):
        super().__init__(name, move_type, category, pp, priority, target, accuracy, bases)

        self.base_power = base_power
        self.crit_rate = crit_rate
        self.effect_overrides = effect_overrides or []
        self.makes_contact = makes_contact

        self.secondary_effects = []

    def get_type(self, attacker: Pokemon, defender: Pokemon, battle: Battle):
        if battle.field_flags.ion_deluge and self.move_type == "Normal":
            return "Electric"
        
        return self.move_type

    def on_turn_start(self, user: Pokemon):
        pass

    def execute(self, attacker: Pokemon, defender: Pokemon, battle: Battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if attacker.battle_flags.has_effect("cooldown"):
            attacker.battle_flags.remove_effect("cooldown")

        if does_move_hit(attacker, defender, self, battle):
            defender.battle_flags.hit_by = self.__class__(**self._copy_init_args())
            defender.battle_flags.was_hit = True
            defender.battle_flags.times_hit += 1
            attacker.battle_flags.last_hit_move = self.__class__(**self._copy_init_args())
            attacker.battle_flags.move_failed_last_turn = False
            
            damage = self.apply_damage(attacker, defender, battle=battle)
            
            if damage == 0:
                defender.battle_flags.times_hit -= 1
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

        if self.secondary_effects:
            for effect in self.secondary_effects:
                self.apply_secondary_effects(attacker, defender, effect, battle, has_sheer_force=attacker.ability == "Sheer Force")

        return True

    def apply_damage(self, attacker: Pokemon, defender: Pokemon, battle: Battle, **kwargs):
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
    
    def check_defender_survival(self, defender: Pokemon, damage_dealt):
        if damage_dealt >= defender.stats.current_hp:
            if defender.battle_flags.enduring:
                print(f"{defender.name} endured the hit!")
                return True
            
            elif defender.ability == "Sturdy" and defender.stats.current_hp == defender.stats.max_hp:
                print(f"{defender.name} hung on with Sturdy!")
                return True

            elif defender.held_item == "Focus Sash" and defender.stats.current_hp == defender.stats.max_hp:
                print(f"{defender.name} hung on using their Focus Sash!")
                defender.held_item = None
                return True
            
        return False

    def apply_secondary_effects(self, user, target, effect, battle, has_sheer_force):
        if has_sheer_force and not effect.kwargs.get("bypass_sheer_force", False):
            return
        
        effect.apply(user, target, battle)
    
    def _copy_init_args(self):
        return {
            "name": self.name,
            "move_type": self.move_type,
            "category": self.category,
            "pp": self.max_pp,
            "crit_rate": self.crit_rate,
            "priority": self.priority,
            "target": self.target,
            "accuracy": self.accuracy,
            "base_power": self.base_power,
            "effect_overrides": self.effect_overrides,
            "makes_contact": self.makes_contact,
            "bases": self.bases
        }
    
    def copy_move(self):
        return Move(**self._copy_init_args(), pp=5)

    def __str__(self):
        return f"{self.name}, Power: {self.base_power}, Accuracy: {self.accuracy}"

class NonDamagingMove(Move):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            bases=None, effect_overrides=None):
        super().__init__(
            name,move_type, category, pp,
            priority, target, accuracy, bases)

        self.effect_overrides = effect_overrides or []

    def get_priority(self, attacker, defender, battle):
        # ! Placeholder, may or may not change during implementing abilities
        if attacker.ability == "Prankster":
            return self.priority + 1
        
        return self.priority

    def execute(self, attacker: Pokemon, defender: Pokemon, battle: Battle, **kwargs):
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
        
        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return False

        self.current_pp -= 1

        if attacker.battle_flags.has_effect("cooldown"):
            attacker.battle_flags.remove_effect("cooldown")

        if self.is_defender_protected(attacker, defender, self) and self.target != "self":
            attacker.battle_flags.move_failed_last_turn = True
            print(f"{defender.name} protected itself!")
            return False
        
        if not does_move_hit(attacker, defender, self, battle):
            attacker.battle_flags.move_failed_last_turn = True
            print("But it missed!")
            return False
        
        attacker.battle_flags.move_failed_last_turn = False
        return True
        
    def _copy_init_args(self):
        return {
            "name": self.name,
            "move_type": self.move_type,
            "category": self.category,
            "pp": self.max_pp,
            "priority": self.priority,
            "target": self.target,
            "accuracy": self.accuracy,
            "effect_overrides": self.effect_overrides,
            "bases": self.bases
        }
    
    def copy_move(self):
        return Move(**self._copy_init_args(), pp=5)

    def __str__(self):
        return f"{self.name}, Accuracy: {self.accuracy}"