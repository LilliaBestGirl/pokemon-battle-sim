BASE_URL = "https://pokeapi.co/api/v2/"

# Type Chart
TYPE_EFFECTIVENESS = {
    # ("attacking", "defending")
    "Normal": {"Rock": 0.5, "Steel": 0.5, "Ghost": 0.0},

    "Fire": {"Grass": 2.0, "Water": 0.5, "Fire": 0.5,
             "Rock": 0.5, "Bug": 2.0},

    "Water": {"Fire": 2.0, "Water": 0.5, "Grass": 0.5,
              "Ground": 2.0},

    "Grass": {"Water": 2.0, "Rock": 2.0, "Ground": 2.0,
              "Flying": 0.5, "Poison": 0.5, "Bug": 0.5,
              "Fire": 0.5, "Grass": 0.5, "Dragon": 0.5,
              "Steel": 0.5},

    "Electric": {"Water": 2.0, "Flying": 2.0, "Electric": 0.5,
                 "Grass": 0.5, "Dragon": 0.5, "Ground": 0.0},

    "Ice": {"Grass": 2.0, "Ground": 2.0, "Flying": 2.0,
            "Dragon": 2.0, "Fire": 0.5, "Water": 0.5,
            "Ice": 0.5, "Steel": 0.5},

    "Fighting": {"Normal": 2.0, "Ice": 2.0, "Rock": 2.0,
                 "Dark": 2.0, "Steel": 2.0, "Poison": 0.5,
                 "Flying": 0.5, "Psychic": 0.5, "Bug": 0.5,
                 "Fairy": 0.5, "Ghost": 0.0},

    "Poison": {"Grass": 2.0, "Fairy": 2.0, "Poison": 0.5,
               "Ground": 0.5, "Rock": 0.5, "Ghost": 0.5,
               "Steel": 0.0},

    "Ground": {"Fire": 2.0, "Electric": 2.0, "Poison": 2.0,
               "Rock": 2.0, "Steel": 2.0, "Grass": 0.5,
               "Bug": 2.0, "Flying": 0.0},

    "Flying": {"Grass": 2.0, "Fighting": 2.0, "Bug": 2.0,
               "Electric": 0.5, "Rock": 0.5, "Steel": 0.5},

    "Psychic": {"Fighting": 2.0, "Poison": 2.0, "Psychic": 0.5,
                "Steel": 0.5, "Dark": 0.0},

    "Bug": {"Grass": 2.0, "Psychic": 2.0, "Dark": 2.0,
            "Fire": 0.5, "Fighting": 0.5, "Poison": 0.5,
            "Flying": 0.5, "Ghost": 0.5, "Steel": 0.5,
            "Fairy" : 0.5},

    "Rock": {"Fire": 2.0, "Ice": 2.0, "Flying": 2.0,
             "Bug": 2.0, "Rock": 0.5, "Ground": 0.5,
             "Steel": 0.5},

    "Ghost": {"Ghost": 2.0, "Psychic": 2.0, "Dark": 0.5,
              "Normal": 0.0},

    "Dragon": {"Dragon": 2.0, "Steel": 0.5, "Fairy": 0.0},

    "Dark": {"Ghost": 2.0, "Psychic": 2.0, "Fighting": 0.5},

    "Steel": {"Ice": 2.0, "Rock": 2.0, "Fairy": 2.0,
              "Fire": 0.5, "Water": 0.5, "Electric": 0.5,
              "Steel": 0.5},

    "Fairy": {"Fighting": 2.0, "Dark": 2.0, "Dragon": 2.0,
              "Fire": 0.5, "Poison": 0.5, "Steel": 0.5}
}

# Natures
NATURES = {
    # "Nature" : (attack, defense, sp. attack, sp. defense, speed)
    "Hardy": (1.0, 1.0, 1.0 ,1.0, 1.0),
    "Lonely": (1.1, 0.9, 1.0 ,1.0, 1.0),
    "Adamant": (1.1, 1.0, 0.9 ,1.0, 1.0),
    "Naughty": (1.1, 1.0, 1.0 ,0.9, 1.0),
    "Brave": (1.1, 1.0, 1.0 ,1.0, 0.9),

    "Bold": (0.9, 1.1, 1.0 ,1.0, 1.0),
    "Docile": (1.0, 1.0, 1.0 ,1.0, 1.0),
    "Impish": (1.0, 1.1, 0.9 ,1.0, 1.0),
    "Lax": (1.0, 1.1, 1.0, 0.9, 1.0),
    "Relaxed": (1.0, 1.1, 1.0, 1.0, 0.9),

    "Modest": (0.9, 1.0, 1.1 ,1.0, 1.0),
    "Mild": (1.0, 0.9, 1.1 ,1.0, 1.0),
    "Bashful": (1.0, 1.0, 1.0 ,1.0, 1.0),
    "Rash": (1.0, 1.0, 1.1 ,0.9, 1.0),
    "Quiet": (1.0, 1.0, 1.1 ,1.0, 0.9),

    "Calm": (0.9, 1.0, 1.0 ,1.1, 1.0),
    "Gentle": (1.0, 0.9, 1.0 ,1.1, 1.0),
    "Careful": (1.0, 1.0, 0.9 ,1.1, 1.0),
    "Quirky": (1.0, 1.0, 1.0 ,1.0, 1.0),
    "Sassy": (1.0, 1.0, 1.0 ,1.1, 0.9),
    
    "Timid": (0.9, 1.0, 1.0 ,1.0, 1.1),
    "Hasty": (1.0, 1.0, 1.0 ,1.0, 1.1),
    "Jolly": (1.0, 1.0, 1.0 ,1.0, 1.1),
    "Naive": (1.0, 1.0, 1.0 ,1.0, 1.1),
    "Serious": (1.0, 1.0, 1.0 ,1.0, 1.0),
}

# Stat Changes
STAT_CHANGE_DESCRIPTORS = {
    3: "rose drastically",
    2: "rose sharply",
    1: "rose",
    -1: "fell",
    -2: "fell harshly",
    -3: "fell drastically",
}