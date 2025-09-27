# Pokémon Battle Engine

A from-scratch Pokémon battle engine/simulator written in Python.

This is the **first version** of the simulator. It currently supports:

* Full Pokémon battles in the command line

* Pokémon and moves (with type effectiveness and interactions)

* Set EVs, IVs, and nature for each Pokémon

* Random AI trainer decisions

* Battles a single battle format and are in set mode, where the next pokemon is immediately sent out after defeating the active pokemon

## Planned Features

Future versions will expand the simulator with:

* Abilities and held items

* Mega Evolution, Z-Moves, Dynamax, and Terastallization

* Field effects based on the Pokemon fan game, Pokemon Reborn

* A graphical UI for easier play and testing

* More complete battle rules and niche interactions

* A preset of trainers and their teams to simulate the battle against them

* AI trainer will follow the behavior of the AI trainers in official mainline and fan games

* Support for multiple generation and battle formats

## Mechanics & Rules

The simulator follows the rules and mechanics of Generation 9 (the most recent mainline release of Pokémon).

For moves that have been removed in later generations (e.g., Return and Frustration), their behavior is based on the last generation they appeared in. For example:

* Return and Frustration were removed in Gen 8, so their mechanics follow Generation 7 rules.

This ensures that the simulator has consistent, research-backed mechanics even for legacy moves or interactions.

## Overview / Motivation

This project is a Pokémon battle simulator/engine designed to recreate battles from the official mainline games as well as challenging fan-made titles. While [Pokémon Showdown](https://play.pokemonshowdown.com) is the go-to battle simulator, it is primarily focused on player-vs-player battles and lacks support for battling against an AI opponent.

The motivation for this project began after playing Pokémon Reborn, a difficult fan game that emphasizes strategic planning. The game’s mechanics — including its unique field system, tough opponents, and AI-driven decision-making — pushed me to carefully consider every action in major battles. In the Nuzlocke community, this kind of planning is often referred to as building a “line”: mapping out every possible move, prediction, and counter according to the AI’s behavior and damage calculations.

One challenge I ran into was the lack of tools to practice or simulate these battles efficiently. Using Showdown meant:

* Opening two tabs, one for my experimental team and another for the opponent’s team.

* Manually generating two users, challenging myself, and running through the battle that way.

This process was tedious, especially in scenarios like:

* Planning for gauntlet battles (e.g., multiple back-to-back opponents without healing).

* Testing strategies against late-game bosses like the Elite Four (a gauntlet of five powerful trainers, with healing in between) without replaying earlier fights.

* Following Nuzlocke rules, where soft resetting isn’t allowed.

I created this simulator to streamline that process — to make it possible to experiment with AI-driven battles, test strategies, and build reliable lines for difficult encounters in fan games and mainline Pokémon titles alike. Eventually, I plan to include presets for iconic trainers like Cynthia (Pokémon Champion) or Lin (antagonist from Reborn).

Another reason I chose to build this from scratch rather than forking Pokémon Showdown is the learning opportunity. By re-creating battle flow and mechanics myself, I’ve gained valuable practice in software design, problem-solving, and game logic. It’s been a fantastic way to grow my programming skills, and I plan to continue expanding the project as both a passion project and a portfolio piece.

## Installation

#### Requirements

Python 3.9 or later

#### Setup

Create a virtual environment, then in the CLI:

```
git clone https://github.com/LilliaBestGirl/pokemon-battle-sim

cd project-name

pip install -r requirements.txt
```

## Usage

Add team members to the `user_trainer_team` list or edit the preset `ai_trainer_team` list in the main file, refer to the docstring for further instructions.

In the CLI, run:

`python main.py`

If you would like to test moves, simulate a set number of turns, simply edit the `test.py` file and run:

`python test.py`

## Examples

![Initializing battle](/assets/screenshots/initializing_pokemon.png)

![Sample move turn](/assets/screenshots/sample_move_turn.png)

![User active fainted](/assets/screenshots/user_active_fainted.png)

![Winner decided](/assets/screenshots/winner.png)

Example error:

![User move error](/assets/screenshots/sample_move_error.png)

## Limitations / Known Issues

* Abilities and held items are not implemented yet

* AI Trainer's decision-making is completely random, but will eventually mimic the AI from the mainline and fan games

* Some moves may not work as intended, further testing is required

## License

This project is intended as a personal/passion project and is provided “as-is.” You are free to view, use, and modify the code for personal or educational purposes. Redistribution and commercial use are not permitted without permission.

## Contributions
This is primarily a personal project, but raising issues are welcome!

## Acknowledgments / References

This project would not be possible without the following resources:

[PokeAPI](https://pokeapi.co) — for Pokémon and move data

[Bulbapedia](https://bulbapedia.bulbagarden.net/wiki/Main_Page) — for detailed mechanics and interactions

[Pokémon Database](https://pokemondb.net) — for reference and additional move/type information