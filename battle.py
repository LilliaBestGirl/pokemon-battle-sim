import random, time
from core.pokemon import Pokemon
from core.trainer import Trainer
from core.battle_components.weather_manager import WeatherManager
from core.battle_components.terrain_manager import TerrainManager
from core.battle_components.hazard_manager import HazardManager
from core.battle_components.screen_manager import ScreenManager
from core.battle_components.turn_manager import TurnManager
from moves.base import Move
from moves.utility import ScreenMove, WeatherSettingMove
from moves.damaging import DamagingMove
from mechanics.weather import HarshSunlight

def check_all_fainted(trainer):
    for p in trainer.team:
        print(f'{p.name} HP: {p.current_hp} ({"Fainted" if p.is_fainted() else "Not"})')

    return all(p.is_fainted() for p in trainer.team)

class Battle:
    def __init__(self, trainer1: Trainer, trainer2: Trainer):
        self.trainer1 = trainer1
        self.trainer2 = trainer2
        self.turn_count = 0

        self.weather_manager = WeatherManager()
        self.terrain = TerrainManager(self)
        self.hazard_manager = HazardManager(trainer1, trainer2, self)
        self.screen_manager = ScreenManager(trainer1, trainer2, self)

        self.turn_manager = TurnManager(self, trainer1, trainer2)

        self.teams = {
            self.trainer1: self.trainer1.team,
            self.trainer2: self.trainer2.team
        }
        self.winner = None

    def start(self):
        print("A battle begins!")

        while not self.is_over():
            self.turn_count += 1
            print(f"Turn {self.turn_count}")

            time.sleep(0.5)

            self.perform_turn()

        print(f"{self.winner.name} won the battle!")

    def is_over(self):
        if check_all_fainted(self.trainer1):
            self.winner = self.trainer2
            return True
        elif check_all_fainted(self.trainer2):
            self.winner = self.trainer1
            return True
        return False
    
    def perform_turn(self):
        actions = self.determine_actions()
        actions.sort(key=lambda x: (
                     1 if x[2] == "switch" else 0,
                     x[1][1].priority if x[2] == "move" else 0,
                     x[0]
                     ), reverse=True)
        
        for speed, actor, action in actions:
            if action == "switch":
                available = [p for p in actor.team if p.current_hp > 0 and p is not actor.active_pokemon]
                if not available:
                    continue
                actor.switch_pokemon()
                print(f"{actor.name} switched into {actor.active_pokemon.name}.")

            elif action == "move":
                # (attacking pokemon, chosen move)
                attacker, move = actor
                defender = self.trainer1.active_pokemon if attacker == self.trainer2.active_pokemon else self.trainer2.active_pokemon

                if attacker.is_fainted() or defender.is_fainted():
                    continue

                if not attacker.can_move():
                    continue

                print(f"{attacker.name} used {move}!")

                if defender.protected and move.target == "opponent" and "bypasses_protect" not in getattr(move, "effect_overrides", []):
                    self.handle_protection(attacker, defender, move)
                    continue
                    
                move.execute(attacker, defender, battle=self)

                if self.trainer1.active_pokemon.is_fainted():

                    print(f"{self.trainer1.name}, choose another pokemon to send out")
                    new_pokemon = self.trainer1.choose_pokemon()
                    if new_pokemon is None:
                        print(f'{self.trainer1.name} is out of Pokémon.')
                        break
                    self.trainer1.active_pokemon = new_pokemon

                if self.trainer2.active_pokemon.is_fainted():
                    print(f"{self.trainer2.name}, choose another pokemon to send out")
                    new_pokemon = self.trainer2.choose_pokemon()
                    if new_pokemon is None:
                        print(f'{self.trainer2.name} is out of Pokémon.')
                        break
                    self.trainer2.active_pokemon = new_pokemon

        for pokemon in [self.trainer1.active_pokemon, self.trainer2.active_pokemon]:
            if pokemon.is_drowsy:
                pokemon.drowsy_counter -= 1
                if pokemon.drowsy_counter == 0:
                    if pokemon.status is None:
                        pokemon.status(f"{pokemon.name} fell asleep!")
                    pokemon.is_drowsy = False

        if self.trainer1.active_pokemon.status is not None:
            self.trainer1.active_pokemon.status.on_turn_end()
        if self.trainer2.active_pokemon.status is not None:
            self.trainer2.active_pokemon.status.on_turn_end()

        if self.trick_room_counter > 0:
            self.trick_room_counter -= 1
            if self.trick_room_counter == 0:
                self.trick_room = False
                print("The twisted dimensions returned to normal!")

        self.trainer1.active_pokemon.reset_turn_flags()
        self.trainer2.active_pokemon.reset_turn_flags()

        if self.weather_counter > 0:
            self.weather_counter -= 1
            if self.weather_counter == 0:
                self.weather = None
                print(f"{self.weather} subsided")
        if self.terrain_counter > 0:
            self.terrain_counter -= 1
            if self.terrain_counter == 0:
                self.terrain = None
                print(f"{self.terrain} subsided")

        print("\n")

    def determine_actions(self):
        actions = []

        for trainer in (self.trainer1, self.trainer2):
            if len([p for p in trainer.team if p.current_hp > 0]) > 1 and random.random() < 0.3:
                actions.append((trainer.active_pokemon.stats.speed, trainer, "switch"))
            else:
                move = trainer.active_pokemon.locked_move if trainer.active_pokemon.battle_flags.locked_move is not None else trainer.active_pokemon.choose_move()

                actions.append((trainer.active_pokemon.stats.speed, (trainer.active_pokemon, move), "move"))

        return actions
    
    def handle_protection(self, attacker: Pokemon, defender: Pokemon, move: Move) -> None:
        protected_move = defender.battle_flags.active_protect_move
        if "block_damaging_only" in protected_move.effect_overrides and move.base_power <= 0:
            pass
        else:
            print(f"{defender.name} shielded itself!")

            if "lower_attack_on_contact" in protected_move.effect_overrides and move.makes_contact:
                attacker.modify_stat("atk", -2)

            if "deals_damage_on_contact" in protected_move.effect_overrides and move.makes_contact:
                damage = attacker.max_hp // 8
                print(f"{attacker.name} was hurt by {defender.name}'s Spiky Shield!")
                attacker.take_damage(damage)

    def get_opposing_trainer(self, pokemon: Pokemon):
        if pokemon in self.trainer1.team:
            return self.trainer2
        elif pokemon in self.trainer2.team:
            return self.trainer1
        raise ValueError("Attacker not found on either team.")

    def get_trainer_of(self, pokemon: Pokemon):
        if pokemon in self.trainer1.team:
            return self.trainer1
        elif pokemon in self.trainer2.team:
            return self.trainer2
        raise ValueError("Attacker not found on either team.")
    
    def get_team(self, pokemon):
        for trainer, team in self.teams.items():
            if pokemon in team:
                return trainer, team

    # ! For testing purposes only, remove once finished
    def simulate_three_turns(self):
        reflect = ScreenMove(
            name="Reflect",
            type="Status",
            category="Psychic",
            screen="Reflect"
        )

        aurora_veil = ScreenMove(
            name="Aurora Veil",
            type="Status",
            category="Ice",
            screen="Aurora Veil"
        )

        tackle = DamagingMove(
            name="Tackle",
            type="Normal",
            category="Physical",
            base_power=40,
        )

        sunny_day = WeatherSettingMove(
            name="Sunny Day",
            type="Fire",
            category="Status",
            weather=HarshSunlight
        )

        print("Turn 1: Set Weather")
        sunny_day.execute(self.trainer1.active_pokemon, self.trainer2.active_pokemon, battle=self)