from copy import deepcopy
from core.status import Paralysis, Sleep, Freeze, Burn, Poison
from core.effects import apply_status, boost_or_drop_stat, cause_flinch
from core.secondary_effect import SecondaryEffect
from factories.secondary_effects_factory import create_secondary_effect

# * Consider moving everything to YAML/JSON files

WEATHER_EFFECTS = {
    "Harsh Sunlight": {
        "types_modified": {"Fire": 1.5, "Water": 0.5},
        "abilities_activated": [
            "Chlorophyll", "Solar Power", "Dry Skin", "Flower Gift", "Leaf Guard",
            "Forecast", "Protosynthesis", "Orichalcum Pulse", "Harvest"
        ],
        "weather_ball_mod": ("Fire", 100), # (Type, Power)
        "instantly_charged_moves": ["Solar Beam", "Solar Blade"],
        "boosted_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "boosted_stat_boosters": ["Growth"],
        "status_immunities": ["Frozen"],
        "lower_accuracy_moves": ["Thunder", "Hurricane"],
        "extended_by": "Heat Rock"
    },
    "Rain": {
        "types_modified": {"Fire": 0.5, "Water": 1.5},
        "abilities_activated": [
            "Dry Skin", "Forecast", "Hydration", "Swift Swim", "Rain Dish"
        ],
        "weather_ball_mod": ("Water", 100),
        "nerfed_moves": ["Solar Beam", "Solar Blade"],
        "nerfed_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "instantly_charged_moves": ["Electro Shot"],
        "bypass_accuracy_checks": [
            "Thunder", "Hurricane", "Bleakwind Storm", "Windbolt Storm", "Sandsear Storm"
            ],
        "extended_by": "Damp Rock"
    },
    "Sandstorm": {
        "weather_damage": True,
        "weather_damage_immunity": ["Ground", "Rock", "Steel"],
        "abilities_activated": ["Sand Force", "Sand Rush", "Sand Veil"],
        "stat_boost": {"Rock": {"spdef": 1.5}}, # * Multiply, not add to the stat changes
        "weather_ball_mod": ("Rock", 100),
        "nerfed_moves": ["Solar Beam", "Solar Blade"],
        "boosted_healing_moves": ["Shore Up"],
        "nerfed_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "extended_by": "Smooth Rock"
    },
    "Hail": {
        "weather_damage": True,
        "weather_damage_immunity": ["Ice"],
        "abilities_activated": ["Forecast", "Ice Body", "Snow Cloak", "Slush Rush", "Ice Face"],
        "weather_ball_mod": ("Ice", 100),
        "bypass_accuracy_checks": ["Blizzard"],
        "nerfed_moves": ["Solar Beam", "Solar Blade"],
        "nerfed_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "unlocked_moves": ["Aurora Veil"],
        "extended_by": "Icy Rock"
    },
    "Snow": {
        "abilities_activated": ["Forecast", "Ice Body", "Snow Cloak", "Slush Rush", "Ice Face"],
        "stat_boost": {"Ice": {"def": 1.5}}, # * Multiply, not add to the stat changes
        "weather_ball_mod": ("Ice", 100),
        "bypass_accuracy_checks": ["Blizzard"],
        "nerfed_moves": ["Solar Beam", "Solar Blade"],
        "nerfed_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "unlocked_moves": ["Aurora Veil"],
        "extended_by": "Icy Rock"
    },
    "Strong Winds": {

    }
}

EXTREMELY_HARSH_SUNLIGHT = deepcopy(WEATHER_EFFECTS["Harsh Sunlight"])
EXTREMELY_HARSH_SUNLIGHT["types_modified"] = {"Fire": 1.5, "Water": 0.0}
EXTREMELY_HARSH_SUNLIGHT["overrides_normal_weather"] = True

HEAVY_RAIN = deepcopy(WEATHER_EFFECTS["Rain"])
HEAVY_RAIN["types_modified"] = {"Fire": 0.0, "Water": 1.5}
HEAVY_RAIN["overrides_normal_weather"] = True

WEATHER_EFFECTS["Extremely Harsh Sunlight"] = EXTREMELY_HARSH_SUNLIGHT
WEATHER_EFFECTS["Heavy Rain"] = HEAVY_RAIN

