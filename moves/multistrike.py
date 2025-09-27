from random import random
from .base import Move, DamagingMove
from core.damage import does_move_hit

# * Tail Slap, Bullet Seed, Rock Blast
class RandomMultistrikeMove(DamagingMove):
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
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        if does_move_hit(attacker, defender, self, battle):
            times_hit = 0

            for _ in range(self.get_hit_count(attacker)):
                times_hit += 1
                defender.battle_flags.times_hit += 1
                self.apply_damage(attacker, defender, battle)

                if defender.is_fainted():
                    break

            print(f"Hit {times_hit} {"times" if times_hit > 1 else "time"}!")
            return True
        else:
            print("But it missed!")
            return False

    def get_hit_count(self, attacker):
        roll = random()
        if roll < 0.35:
            return 2
        elif roll < 0.70:
            return 3
        elif roll < 0.85:
            return 4
        else:
            return 5
        
# * Double Hit, Surging Strikes
class FixedMultistrikeMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            max_hits=2):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)

    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        if does_move_hit(attacker, defender, self, battle):
            times_hit = 0

            for _ in range(self.max_hits):
                times_hit += 1
                defender.battle_flags.times_hit += 1
                self.apply_damage(attacker, defender, battle)

                if defender.is_fainted():
                    break

            print(f"Hit {times_hit} times!")
        else:
            print("But it missed!")

# * Triple Kick and Triple Axel
class SequentialMultistrikeMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False,
            max_hits=3, additional_base_power=0):
        super().__init__(
            name, move_type, category, pp, 
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
        self.additional_base_power = additional_base_power
        self.max_hits = max_hits

    def execute(self, attacker, defender, battle, **kwargs):
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        current_power = 0
        
        for i in range(self.max_hits):
            if does_move_hit(attacker, defender, self, battle):
                current_power = (i + 1) * self.base_power
                self.apply_damage(attacker, defender, battle, current_power=current_power)
                defender.battle_flags.times_hit += 1
            else:
                break
  
class PopulationBomb(DamagingMove):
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
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        for _ in range(10):
            if does_move_hit(attacker, defender, self, battle):
                self.apply_damage(attacker, defender, battle)
                defender.battle_flags.times_hit += 1

                if defender.is_fainted():
                    break
            else:
                print("The attack missed!")
                break

class BeatUp(DamagingMove):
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
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.__class__(**self._copy_init_args())
        attacker.battle_flags.last_used_move = self.__class__(**self._copy_init_args())

        if self.current_pp == 0:
            print(f"{self.name} has no PP left!")
            return

        self.current_pp -= 1

        team = battle.get_team(attacker)
        print(team) # DEBUG: remove once done

        for member in team:
            if member is attacker:
                continue
            if member.current_hp == 0 and member.status_condition is not None:
                continue

            base_power = (member.stats.base_stats["atk"] // 10) + 5
            self.apply_damage(attacker, defender, battle=battle, current_power=base_power)
            defender.battle_flags.times_hit += 1

            if defender.is_fainted():
                break