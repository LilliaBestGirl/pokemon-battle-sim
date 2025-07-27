import random
from core.pokemon_components.statblock_component import StatBlock
from core.pokemon_components.status_component import StatusComponent
from core.pokemon_components.battle_flags import BattleFlags

class Pokemon:
    def __init__(
            self, name, types, ability, moves, base_stats, level=50, ivs=None,
            evs=None, nature="Hardy", battle=None, held_item=None, available_forms=None):
        
        # TODO: Get the necessary data from the PokeAPI, eventually the class will only take the pokemon's name at instantiation (ex. Pokemon("Pikachu"))
        self.name = name
        self.types = types
        self.ability = ability
        self.held_item = held_item
        self.current_form = None
        self.available_forms = available_forms or {}
        self.battle = battle

        self.stats: StatBlock = StatBlock(
            base_stats,
            level,
            evs,
            ivs,
            nature,
            self
        )
        
        self.moves = moves
        self.status: StatusComponent = StatusComponent(self)
        self.battle_flags: BattleFlags = BattleFlags(self)

    def __str__(self):
        return f"{self.name} ({"/".join(self.types)})"

    def is_fainted(self):
        return self.stats.current_hp <= 0
    
    def is_grounded(self):
        return "Flying" not in self.types or self.ability == "Levitate"
    
    # TODO: Currently computer choice, should be user input eventually
    def choose_move(self):
        chosen_move = random.choice(self.moves)
        if "protection" not in chosen_move.effect_overrides:
            self.protect_counter = 0
        return chosen_move
    
    def take_damage(self, amount):
        self.stats.current_hp = max(0, self.stats.current_hp - amount)
        print(f"{self.name} took {amount} damage! (HP: {self.stats.current_hp}/{self.stats.max_hp})")

    def can_move(self):
        if not self.battle_flags.can_act():
            return False
        if not self.status.can_act():
            return False
        return True