from trainer.user_trainer import UserTrainer
from trainer.ai_trainer import AITrainer
from battle import Battle

from setup import build_team

from factories.move_factory import MoveFactory

from test_mons import mew, silvally

# * Testing playground

trainer1 = UserTrainer(
    name="Joey",
    team=[mew]
)

trainer2 = AITrainer(
    name="Lance",
    team=[silvally]
)

user_team = [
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

comp_team = [
    {
        "name": "Miltank",
        "gender": "Female",
        "moves": ["Sticky Web"],
    }
]

trainer1.team = build_team(user_team)
trainer2.team = build_team(comp_team)

battle = Battle(trainer1, trainer2)

trainer1.active_pokemon = trainer1.team[0]
trainer2.active_pokemon = trainer2.team[0]

# battle.start()

battle.turn_manager.simulate_three_turns()

# stealth_rock = MoveFactory.create("Stealth Rock")

# stealth_rock.execute(mew, silvally, battle)