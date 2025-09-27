from battle import Battle
from setup import build_team
from trainer.user_trainer import UserTrainer
from trainer.ai_trainer import AITrainer

def main():
    user_trainer = UserTrainer("Joey") # * You may change the name of the trainer here
    ai_trainer = AITrainer("Lance") # * You may change the name of the trainer here

    """
        Teams are defined as a list of Pokémon with their name, gender, and moves.
        Below is the expected format (see the AI Trainer's team for an example):

            {
                "name": "Pokemon Name",      # The Pokémon's name
                "gender": "Gender",          # Can be "Male", "Female", or "Genderless"
                "moves": ["Move 1", "Move 2"] # Up to 4 moves per Pokémon
            },
            ...

        NOTES:
        - A team can have a maximum of 6 Pokémon.
        - A Pokémon can know a maximum of 4 moves.
        - Names are not case sensitive, but spacing and hyphens must match exactly
        (e.g. "Will-O-Wisp", "Raging Bolt").
        - Some Pokémon have alternate forms, written in a dash-separated format or you may remove them for spaces
        (e.g. `urshifu-rapid-strike-style`).
        - This implementation does not enforce move legality. Any move can be assigned
        to any Pokémon, even if it normally could not learn that move.

        LIMITATIONS:
        - Shadow moves (special moves from spinoff games) are not supported.
        The move list is based on the PokeAPI and currently ends at ID 919.
        - Z-Moves and Max Moves (special move types from later generations) can be
        created but do not yet work as intended.

        For correct names, see:
        - https://bulbapedia.bulbagarden.net
        - https://pokemondb.net
        - https://pokeapi.co
    """

    user_trainer_team = [
        # * Your team goes here
        {
        "name": "Tauros",
        "gender": "Male",
        "moves": ["Tackle"],
        },
        {
            "name": "Raichu",
            "gender": "Male",
            "moves": ["Tackle", "Growl"],
        }
    ]

    ai_trainer_team = [
        {
            "name": "Miltank",
            "gender": "Female",
            "moves": ["Stomp", "Body Slam"],
        },
        {
            "name": "Dragonite",
            "gender": "Male",
            "moves": ["Dragon Claw", "Dragon Dance"],
        },
        {
            "name": "Mew",
            "gender": "Genderless",
            "moves": ["Psychic", "Thunderbolt"],
        }
    ]

    user_trainer.team = build_team(user_trainer_team)
    ai_trainer.team = build_team(ai_trainer_team)

    battle = Battle(user_trainer, ai_trainer)

    battle.start()

if __name__ == "__main__":
    main()