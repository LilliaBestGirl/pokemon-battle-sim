from trainer.user_trainer import UserTrainer
from trainer.ai_trainer import AITrainer
from battle import Battle

from moves.base import DamagingMove
from moves.damaging import (MultiTurnMove, LevelBasedDamageMove,
                            ChargingMove, DrainingMove, PivotMove)
from moves.multistrike import RandomMultistrikeMove
from moves.utility import HazardSettingMove, ForceSwitchStatusMove
from moves.dynamic_power import (GyroBall, ElectroBall, UserHPBasedMove,
                                 UserLowHPMove, GravApple, FriendshipMove)
from moves.unique_damaging import FakeOut
from moves.unique_non_damaging import Disable

from mechanics.hazard import StealthRock

from test_temp import mew, celebi, silvally, charizard

trainer1 = UserTrainer(
    name="Joey",
    team=[mew, celebi]
)

trainer2 = AITrainer(
    name="Lance",
    team=[charizard, silvally]
)

tackle = DamagingMove(
    name="Tackle",
    move_type="Normal",
    category="Physical",
    pp=35,
    base_power=40,
    makes_contact=True
)

tail_slap = RandomMultistrikeMove(
    name="Tail Slap",
    move_type="Normal",
    category="Physical",
    pp=20,
    base_power=25,
    accuracy=85,
    makes_contact=True
)

foul_play = DamagingMove(
    name="Foul Play",
    move_type="Dark",
    category="Physical",
    pp=15,
    base_power=95,
    makes_contact=True,
    effect_overrides=["use_defender_attack"]
)

flying_press = DamagingMove(
    name="Flying Press",
    move_type="Fighting",
    category="Physical",
    pp=10,
    base_power=100,
    makes_contact=True,
    effect_overrides=["flying_type_secondary"]
)

flamethrower = DamagingMove(
    name="Flamethrower",
    move_type="Fire",
    category="Special",
    pp=15,
    base_power=90
)

thunderbolt = DamagingMove(
    name="Thunderbolt",
    move_type="Electric",
    category="Special",
    pp=10,
    base_power=90
)

outrage = MultiTurnMove(
    name="Outrage",
    move_type="Dragon",
    category="Physical",
    pp=10,
    base_power=120,
    accuracy=100,
    makes_contact=True
)

gyro_ball = GyroBall(
    name="Gyro Ball",
    move_type="Steel",
    category="Physical",
    pp=5
)

electro_ball = ElectroBall(
    name="Electro Ball",
    move_type="Electric",
    category="Special",
    pp=10
)

eruption = UserHPBasedMove(
    name="Eruption",
    move_type="Fire",
    category="Special",
    pp=5
)

solar_beam = ChargingMove(
    name="Solar Beam",
    move_type="Grass",
    category="Special",
    pp=10,
    base_power=120,
    accuracy=100
)

seismic_toss = LevelBasedDamageMove(
    name="Seismic Toss",
    move_type="Fighting",
    category="Physical",
    pp=10
)

giga_drain = DrainingMove(
    name="Giga Drain",
    move_type="Grass",
    category="Special",
    pp=10,
    base_power=75,
    accuracy=100,
    drain_fraction=0.5
)

stealth_rock = HazardSettingMove(
    name="Stealth Rock",
    move_type="Rock",
    category="Status",
    pp=20,
    hazard=StealthRock()
)

grav_apple = GravApple(
    name="Grav Apple",
    move_type="Grass",
    category="Physical",
    pp=10
)

fake_out = FakeOut(
    name="Fake Out",
    move_type="Normal",
    category="Physical",
    pp=10,
    priority=3,
    base_power=40,
    accuracy=100,
    makes_contact=True
)

flail = UserLowHPMove(
    name="Flail",
    move_type="Normal",
    category="Physical",
    pp=20
)

u_turn = PivotMove(
    name="U-turn",
    move_type="Bug",
    category="Physical",
    pp=20,
    base_power=70,
    makes_contact=True
)

disable = Disable(
    name="Disable",
    move_type="Normal",
    category="Status",
    pp=20
)

return_move = FriendshipMove(
    name="Return",
    move_type="Normal",
    category="Physical",
    pp=20,
    makes_contact=True,
    friendship_base="positive"
)

whirlwind = ForceSwitchStatusMove(
    name="Whirlwind",
    move_type="Normal",
    category="Status",
    pp=20
)

battle = Battle(trainer1, trainer2)

mew.battle = battle
celebi.battle = battle
silvally.battle = battle
charizard.battle = battle

mew.moves = [thunderbolt, whirlwind]
celebi.moves = [thunderbolt, giga_drain]
silvally.moves = [tackle, stealth_rock]
charizard.moves = [seismic_toss]

trainer1.active_pokemon = mew
trainer2.active_pokemon = charizard

# battle.start()

battle.turn_manager.simulate_three_turns()