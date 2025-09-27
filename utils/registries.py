from core.effects import *
from core.status import *
from mechanics.hazard import *
from mechanics.weather import *
from mechanics.terrain import *
from mechanics.screens import *
from utils.enums_data import MoveBase

PROTECTION_CONDITIONS = {
    "always": lambda attacker, defender, move: True,
    "damaging_only": lambda attacker, defender, move: move.category in ["Physical", "Special"],
    "priority_only": lambda attacker, defender, move: move.priority > 0,
    "spread_only": lambda attacker, defender, move: move.target == "all_opponents",
    "status_only": lambda attacker, defender, move: move.category == "Status"
}

PROTECTION_EXTRA_EFFECTS = {
    None: None,
    "lower_attack_on_contact": lambda attacker, defender, move: attacker.stats.modify_stat("atk", -1),
    "lower_defense_on_contact": lambda attacker, defender, move: attacker.stats.modify_stat("def", -2),
    "lower_speed_on_contact": lambda attacker, defender, move: attacker.stats.modify_stat("spd", -1),
    "deals_damage_on_contact": lambda attacker, defender, move: attacker.stats.take_damage(attacker.stats.max_hp // 8),
    "burns_on_contact": lambda attacker, defender, move: apply_status(attacker, attacker, Burn()),
    "poisons_on_contact": lambda attacker, defender, move: apply_status(attacker, attacker, Poison()),
}

STATUS_EFFECTS = {
    "paralysis": Paralysis,
    "sleep": Sleep,
    "freeze": Freeze,
    "poison": Poison,
    "bad-poison": BadlyPoisoned,
    "burn": Burn,
}

MOVE_BASES = {
    "sound": MoveBase.SOUND,
    "pulse": MoveBase.PULSE_OR_AURA,
    "ball_or_bomb": MoveBase.BALL_OR_BOMB,
    "explosive": MoveBase.BALL_OR_BOMB,
    "powder": MoveBase.POWDER_OR_SPORE,
    "punching": MoveBase.PUNCHING,
    "biting": MoveBase.BITING,
    "slicing": MoveBase.SLICING,
    "wind": MoveBase.WIND
}

HAZARDS = {
    "toxic_spikes": ToxicSpikes,
    "spikes": Spikes,
    "stealth_rock": StealthRock,
    "sticky_web": StickyWeb,
    "sharp_steel": SharpSteel
}

WEATHER = {
    "harsh_sunlight": HarshSunlight,
    "extremely_harsh_sunlight": ExtremelyHarshSunlight,
    "rain": Rain,
    "heavy_rain": HeavyRain,
    "sandstorm": Sandstorm,
    "hail": Hail,
    "snowstorm": Snow
}

TERRAIN = {
    "electric_terrain": ElectricTerrain,
    "psychic_terrain": PsychicTerrain,
    "misty_terrain": MistyTerrain,
    "grassy_terrain": GrassyTerrain
}

SCREENS = {
    "reflect": Reflect,
    "light_screen": LightScreen,
    "aurora_veil": AuroraVeil,
    "mist": Mist,
    "safeguard": Safeguard,
    "lucky_chant": LuckyChant,
}

STATUS_APPLYING_FUNCTIONS = {
    "leech-seed": plant_seed,
    "confusion": confuse_target,
    "flinch": cause_flinch,
    "drowsy": apply_drowsy
    # Default: apply_status
}