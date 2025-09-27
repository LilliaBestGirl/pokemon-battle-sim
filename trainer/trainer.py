from random import choice

class Trainer:
    def __init__(self, name, team=None):
        self.name = name
        self.team = team or []
        self.active_index = 0
        self.active_pokemon = None
        self.faint_count = 0

    def _get_available_indices(self):
        available = [i for i, p in enumerate(self.team) if i != self.active_index and not p.is_fainted()]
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