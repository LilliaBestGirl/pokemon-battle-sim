from trainer.trainer import Trainer

class UserTrainer(Trainer):
    def __init__(self, name, team):
        super().__init__(name, team)

    def choose_first_pokemon(self):
        print("Your party:")
        for i, pokemon in enumerate(self.team):
            print(f"{i + 1}: {pokemon}")

        print("\n")

        while True:
            try:
                chosen_index = int(input(f"Choose your first pokemon (1-{len(self.team)}): ")) - 1
                self._set_active_pokemon(chosen_index)
                break
            except ValueError:
                print("Invalid input. Please enter a number.")
                continue
            except IndexError:
                print("Invalid index. Please enter a number between 1 and 6.")
                continue

    def choose_action(self, battle):
        from utils.enums_data import ActionType
        from core.battle_components.action_manager import Action

        opposing_trainer = battle.get_opposing_trainer(self.active_pokemon)

        while True:
            print("1: Attack")
            print("2: Switch")
            action = input("Choose an action: ")
            print("\n")

            if action == "1":
                move = self.choose_move()
                if move:
                    return Action(
                        priority=move.priority,
                        speed=self.active_pokemon.stats.speed,
                        pokemon=self.active_pokemon,
                        trainer=self,
                        move=move,
                        action_type=ActionType.MOVE,
                        target_trainer=opposing_trainer
                    )
            elif action == "2":
                chosen_switch = self.choose_switch()

                if chosen_switch:
                    return Action(
                        priority=0,
                        speed=self.active_pokemon.stats.speed,
                        pokemon=self.active_pokemon,
                        new_pokemon=chosen_switch,
                        trainer=self,
                        action_type=ActionType.SWITCH
                    )
            else:
                print("Invalid input. Please enter 1 or 2.\n")

    def choose_move(self):
        from moves.damaging import RecoilMove
        locked_move = self.active_pokemon.battle_flags.locked_move
        struggle = RecoilMove(
            name="Struggle",
            move_type="Normal",
            category="Physical",
            pp=1,
            base_power=50,
            accuracy=1000,
            makes_contact=True,
            recoil_fraction=0.25
        )

        if locked_move:
            if self.active_pokemon.battle_flags.can_use_move(locked_move):
                print(f"{self.active_pokemon.name} is locked into {locked_move.name}")
                return locked_move
            else:
                print(f"{self.active_pokemon.name} is forced to use {struggle.name}")
                return struggle
        
        while True:
            try:
                print(f"{self.active_pokemon.name}'s moves:")
                for i, move in enumerate(self.active_pokemon.moves):
                    print(f"{i + 1}: {move}")

                choice = input("Choose a move (1-4) or type 'back' to go back: ")
                print("\n")

                if choice.lower() == "back":
                    return None

                chosen_move = self.active_pokemon.moves[int(choice) - 1]

                if self.active_pokemon.battle_flags.can_use_move(chosen_move):
                    return chosen_move
                else:
                    # TODO: Move this over to the can_use_move() function
                    print("The move can't be selected!")
            except ValueError:
                print("Invalid input. Please enter a number or 'back'.")
                continue
            except IndexError:
                print("Invalid index. Please enter a number between 1 and 4.")
                continue

    def choose_switch(self):
        while True:
            try:
                print(f"{self.name}'s party:")
                for i, pokemon in enumerate(self.team):
                    print(f"{i + 1}: {pokemon} {"(fainted)" if pokemon.is_fainted() else ""}")

                choice = input(f"Choose a pokemon (1-{len(self.team)}) or type 'back' to go back: ")

                if choice.lower() == "back":
                    return None

                chosen_pokemon = self.team[int(choice) - 1]

                if chosen_pokemon == self.active_pokemon:
                    print("The pokemon is already on the field!\n")
                    continue

                if not chosen_pokemon.is_fainted():
                    return chosen_pokemon
                else:
                    print("The pokemon is fainted and can't be selected!\n")
            except ValueError:
                print("Invalid input. Please enter a number or 'back'.\n")
                continue
            except IndexError:
                print("Invalid index. Please enter a number between 1 and 6.\n")
                continue

    def switch_pokemon(self, pokemon):
        self._set_active_pokemon(self.team.index(pokemon))