TERRAIN_EFFECTS = {
    "Electric Terrain": {
        "grounded_only": True,
        "boosted_types": {"Electric": 1.3}, # * 30% stronger, 50% in Gen 7
        "status_immunities": ["Asleep"],
        "moves_that_fail": ["Yawn", "Rest"],
        "boosted_moves": ["Rising Voltage", "Psyblade"],
        "terrain_pulse_boost": ("Electric", 2.0), # * (Type change, damage multiplier)
        "nature_power_move": ["Thunderbolt"],
        "secret_power_secondary": SecondaryEffect(30, apply_status, status=Paralysis()),
        "abilities_activated": ["Surge Surfer", "Hadron Engine", "Quark Drive"],
        "items_activated": ["Electric Seed"],
        "camouflage_and_mimicry_type": "Electric"
    },
    "Grassy Terrain": {
        "grounded_only": True,
        "boosted_types": {"Grass": 1.3}, # * 30% stronger, 50% in Gen 7
        "nerfed_moves": ["Earthquake", "Magnitude", "Bulldoze"],
        "increased_priority": ["Grassy Glide"],
        "terrain_pulse_boost": ("Grass", 2.0), # * (Type change, damage multiplier)
        "nature_power_move": ["Energy Ball"],
        "secret_power_secondary": SecondaryEffect(30, apply_status, status=Sleep()),
        "abilities_activated": ["Grass Pelt"],
        "items_activated": ["Grassy Seed"],
        "camouflage_and_mimicry_type": "Grass"
    },
    "Psychic Terrain": {
        "grounded_only": True,
        "boosted_types": {"Psychic": 1.3}, # * 30% stronger, 50% in Gen 7
        "priority_moves_fail": True,
        "terrain_pulse_boost": ("Psychic", 2.0), # * (Type change, damage multiplier)
        "nature_power_move": ["Psychic"],
        "secret_power_secondary": SecondaryEffect(30, boost_or_drop_stat, effect_type="stat", stat=["spd"], amount=1),
        "items_activated": ["Psychic Seed"],
        "camouflage_and_mimicry_type": "Psychic"
    },
    "Misty Terrain": {
        "grounded_only": True,
        "nerfed_types": {"Dragon", 0.5},
        "confusion_immunity": True,
        "boosted_moves": ["Misty Explosion"],
        "status_immunities": ["Asleep", "Burned", "Poisoned", "Paralyzed", "Frozen"],
        "moves_that_fail": ["Yawn", "Rest"],
        "terrain_pulse_boost": ("Fairy", 2.0), # * (Type change, damage multiplier)
        "nature_power_move": ["Moonblast"],
        "secret_power_secondary": SecondaryEffect(30, boost_or_drop_stat, effect_type="stat", stat=["spatk"], amount=1),
        "items_activated": ["Psychic Seed"],
        "camouflage_and_mimicry_type": "Psychic"
    }
}

TYPE_STATUS_IMMUNITIES = {
    "Electric": ["Paralyzed"],
    "Fire": ["Burned"],
    "Poison": ["Poisoned"],
    "Steel": ["Poisoned"],
}

ABILITY_STATUS_IMMUNITIES = {
    "Immunity": ["Poisoned"],
    "Vital Spirit": ["Asleep"],
    "Insomnia": ["Asleep"],
    "Water Veil": ["Burned"],
    "Limber": ["Paralyzed"],
    "Comatose": ["Asleep", "Burned", "Poisoned", "Paralyzed", "Frozen"],    
    "Leaf Guard": ["Asleep", "Burned", "Poisoned", "Paralyzed", "Frozen"]
}

STAT_OVERRIDES = {
    "use_defender_attack": {
        "attacker_stat": lambda attacker, defender: defender.stats.attack,
        "defender_stat": lambda attacker, defender: defender.stats.defense,
        "attacker_stage": "atk",
        "attacker_stage_owner": "defender",
        "defender_stage": "def"
    },
    "use_def_over_spdef": {
        "attacker_stat": lambda attacker, defender: attacker.stats.special_attack,
        "defender_stat": lambda attacker, defender: defender.stats.defense,
        "attacker_stage": "spatk",
        "attacker_stage_owner": "attacker",
        "defender_stage": "def"
    },
    "use_def_as_atk": {
        "attacker_stat": lambda attacker, defender: attacker.stats.defense,
        "defender_stat": lambda attacker, defender: defender.stats.defense,
        "attacker_stage": "spatk",
        "attacker_stage_owner": "attacker",
        "defender_stage": "atk"
    }
}

SEMI_INVULNERABLE_STATES = {
    "Dig": {
        "required_effect": "hits_through_dig"
    },
    "Fly": {
        "required_effect": "hits_through_airborne"
    },
    "Bounce": {
        "required_effect": "hits_through_airborne"
    },
    "Sky Drop": {
        "required_effect": "hits_through_airborne"
    },
    "Dive": {
        "required_effect": "hits_through_underwater"
    },
    "Phantom Force": {
        "required_effect": None
    }
}

