from random import randint, choice

class SecondaryEffect:
    def __init__(self, chance, effect_func, target='opponent', effect_type="status", **kwargs):
        self.chance = chance
        self.effect_func = effect_func
        self.target = target
        self.effect_type = effect_type
        self.kwargs = kwargs or {}

    def get_effective_chance(self, user):
        chance = self.chance
        # Modify chance based on user's ability (e.g., Serene Grace)
        if hasattr(user, 'ability') and user.ability == 'Serene Grace':
            chance = min(100, chance * 2)
        return chance

    def apply(self, user, target):
        effective_chance = self.get_effective_chance(user)

        if randint(1, 100) <= effective_chance:
            if self.effect_type == "status":
                effect_kwargs = dict(self.kwargs)

                if isinstance(effect_kwargs.get("status"), list):
                    effect_kwargs["status"] = choice(effect_kwargs["status"])

                self.effect_func(user, target, **effect_kwargs)
            elif self.effect_type == "stat":
                if self.target == "opponent":
                    self.effect_func(target, **self.kwargs)
                elif self.target == "self":
                    self.effect_func(user, **self.kwargs)

    def __str__(self):
        return f"Chance: {self.chance}% - Secondary Effect: {self.effect_func.__name__} - Target: {self.target} - Effect Type: {self.effect_type} - Target: {self.target} - Kwargs: {self.kwargs}"