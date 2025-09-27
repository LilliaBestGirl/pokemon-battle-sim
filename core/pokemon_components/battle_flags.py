from __future__ import annotations
from typing import TYPE_CHECKING, List, Dict, Tuple
from random import random
from core.effects import apply_status
from core.status import Sleep
from utils.rules import GRAVITY_DISABLED

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import Move
    from battle import Battle

class BattleFlags:
    def __init__(self, owner: Pokemon):
        self.owner = owner
        self.original_types = owner.types[:]
        self.original_moves = owner.moves[:]
        self.just_switched_in = True
        self.roosting = False
        self.ate_a_berry = False
        self.consumed_or_lost_item = False

        self.was_hit = False
        self.times_hit = 0
        self.damage_taken: int = 0
        self.hit_by: Move = None
        self.stats_raised = False
        self.stats_dropped = False

        self.effects = {}

        self.bide = False
        self.bide_counter = 0
        self.damage_stored: int = 0

        self.disabled_moves: List[Dict] = []
        self.substitute: Tuple[int, int] | None = None # Substitute: (Current HP, Max HP)
        self.stockpile = 0
        self.uproar = False
        self.ingrained = False
        self.enduring = False
        self.snatch_prepared = False
        self.imprison = False

        self.miracle_eye = False
        self.destiny_bond = False
        self.infatuated = False
        self.move_failed_last_turn = False
        self.protected = False
        self.protect_counter = 0
        self.active_protect_move = None

        self.last_used_move = None
        self.locked_move = None
        self.locked_counter = 0
        self.tormented = False
        self.embargo = False
        self.gastro_acid = False
        self.cannot_switch = False
        self.flinched = False

        self.is_charging = False
        self.needs_recharge = False
        self.focused = False
        self.heating_up = False
        self.shell_trap = False
        self.shell_trap_triggered = False

        self.semi_invulnerable = None
        self.sky_drop_suppressed = False

        self.timed_flags: Dict[str, Dict[str, bool | int]] = {
            "taunted": {"active": False, "counter": 0}, # Counter starts at 3
            "encored": {"active": False, "counter": 0}, # Counter starts at 3
            "perish_song": {"active": False, "counter": 0}, # Counter starts at 3
            "confused": {"active": False, "counter": 0}, # Counter depends on RNG
            "heal_block": {"active": False, "counter": 0}, # Counter starts at 5
            "bound": {"active": False, "counter": 0}, # Counter depends on RNG
            "magnet_rise": {"active": False, "counter": 0}, # Counter starts at 5
            "telekinesis": {"active": False, "counter": 0}, # Counter starts at 3
            "sure_shot": {"active": False, "counter": 0}, # Counter starts at 2
            "throat_chop": {"active": False, "counter": 0}, # Counter starts at 3
        }
        self.bound_source: Move | None = None

        self.drowsy = False
        self.drowsy_counter = 0

        self.rollout_state = {
            "active": False,
            "counter": 0,
            "current_power": 30,
            "defense_curl": False
        }

    def add_effect(self, effect, data=None):
        self.effects[effect] = data or {}

    def has_effect(self, name):
        return name in self.effects

    def remove_effect(self, effect):
        self.effects.pop(effect, None)

    def on_turn_end(self):
        if self.just_switched_in:
            self.just_switched_in = False

        self.owner.stats.current_weight = self.owner.stats.original_weight

        self.owner.types = self.original_types

        self.was_hit = False

        self.protected = False
        self.active_protect_move = None

        self.stats_raised = False
        self.stats_dropped = False

        self.disabled_moves_tick()

        self.remove_effect("powder")

        for flag, data in self.timed_flags.items():
            if data["active"]:
                data["counter"] -= 1
                if data["counter"] <= 0:
                    data["active"] = False
                    # ! Placeholder, implement in BattleLogger class
                    print(f"{self.owner.name} is no longer affected by {flag.replace('_', ' ').title()}!")
                    if flag == "encored":
                        self.locked_move = None

        if self.has_effect("octolock"):
            self.owner.stats.modify_stat("defense", -1)
            self.owner.stats.modify_stat("sp-defense", -1)

        if self.has_effect("ingrain"):
            heal = self.owner.stats.max_hp // 8
            self.owner.stats.current_hp = min(self.owner.stats.max_hp, self.owner.stats.current_hp + heal)
            print(f"{self.owner.name} was healed by Ingrain!")

        if self.timed_flags["bound"]["active"]:
            self.owner.take_damage(10) # ! 10 is a placeholder, calculate damage based on the binding move
            print(f"{self.owner.name} was hurt by {self.owner.battle_flags.bound_source.name}")

            if self.timed_flags["bide"]["active"]:
                self.damage_stored += 10

        if self.drowsy:
            if self.owner.battle.terrain_manager.terrain and self.owner.battle.terrain_manager.terrain.name == "Electric Terrain":
                self.drowsy = False
                self.drowsy_counter = 0
            else: 
                self.drowsy_counter -= 1
                if self.drowsy_counter <= 0:
                    apply_status(self.owner, self.owner, Sleep)
                    self.drowsy = False

        if self.has_effect("curse"):
            max_hp = self.owner.stats.max_hp
            damage = max_hp // 4
            self.owner.take_damage(damage)
            if self.timed_flags["bide"]["active"]:
                self.damage_stored += damage

        if self.has_effect("salt_cure"):
            if any(t in ["Water", "Steel"] for t in self.owner.types):
                damage = self.owner.stats.max_hp // 4
            else:
                damage = self.owner.stats.max_hp // 8

            print(f"{self.owner.name} was hurt by Salt Cure!")
            self.owner.take_damage(damage)

            if self.bide:
                self.damage_stored += damage

        if self.has_effect("nightmare"):
            damage = self.owner.stats.max_hp // 4
            if isinstance(self.owner.status.status, Sleep):
                print(f"{self.owner.name} was hurt by Nightmare!")
                self.owner.take_damage(damage)
                
                if self.bide:
                    self.damage_stored += damage
            else:
                self.remove_effect("nightmare")


        if self.has_effect("leech_seed"):
            self.owner.status.handle_leech_seed()

        if self.has_effect("infatuated") and self.effects["infatuated"]["source"].is_fainted():
            self.remove_effect("infatuated")
            print(f"{self.owner.name} is no longer infatuated!")

        if self.has_effect("syrup_bomb"):
            self.owner.stats.modify_stat("speed", -1)
            self.effects["syrup_bomb"]["counter"] -= 1
            if self.effects["syrup_bomb"]["counter"] <= 0:
                self.remove_effect("syrup_bomb")
                print(f"{self.owner.name} is no longer affected by Syrup Bomb!")

    def on_switch_out(self):
        self.just_switched_in = True
        self.destiny_bond = False
        self.protected = False
        self.protect_counter = 0
        self.active_protect_move = None
        self.needs_recharge = False
        self.flinched = False
        self.tormented = False
        self.embargo = False
        self.gastro_acid = False
        self.identified = False

        self.times_hit = 0

        if self.has_effect("transformed"):
            self.owner.restore_original_state()

        self.effects.clear()

        self.owner.types = self.original_types
        self.owner.stats.current_weight = self.owner.stats.original_weight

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
        if self.needs_recharge:
            print(f"{self.owner.name} is recharging!")
            self.needs_recharge = False
            return False
        
        if self.flinched:
            self.move_failed_last_turn = True
            print(f"{self.owner.name} flinched and couldn't move!")
            self.flinched = False
            return False
        
        if self.has_effect("infatuated"):
            chance = random()
            print(chance)
            if chance <= 0.5:
                print(f"{self.owner.name} is infatuated!")
                return False
        
        if self.has_effect("glaive-rush"):
            self.remove_effect("glaive-rush")
        return True
    
    def disable_move(self, move):
        self.disabled_moves.append({
            "move": move.name,
            "counter": 4
        })

    def is_move_disabled(self, move):
        return any(entry["move"] == move.name for entry in self.disabled_moves)
    
    def can_use_move(self, move):
        if move.sealed:
            print("Sealed by Imprison")
            return False

        if self.is_move_disabled(move):
            print("Disabled")
            return False
        
        if move.name == "Belch" and not self.ate_a_berry:
            print("Belch")
            return False

        if self.timed_flags["taunted"]["active"] and move.category == "Status":
            print("Taunt")
            return False
        
        if self.owner.battle.field_flags.gravity and move.name in GRAVITY_DISABLED:
            print("Gravity disabled")
            return False

        if self.tormented and self.last_used_move.name == move.name:
            print("Tormented")
            return False

        if self.locked_move is not None and move.name != self.locked_move.name:
            print("Locked")
            return False
        
        if move.current_pp <= 0:
            print("No PP")
            return False
        
        if self.has_effect("cooldown") and move.name == self.effects["cooldown"]["move"]:
            print("This move cannot be used twice in a row!")
            return False

        return True

    def disabled_moves_tick(self):
        for move in self.disabled_moves:
            move["counter"] -= 1
            if move["counter"] <= 0:
                self.disabled_moves.remove(move)
                print(f"{self.owner.name}'s {move['move'].name} is no longer disabled!")

    def force_ground(self):
        self.add_effect("grounded")

        if self.semi_invulnerable in ["Fly", "Bounce"]:
            self.semi_invulnerable = None
            self.locked_move = None

    def build_baton_pass_payload(self):
        tf = self.timed_flags

        return {
            "stat_changes": self.owner.stats.stat_changes.copy(),
            "crit_stage": self.owner.stats.crit_stage,
            "locked_on": self.timed_flags["sure_shot"],
            "confused": tf["confused"].copy(),
            "substitute": self.substitute,
            "cannot_switch": self.cannot_switch,
            "aqua_ring": self.has_effect("aqua_ring"),
            "ingrain": self.ingrained,
            "curse": self.has_effect("curse"),
            "embargo": self.embargo,
            "seeded": self.has_effect("seeded"),
            "gastro_acid": self.gastro_acid,
            "heal_block": tf["heal_block"].copy(),
            "magnet_rise": tf["magnet_rise"].copy(),
            "telekinesis": tf["telekinesis"].copy(),
            "perish_song": tf["perish_song"].copy(),
            "power_trick": self.has_effect("power_trick")
        }
    
    def receive_baton_pass_payload(self, recipient: Pokemon, payload: Dict, battle: Battle):
        recipient.stats.stat_changes = payload["stat_changes"]
        recipient.stats.crit_stage = payload["crit_stage"]

        self.substitute = payload["substitute"]
        self.ingrained = payload["ingrain"]
        self.embargo = payload["embargo"]

        effects = ["cursed", "aqua_ring", "seeded"]

        for effect in effects:
            if payload[effect]:
                self.add_effect(effect)

        for k in ("confused", "heal_block", "magnet_rise", "telekinesis", "perish_song"):
            self.timed_flags[k] = payload[k]

        if payload["power_trick"]:
            self.add_effect("power_trick")

        self.timed_flags["sure_shot"]["active"] = payload["locked_on"]["active"]
        self.timed_flags["sure_shot"]["counter"] = payload["locked_on"]["counter"]

        self.gastro_acid = payload["gastro_acid"] # TODO: Change to conditional to check if ability can be suppressed

        self.cannot_switch = payload["cannot_switch"]