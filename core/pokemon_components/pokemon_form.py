class PokemonForm:
    def __init__(self, name, base_stats, types, ability, sprite=None):
        self.name = name
        self.base_stats = base_stats
        self.types = types
        self.ability = ability
        self.sprite = sprite