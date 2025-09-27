from enum import Enum, auto

class ActionType(Enum):
    MOVE = auto()
    SWITCH = auto()
    TERA = auto()
    # NOTE: Add mega evolution, Z-move, Dynamax, and possibly item

class MoveBase(Enum):
    PULSE_OR_AURA = auto()
    BALL_OR_BOMB = auto()
    POWDER_OR_SPORE = auto()
    SOUND = auto()
    DANCE = auto()
    PUNCHING = auto()
    BITING = auto()
    SLICING = auto()
    WIND = auto()

class Environment(Enum):
    BUILDING = auto()
    URBAN = auto()
    GYM = auto()
    BATTLEFIELD = auto()
    LINK_BATTLE = auto()

    CAVE = auto()

    SAND = auto()
    ROCK = auto()
    DEN = auto()
    CROWN_TUNDRA = auto()

    WATER = auto()

    SNOW = auto()
    ICE = auto()

    BRIDGE = auto()

    GRASS = auto()
    WOODS = auto()
    FIELD = auto()
    FLOWERS = auto()

    GRASSY_TERRAIN = auto()
    ELECTRIC_TERRAIN = auto()
    PSYCHIC_TERRAIN = auto()    
    MISTY_TERRAIN = auto()

class SinglesMoveTargets(Enum):
    USER = "user"
    SELECTED_POKEMON = "selected-pokemon"
    SELECTED_POKEMON_ME_FIRST = "selected-pokemon-me-first"
    ALLY = "ally"
    USER_OR_ALLY = "user-or-ally"
    USER_AND_ALLIES = "user-and-allies"
    ALL_OPPONENTS = "all-opponents"
    ALL_OTHER_POKEMON = "all-other-pokemon"
    ALL_ALLIES = "all-allies"
    ALL_POKEMON = "all-pokemon"
    USERS_FIELD = "users-field"
    OPPONENTS_FIELD = "opponents-field"
    RANDOM_OPPONENT = "random-opponent"
    ENTIRE_FIELD = "entire-field"