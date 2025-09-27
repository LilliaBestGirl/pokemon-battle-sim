from .base import DamagingMove, NonDamagingMove
from core.effects import boost_or_drop_stat
from utils.decorators import register_move

@register_move("rapid-spin")
class RapidSpin(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target, accuracy,
            bases, base_power, effect_overrides,
            makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        trainer = battle.get_trainer_of(attacker)

        if battle.hazard_manager.hazards[trainer]:
            battle.hazard_manager.remove_hazards(trainer)

        if attacker.battle_flags.timed_flags["bound"]["active"]:
            attacker.battle_flags.timed_flags["bound"]["active"] = False
            attacker.battle_flags.timed_flags["bound"]["counter"] = 0
            attacker.battle_flags.cannot_switch = False
            attacker.battle_flags.bound_source = None

        attacker.battle_flags.seeded = False

        attacker.stats.modify_stat("speed", 1)

@register_move("mortal-spin")
class MortalSpin(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target, accuracy,
            bases, base_power, effect_overrides,
            makes_contact)
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return

        trainer = battle.get_trainer_of(attacker)

        if battle.hazard_manager.hazards[trainer]:
            battle.hazard_manager.remove_hazards(trainer)

        if attacker.battle_flags.timed_flags["bound"]["active"]:
            attacker.battle_flags.timed_flags["bound"]["active"] = False
            attacker.battle_flags.timed_flags["bound"]["counter"] = 0
            attacker.battle_flags.cannot_switch = False
            attacker.battle_flags.bound_source = None

        attacker.battle_flags.seeded = False

@register_move("defog")
class Defog(NonDamagingMove):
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

        boost_or_drop_stat(defender, {"evasion": -1})

        attacker_trainer = battle.get_trainer_of(attacker)
        defender_trainer = battle.get_trainer_of(defender)

        # * Terminate terrain
        battle.terrain_manager.remove_terrain()

        # * Remove all hazards on the field
        if battle.hazards[attacker_trainer]:
            battle.hazard_manager.remove_hazards(attacker_trainer, remove_all=True)

        # * Remove all screens on the field except Lucky Chant
        for trainer in [attacker_trainer, defender_trainer]:
            active_screens = battle.screen_manager.screens[trainer]
            screens_to_remove = [screen for screen in active_screens if screen != "Lucky Chant"]

            for screen in screens_to_remove:
                del active_screens[screen]
                print(f"{screen} was removed from the field!")

@register_move("tidy-up")
class TidyUp(NonDamagingMove):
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

        attacker_trainer = battle.get_trainer_of(attacker)

        # * Remove all hazards on the field
        if battle.hazards[attacker_trainer]:
            battle.hazard_manager.remove_hazards(attacker_trainer, remove_all=True)

        attacker.battle_flags.substitute = None
        defender.battle_flags.substitute = None
        print("All substitutes were removed!")