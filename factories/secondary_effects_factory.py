from core.secondary_effect import SecondaryEffect

def create_secondary_effect(raw_data):
    effects = {}

    for move, params in raw_data.items():
        chance = params["chance"]
        effect_func = params["effect_func"]
        
        kwargs = {k: v for k, v in params.items() if k not in ["chance", "effect_func"]}

        target = kwargs.pop("target", "opponent")
        effect_type = kwargs.pop("effect_type", "status")

        effects[move] = SecondaryEffect(chance, effect_func, target, effect_type, **kwargs)

    return effects