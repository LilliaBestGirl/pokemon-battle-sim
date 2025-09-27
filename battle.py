import random, time
from core.pokemon import Pokemon
from trainer.trainer import Trainer
from core.battle_components.weather_manager import WeatherManager
from core.battle_components.terrain_manager import TerrainManager
from core.battle_components.hazard_manager import HazardManager
from core.battle_components.screen_manager import ScreenManager
from core.battle_components.turn_manager import TurnManager
from core.battle_components.field_flags import FieldFlags

class Battle:
    def __init__(self, trainer1: Trainer, trainer2: Trainer):
        self.trainer1 = trainer1
        self.trainer2 = trainer2
        self.turn_count = 0

        self.weather_manager = WeatherManager()
        self.terrain_manager = TerrainManager()
        self.hazard_manager = HazardManager(trainer1, trainer2, self)
        self.screen_manager = ScreenManager(trainer1, trainer2, self)
        self.field_flags = FieldFlags(trainer1, trainer2, self)

        self.turn_manager = TurnManager(self, trainer1, trainer2)

        self.teams = {
            self.trainer1: self.trainer1.team,
            self.trainer2: self.trainer2.team
        }
        self.winner = None

        self._register_team()

    def _register_team(self):
        for trainer in [self.trainer1, self.trainer2]:
            for pokemon in trainer.team:
                pokemon.battle = self

    def start(self):
        print("A battle begins!")

        self.trainer1.active_pokemon = self.trainer1.team[0]
        self.trainer2.active_pokemon = self.trainer2.team[0]
        print(f"{self.trainer1.name} sent out {self.trainer1.active_pokemon.name}!")
        print(f"{self.trainer2.name} sent out {self.trainer2.active_pokemon.name}!")

        while not self.is_over():
            self.turn_count += 1
            print(f"\n==Turn {self.turn_count}==\n")

            time.sleep(0.5)

            self.turn_manager.perform_turn()

        print(f"{self.winner.name} won the battle!")

    def is_over(self):
        if self.check_all_fainted(self.trainer1):
            self.winner = self.trainer2
            return True
        elif self.check_all_fainted(self.trainer2):
            self.winner = self.trainer1
            return True
        return False
    
    def check_all_fainted(self, trainer):
        return all(p.is_fainted() for p in trainer.team)

    def get_current_environment(self):
        if self.terrain_manager.terrain:
            return self.terrain_manager.terrain.environment
        
        return self.field_flags.environment

    def get_all_active_pokemon(self):
        return [self.trainer1.active_pokemon, self.trainer2.active_pokemon]

    def get_opposing_trainer(self, pokemon: Pokemon):
        if pokemon in self.trainer1.team:
            return self.trainer2
        elif pokemon in self.trainer2.team:
            return self.trainer1
        raise ValueError("Attacker not found on either team.")

    def get_trainer_of(self, pokemon: Pokemon):
        if pokemon in self.trainer1.team:
            return self.trainer1
        elif pokemon in self.trainer2.team:
            return self.trainer2
        raise ValueError("Attacker not found on either team.")
    
    def get_team(self, pokemon):
        for trainer, team in self.teams.items():
            if pokemon in team:
                return trainer, team