SECONDARY_EFFECTS_RAW = {
    "Thunderbolt": {
        "chance": 10,
        "effect_func": apply_status,
        "status": [Paralysis()]
    },
    "Ice Beam": {
        "chance": 10,
        "effect_func": apply_status,
        "status": [Freeze()]
    },
    "Flamethrower": {
        "chance": 10,
        "effect_func": apply_status,
        "status": [Burn()]
    },
    "Tri-Attack": {
        "chance": 20,
        "effect_func": apply_status,
        "status": [Burn(), Paralysis(), Freeze()]
    },
    "Sludge Bomb": {
        "chance": 30,
        "effect_func": apply_status,
        "status": Poison()
    },
    "Fake Out": {
        "chance": 100,
        "effect_func": cause_flinch,
    },
    "Shadow Ball": {
        "chance": 10,
        "effect_func": boost_or_drop_stat,
        "stat": ["spdef"],
        "amount": -1
    },
    "Ancient Power": {
        "chance": 10,
        "effect_func": boost_or_drop_stat,
        "stat": ["atk", "def", "spatk", "spdef", "spd"],
        "target": "self",
        "amount": 1
    },
    "Power Up Punch": {
        "chance": 100,
        "effect_func": boost_or_drop_stat,
        "stat": ["atk"],
        "target": "self",
        "amount": 1
    },
    "Close Combat": {
        "chance": 100,
        "effect_func": boost_or_drop_stat,
        "stat": ["def", "spdef"],
        "target": "self",
        "amount": 1,
        "bypass_sheer_force": True,
    }
}

SECONDARY_EFFECTS = create_secondary_effect(SECONDARY_EFFECTS_RAW)

EFFECT_OVERRIDES = {
    "use_defender_attack": ["Foul Play"],
    "use_def_over_spdef": ["Psyshock", "Psystrike", "Secret Sword"],
    "use_def_as_atk": ["Body Press"],
    
    "protection": ["Protect", "King's Shield", "Spiky Shield", "Obstruct", "Baneful Bunker"],
    "multiple_protection": ["Quick Guard", "Wide Guard"],
    "lower_attack_on_contact": ["King's Shield"],
    "lower_defense_on_contact": ["Obstruct"],
    "lower_speed_on_contact": ["Silk Trap"],
    "deals_damage_on_contact": ["Spiky Shield"],
    "burns_target_on_contact": ["Burning Bulwark"],
    "poisons_target_on_contact": ["Baneful Bunker"],
    "bypasses_protect": ["Sketch", "Mimic", "Copycat", "Mirror Move"],
    "block_damaging_only": ["King's Shield", "Burning Bulwark", "Silk Trap", "Obstruct", "Mat Block"],
    "block_priority_moves_only": ["Quick Guard"],
    "block_spread_moves_only": ["Wide Guard"],
    "block_status_moves_only": ["Crafty Shield"],

    "hits_through_dig": ["Earthquake", "Magnitude", "Bulldoze"],
    "hits_through_airborne": ["Sky Uppercut", "Hurricane", "Smack Down", "Thousand Arrows"],
    "hits_through_underwater": ["Surf"],

    "has_encore_immunity": ["Transform", "Mimic", "Sketch", "Mirror Move", "Encore", "Struggle"],
    "cannot_be_called_by_sleep_talk": [],
    "cannot_be_copied_by_mimic": [],
    "cannot_be_sketch_copied": ["Chatter", "Struggle", "Sketch", "Selfdestruct", "Explosion",
                                "Dark Void", "Hyperspace Fury", "Revival Blessing", "Tera Starstorm"], # * Add every z-move
    "cannot_be_mirrored": [],
}

TYPE_Z_MOVES = {
    "Normal": {
        "name": "Breakneck Blitz",
        "required_crystal": "Normalium Z",
        },
    "Fighting": {
        "name": "All-Out Pummeling",
        "required_crystal": "Fightinium Z",
    },
    "Flying": {
        "name": "Supersonic Skystrike",
        "required_crystal": "Flyinium Z",
    },
    "Poison": {
        "name": "Acid Downpour",
        "required_crystal": "Poisonium Z",
    },
    "Ground": {
        "name": "Eruption",
        "required_crystal": "Groundium Z",
    },
    "Rock": {
        "name": "Continental Crush",
        "required_crystal": "Rockium Z",
    },
    "Bug": {
        "name": "Savage Spin-Out",
        "required_crystal": "Buginium Z",
    },
    "Ghost": {
        "name": "Never-Ending Nightmare",
        "required_crystal": "Ghostium Z",
    },
    "Steel": {
        "name": "Corkscrew Crash",
        "required_crystal": "Steelium Z",
        },
    "Fire": {
        "name": "Inferno Overdrive",
        "required_crystal": "Firium Z",
    },
    "Water": {
        "name": "Hydro Vortex",
        "required_crystal": "Waterium Z",
    },
    "Grass": {
        "name": "Bloom Doom",
        "required_crystal": "Grassium Z",
    },
    "Electric": {
        "name": "Lightning of Ruin",
        "required_crystal": "Electrium Z",
    },
    "Psychic": {
        "name": "Shattered Psyche",
        "required_crystal": "Psychium Z",
    },
    "Ice": {
        "name": "Freeze-Dry",
        "required_crystal": "Icium Z",
    },
    "Dragon": {
        "name": "Outrage",
        "required_crystal": "Dragonium Z",
    },
    "Dark": {
        "name": "Black Hole Eclipse",
        "required_crystal": "Darkinium Z",
    },
    "Fairy": {
        "name": "Twinkle Tackle",
        "required_crystal": "Fairium Z",
    },
}

SPECIAL_Z_MOVES = {}