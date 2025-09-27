from random import randint, choice

class SecondaryEffect:
    def __init__(self, chance, effect_func, target='opponent', effect_type="status", **kwargs):
        self.chance = chance
        self.effect_func = effect_func
        self.target = target
        self.effect_type = effect_type
        self.kwargs = kwargs or {}

    def _get_effective_chance(self, user):
        chance = self.chance
        # Modify chance based on user's ability (e.g., Serene Grace)
        if hasattr(user, 'ability') and user.ability == 'Serene Grace':
            chance = min(100, chance * 2)
        return chance

    def apply(self, user, target, battle):
        effective_chance = self._get_effective_chance(user)

        if randint(1, 100) <= effective_chance:
            if self.effect_type == "status":
                self._apply_status(user, target)
            elif self.effect_type == "stat":
                self._apply_stat(user, target)
            elif self.effect_type == "hazard":
                self._set_hazard(target, battle)

    def _apply_status(self, user, target):
        effect_kwargs = dict(self.kwargs)

        status = effect_kwargs.pop("status", None)

        if isinstance(status, list):
            chosen = choice(status)
            chosen_status = chosen["status"]
            chosen_func = chosen["effect_func"]
            chosen_func(user, target, status=chosen_status)

        else:
            self.effect_func(user, target, status=status)

    def _apply_stat(self, user, target):
        effect_kwargs = dict(self.kwargs)

        stat_changes = effect_kwargs.pop("stat_changes", [])
        if self.target == "opponent":
            self.effect_func(target, stat_changes)
        elif self.target == "user":
            self.effect_func(user, stat_changes)

    def _set_hazard(self, target, battle):
        effect_kwargs = dict(self.kwargs)

        hazard = effect_kwargs.pop("hazard", None)

        if not hazard:
            return

        self.effect_func(target, hazard, battle)

    def __str__(self):
        return f"Chance: {self.chance}% - Secondary Effect: {self.effect_func.__name__} - Target: {self.target} - Effect Type: {self.effect_type} - Target: {self.target} - Kwargs: {self.kwargs}"