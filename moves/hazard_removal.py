from .base import DamagingMove, NonDamagingMove
from core.effects import boost_or_drop_stat

class RapidSpin(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None, makes_contact=True,
            bases=None, secondary_effects=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
        self.secondary_effects = secondary_effects
        
    def execute(self, attacker, defender, battle, **kwargs):
        super().execute(attacker, defender, battle, **kwargs)
        trainer = battle.get_trainer_of(attacker)

        if battle.hazard_manager.hazards[trainer]:
            battle.hazard_manager.remove_hazards(trainer)

        if attacker.battle_flags.timed_flags["bound"]["active"]:
            attacker.battle_flags.timed_flags["bound"]["active"] = False
            attacker.battle_flags.timed_flags["bound"]["counter"] = 0
            attacker.battle_flags.cannot_switch = False
            attacker.battle_flags.bound_source = None

        attacker.battle_flags.seeded = False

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
        boost_or_drop_stat(defender, "evasion", -1)

        # * Terminate terrain
        battle.terrain_manager.remove_terrain()

        # * Remove all hazards on the field
        if battle.hazards[attacker.trainer]:
            battle.hazard_manager.remove_hazards(attacker.trainer, remove_all=True)

        # * Remove all screens on the field except Lucky Chant
        for trainer in [attacker.trainer, defender.trainer]:
            active_screens = battle.screen_manager.screens[trainer]
            screens_to_remove = [screen for screen in active_screens if screen != "Lucky Chant"]

            for screen in screens_to_remove:
                del active_screens[screen]
                print(f"{screen} was removed from the field!")