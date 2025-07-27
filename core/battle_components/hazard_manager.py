from core.trainer import Trainer
from core.pokemon import Pokemon
from mechanics.hazard import Hazard

class HazardManager:
    def __init__(self, trainer1: Trainer, trainer2: Trainer, owner):
        self.trainer1 = trainer1
        self.trainer2 = trainer2
        self.hazards: dict[str, dict[str, type[Hazard]]] = {
            self.trainer1: {},
            self.trainer2: {}
        }
        self.owner = owner

    def set_hazard(self, hazard: type[Hazard], user: Pokemon):
        # TODO: Check for Magic Bounce once abilities get implemented
        trainer = self.owner.get_opposing_trainer(user)

        target_side = self.hazards[trainer]

        if hazard.name not in target_side:
            print(hazard.message)
            target_side[hazard.name] = hazard
        elif hazard.is_layered:
            print(hazard.message)
            target_side[hazard.name].add_layer()
        else:
            print("But it failed!")

    def apply_on_switch_in(self, pokemon: Pokemon, trainer: Trainer):
        for hazard in self.hazards[trainer].values():
            hazard.on_pokemon_switch_in(pokemon, self.owner)

    def remove_hazards(self, trainer, remove_all=False):
        if remove_all:
            self.hazards[self.trainer1].clear()
            self.hazards[self.trainer2].clear()
            print("All hazards have been removed from the battlefield!")
        else:
            self.hazards[trainer].clear()
            print(f"All hazards from {trainer.active_pokemon}'s side were removed!")

    def remove_toxic_spikes(self, trainer):
        del self.hazards[trainer]["Toxic Spikes"]