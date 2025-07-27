import random
from core.pokemon import Pokemon
from moves.base import Move
from core.status import Paralysis
from core.trainer import Trainer
from battle import Battle
from core.secondary_effect import SecondaryEffect
from core.effects import paralyze_target, boost_or_drop_stat

tackle = Move("Tackle", "Normal", "Physical", 40, 100, 0, makes_contact=True)
ember = Move("Ember", "Fire", "Special", 40, 100, 0)
water_gun = Move("Water Gun", "Water", "Special", 40, 100, 0)
thunder_wave = Move("Thunder Wave", "Electric", "Status", 0, 100, 0, status_condition=Paralysis())

growl = Move(
    name="Growl",
    type="Normal",
    category="Status",
    priority=0,
    target_stat="atk",
    stat_stage=-1,
)

leer = Move(
    name="Leer",
    type="Normal",
    category="Status",
    priority=0,
    target_stat="def",
    stat_stage=-1,
)

confuse_ray = Move(
    name="Confuse Ray",
    type="Ghost",
    category="Status",
    priority=0,
    secondary_effects={"confuse": 100}
)

withdraw = Move(
    name="Withdraw", 
    type="Water",
    category="Status",
    priority=0, 
    target_stat="def", 
    stat_stage=1,
    target="self"
)

foul_play = Move(
    name="Foul Play",
    type="Dark",
    category="Physical",
    base_power=95,
    accuracy=100,
    priority=0,
    effect_overrides=["use_defender_attack"]
)

psyshock = Move(
    name="Psyshock",
    type="Psychic",
    category="Special",
    base_power=80,
    accuracy=100,
    priority=0,
    effect_overrides=["use_def_over_spdef"]
)

meteor_mash = Move(
    name="Meteor Mash",
    type="Steel",
    category="Physical",
    base_power=90,
    accuracy=90,
    makes_contact=True,
    secondary_effects=[
        SecondaryEffect(chance=100, effect_func=boost_or_drop_stat, target="self", effect_type="stat", stat="atk", amount=1)
    ]
)

protect = Move(
    name="Protect",
    type="Normal",
    category="Status",
    priority=4,
    target="self",
    effect_overrides=["protection"]
)

spiky_shield = Move(
    name="Spiky Shield",
    type="Grass",
    category="Status",
    priority=4,
    target="self",
    effect_overrides=["protection", "deals_damage_on_contact"]
)

kings_shield = Move(
    name="King's Shield",
    type="Steel",
    category="Status",
    priority=4,
    target="self",
    effect_overrides=["protection", "block_damaging_only", "lower_attack_on_contact"],
)

charmander = Pokemon("Charmander", ["Fire"], 
                     base_hp=39, base_atk=52, base_def=43,
                     base_spatk=60, base_spdef=50, base_spd=65,
                     level=5, nature='Jolly', moves=[tackle, protect, ember])

squirtle = Pokemon("Squirtle", ["Water"],
                   base_hp=44, base_atk=48, base_def=65,
                   base_spatk=50, base_spdef=64, base_spd=43,
                   level=5, nature="Modest", moves=[tackle, growl, withdraw])

bulbasaur = Pokemon("Bulbasaur", ["Grass", "Poison"],
                    base_hp=45, base_atk=49, base_def=49,
                    base_spatk=65, base_spdef=65, base_spd=45,
                    level=5, nature="Modest", moves=[tackle, growl])

pikachu = Pokemon("Pikachu", ["Electric"],
                  base_hp=35, base_atk=55, base_def=40,
                  base_spatk=50, base_spdef=50, base_spd=90,
                  level=5, nature="Timid", moves=[tackle, growl, thunder_wave])

trainer1 = Trainer(
    name="Red",
    team=[charmander, pikachu]
)

trainer2 = Trainer(
    name="Blue",
    team=[squirtle, bulbasaur]
)

test_battle = Battle(trainer1, trainer2)

if __name__ == "__main__":
    test_battle.start()