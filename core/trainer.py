import random

class Trainer:
    def __init__(self, name, team):
        self.name = name
        self.team = team if team is not None else []
        self.active_index = 0
        self.active_pokemon = self.team[self.active_index]

    def choose_pokemon(self):
        for i, p in enumerate(self.team):
            if p.current_hp > 0:
                self.active_index = i
                self.active_pokemon = p
                print(f'{self.name} sent out {self.active_pokemon.name}.')
                return self.active_pokemon
        
        print(f'{self.name} cannot choose a fainted Pokemon.')
        return None

    def switch_pokemon(self, new_index=None):
        available = [i for i, p in enumerate(self.team) if p.stats.current_hp > 0 and p is not self.active_pokemon]

        if not available:
            print(f'{self.name} has no available Pokémon to switch into.')
            return False

        if new_index is not None and new_index in available:
            self.active_pokemon = self.team[new_index]
            print(f'{self.name} switched to {self.active_pokemon.name}.')
            return True

        if available:
            new_index = random.choice(available)
            self.active_pokemon = self.team[new_index]
            print(f'{self.name} switched to {self.active_pokemon.name}.')
            return True

        return False

    def __str__(self):
        return f"Pokemon Trainer {self.name}"