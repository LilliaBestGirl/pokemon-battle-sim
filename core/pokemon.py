import random
from core.pokemon_components.statblock_component import StatBlock
from core.pokemon_components.status_component import StatusComponent
from core.pokemon_components.battle_flags import BattleFlags
from moves.damaging import RecoilMove

class Pokemon:
    def __init__(
            self, name, types, gender, ability, moves, base_stats, friendship=255, level=50, ivs=None,
            evs=None, nature="Hardy", battle=None, held_item=None, available_forms=None):
        
        # TODO: Get the necessary data from the PokeAPI, eventually the class will only take the pokemon's name at instantiation (ex. Pokemon("Pikachu"))
        self.name = name
        self.types = types
        self.gender = gender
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
            friendship,
            self
        )
        
        self.moves = moves
        self.status: StatusComponent = StatusComponent(self)
        self.battle_flags: BattleFlags = BattleFlags(self)

        self.original_state = None

    def __str__(self):
        return f"{self.name} ({"/".join(self.types)})"

    def is_fainted(self):
        return self.stats.current_hp <= 0
    
    def is_grounded(self):
        if self.battle_flags.grounded:
            return True
        
        if self.battle.field_flags.gravity:
            return True

        if "Flying" in self.types or self.ability == "Levitate":
            return False
        
        return True
    
    # TODO: Currently computer choice, should be user input eventually
    def choose_move(self):
        struggle = RecoilMove(
                name="Struggle",
                move_type="Normal",
                category="Physical",
                pp=1,
                base_power=50,
                accuracy=1000,
                makes_contact=True,
                recoil_fraction=0.25
            )
                
        if self.battle_flags.locked_move:
            locked_move = self.battle_flags.locked_move if self.battle_flags.can_use_move(self.battle_flags.locked_move) else None
            if locked_move:
                print(f"{self.name} is locked into {locked_move.name}")
                return locked_move
            else:
                print(f"{self.name} is forced to {struggle.name}")
                return struggle
        
        move_pool = [move for move in self.moves if self.battle_flags.can_use_move(move)]

        if not move_pool:
            chosen_move = struggle
        else:
            chosen_move = random.choice(move_pool)

        if "protection" not in chosen_move.effect_overrides:
            self.protect_counter = 0

        return chosen_move
    
    def force_move(self, move_copy):
        for move in self.moves:
            if move.name == move_copy.name:
                return move
        return None
    
    def take_damage(self, amount):
        self.stats.current_hp = max(0, self.stats.current_hp - amount)
        print(f"{self.name} took {amount} damage! (HP: {self.stats.current_hp}/{self.stats.max_hp})")

        if self.battle_flags.bide:
            self.battle_flags.damage_stored += amount
            print(f"Current stored damage: {self.battle_flags.damage_stored}")

    def can_move(self):
        if not self.battle_flags.can_act():
            return False
        if not self.status.can_act():
            return False
        return True