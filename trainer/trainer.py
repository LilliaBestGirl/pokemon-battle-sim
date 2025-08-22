from random import choice

class Trainer:
    def __init__(self, name, team):
        self.name = name
        self.team = team if team is not None else []
        self.active_index = 0
        self.active_pokemon = self.team[self.active_index]

    def _get_available_indices(self):
        available = [i for i, p in enumerate(self.team) if i != self.active_index and not p.is_fainted()]
        print(available)
        return available
    
    def _set_active_pokemon(self, index):
        self.active_index = index
        self.active_pokemon = self.team[index]

    def choose_first_pokemon(self):
        raise NotImplementedError("Function will be implemented by its subclasses")
    
    def choose_action(self):
        raise NotImplementedError("Function will be implemented by its subclasses")

    def switch_pokemon(self):
        raise NotImplementedError("Function will be implemented by its subclasses")

    def __str__(self):
        return f"Pokemon Trainer {self.name}"