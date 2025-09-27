from __future__ import annotations
from typing import TYPE_CHECKING, List, Dict
from factories.pokemon_factory import PokemonFactory
from factories.move_factory import MoveFactory

if TYPE_CHECKING:
    from trainer.trainer import Trainer
    from core.pokemon import Pokemon
    from battle import Battle

MAX_TEAM_SIZE = 6
MAX_MOVES_PER_POKEMON = 4

def build_team(team_data: List[Dict[str, str | List[str]]]):
    team = []

    if len(team_data) > MAX_TEAM_SIZE:
        raise Exception("A trainer can only have a maximum of 6 pokemon in their party!")

    for pokemon in team_data:
        created_pokemon: Pokemon = PokemonFactory.create(pokemon["name"], pokemon["gender"])

        if len(pokemon["moves"]) > MAX_MOVES_PER_POKEMON:
            raise Exception("A trainer can only have a maximum of 4 moves per pokemon!")

        created_pokemon.moves = [MoveFactory.create(move) for move in pokemon["moves"]]

        team.append(created_pokemon)        

    return team