from core.pokemon import Pokemon

mew = Pokemon(
    name="Mew",
    types=["Psychic"],
    gender="Genderless",
    ability=None, # * For now
    moves=[],
    base_stats= {
        "hp": 100,
        "atk": 100,
        "def": 100,
        "spatk": 100,
        "spdef": 100,
        "spd": 100
    },
    nature="Modest",
    held_item=None
)

celebi = Pokemon(
    name="Celebi",
    types=["Grass", "Psychic"],
    gender="Genderless",
    ability=None, # * For now
    moves=[],
    base_stats= {
        "hp": 100,
        "atk": 100,
        "def": 100,
        "spatk": 100,
        "spdef": 100,
        "spd": 100
    },
    nature="Modest",
    held_item=None
)

silvally = Pokemon(
    name="Silvally",
    types=["Fairy"],
    gender="Genderless",
    ability=None, # * For now
    moves=[],
    base_stats= {
        "hp": 95,
        "atk": 95,
        "def": 95,
        "spatk": 95,
        "spdef": 95,
        "spd": 95
    },
    nature="Jolly",
    held_item=None
)