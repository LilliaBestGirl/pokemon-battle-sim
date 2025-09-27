from core.secondary_effect import SecondaryEffect
from core.effects import apply_status, apply_drowsy, boost_or_drop_stat, cause_flinch
from core.status import Burn, Paralysis, Freeze, Poison

def create_secondary_effect(raw_data):
    from utils.rules import SECONDARY_EFFECTS_BUILD_MAP

    if raw_data["name"] == "Tri Attack":
        return [SecondaryEffect(
            chance=raw_data["chance"],
            effect_func=apply_status,
            target="opponent",
            effect_type="status",
            status=[
                {
                    "status": Burn(),
                    "effect_func": apply_status
                },
                {
                    "status": Paralysis(),
                    "effect_func": apply_status
                },
                {
                    "status": Freeze(),
                    "effect_func": apply_status
                }
            ]
        )]
    
    if raw_data["name"] == "Dire Claw":
        return [SecondaryEffect(
            chance=30,
            effect_func=apply_status,
            target="opponent",
            effect_type="status",
            status=[
                {
                    "status": Poison(),
                    "effect_func": apply_status
                },
                {
                    "status": Paralysis(),
                    "effect_func": apply_status
                },
                {
                    "status": "drowsy",
                    "effect_func": apply_drowsy
                }
            ]
        )]
    
    if raw_data["name"] == "Triple Arrows":
        return [
            SecondaryEffect(
                chance=30,
                effect_func=cause_flinch,
                target="opponent",
                effect_type="status",
                status="flinch"
            ),
            SecondaryEffect(
                chance=30,
                effect_func=boost_or_drop_stat,
                target="opponent",
                effect_type="stat",
                stat_changes={"defense": -1}
            )
        ]

    meta_category = raw_data["meta_category"]

    effect = SECONDARY_EFFECTS_BUILD_MAP.get(meta_category, None)

    if not effect:
        return []

    return [effect(raw_data)]