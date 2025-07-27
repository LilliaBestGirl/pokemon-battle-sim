from __future__ import annotations
from typing import TYPE_CHECKING, Dict, Tuple
from random import random
from core.status import Sleep

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move

class BattleFlags:
    def __init__(self, owner: Pokemon):
        self.owner = owner
        self.just_switched_in = False
        self.damage_taken = 0
        self.ate_a_berry = False
        self.consumed_or_lost_item = False

        self.substitute: Tuple[int, int] | None = None # Substitute: (Current HP, Max HP)
        self.stockpile = 0
        self.rooted = False
        self.ingrained = False
        self.enduring = False
        self.snatch_prepared = False

        self.destiny_bond = False
        self.locked_on = False
        self.protected = False
        self.protect_counter = 0
        self.active_protect_move = None

        self.last_used_move = None
        self.locked_move = None
        self.cannot_switch = False
        self.flinched = False

        self.is_charging = False
        self.needs_recharge = False
        self.focused = False
        self.heating_up = False
        self.shell_trap = False

        self.semi_invulnerable = None
        self.sky_drop_suppressed = False

        self.timed_flags: Dict[str, Dict[str, bool | int]] = {
            "drowsy": {"active": False, "counter": 0}, # Counter starts at 2
            "taunted": {"active": False, "counter": 0}, # Counter starts at 3
            "encored": {"active": False, "counter": 0}, # Counter starts at 3
            "perish_song": {"active": False, "counter": 0}, # Counter starts at 3
            "confused": {"active": False, "counter": 0}, # Counter depends on RNG
            "heal_block": {"active": False, "counter": 0}, # Counter starts at 5
            "bound": {"active": False, "counter": 0}, # Counter depends on RNG
        }
        self.bound_source: Move | None = None

        self.cursed: bool = False
        self.salt_cure: bool = False
        self.nightmare: bool = False

        self.seeded: bool = False

    def on_turn_end(self):
        self.protected = False

        for flag, data in self.timed_flags.items():
            if data["active"]:
                data["counter"] -= 1
                if data["counter"] <= 0:
                    data["active"] = False
                    # ! Placeholder, implement in BattleLogger class
                    print(f"{self.owner.name} is no longer affected by {flag.replace('_', ' ').title()}!")

        if self.ingrained:
            heal = self.owner.stats.max_hp // 8
            self.owner.stats.current_hp = min(self.owner.stats.max_hp, self.owner.stats.current_hp + heal)
            print(f"{self.owner.name} was healed by Ingrain!")

        if self.timed_flags["bound"]["active"]:
            self.owner.take_damage(10) # ! 10 is a placeholder, calculate damage based on the binding move
            print(f"{self.owner.name} was hurt by {self.owner.battle_flags.bound_source.name}")

        if self.timed_flags["drowsy"]["counter"] <= 0:
            self.owner.status.apply_status(Sleep())

        if self.cursed:
            max_hp = self.owner.stats.max_hp
            self.owner.take_damage(max_hp // 4)

        if self.salt_cure:
            if any(t in ["Water", "Steel"] for t in self.owner.types):
                damage = self.owner.stats.max_hp // 4
            else:
                damage = self.owner.stats.max_hp // 8

            print(f"{self.owner.name} was hurt by Salt Cure!")
            self.owner.take_damage(damage)

        if self.nightmare:
            damage = self.owner.stats.max_hp // 4
            print(f"{self.owner.name} was hurt by Nightmare!")
            self.owner.take_damage(damage)

        if self.seeded:
            damage = self.owner.stats.max_hp // 8
            print(f"{self.owner.name}'s strength was sapped by Seed!")
            self.owner.take_damage(damage)

    def on_switch_out(self):
        self.destiny_bond = False
        self.protected = False
        self.protect_counter = 0
        self.active_protect_move = None
        self.needs_recharge = False
        self.flinched = False
        self.cursed = False
        self.salt_cure = False
        self.seeded = False

        for flag in self.timed_flags:
            self.timed_flags[flag]["active"] = False
            self.timed_flags[flag]["counter"] = 0

    def use_protection_move(self, move):
        success_chance = 1 / (2 ** self.protect_counter)

        if random() <= success_chance:
            self.protected = True
            self.active_protect_move = move
            self.protect_counter += 1
            print(f"{self.owner.name} protected itself!")
        else:
            self.is_protected = False
            print("But it failed!")

    def can_act(self):
        if self.battle_flags.needs_recharge:
            print(f"{self.owner.name} is recharging!")
            self.needs_recharge = False
            return False
        
        if self.flinched:
            print(f"{self.owner.name} flinched and couldn't move!")
            self.flinched = False
            return False
        
        return True