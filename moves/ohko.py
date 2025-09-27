from random import randint
from utils.data import TYPE_EFFECTIVENESS
from moves.base import Move, DamagingMove

# * Sheer Cold, Guillotine
class OHKOMove(DamagingMove):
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
        if attacker.battle_flags.destiny_bond:
            attacker.battle_flags.destiny_bond = False

        battle.turn_manager.last_move = self.copy_move(**self._copy_init_args)
        battle.turn_manager.last_used_move[attacker] = self.copy_move(**self._copy_init_args)

        if attacker.stats.level < defender.stats.level:
            print("But it failed!")
            return

        if self.name == "Sheer Cold" and "Ice" in defender.types:
            print("But it failed!")
            return
        
        for defender_type in defender.types:
            if TYPE_EFFECTIVENESS.get(self.type, {}).get(defender_type, 1.0) == 0.0:
                print("But it failed!")
                return

        chance_to_hit = (attacker.stats.level - defender.stats.level) + 30
        chance_to_hit = max(min(chance_to_hit, 100), 0)

        if defender.battle_flags.timed_flags["telekinesis"]["active"] or defender.battle_flags.timed_flags["sure_shot"]["active"]:
            chance_to_hit = 100

        roll = randint(1, 100)
        if roll <= chance_to_hit:
            defender.take_damage(defender.max_hp + 100)
            print("It's a 1-hit KO!")
        else:
            print(f"{attacker.name} missed!")