from __future__ import annotations
from typing import TYPE_CHECKING
from utils.enums_data import Environment

if TYPE_CHECKING:
    from battle import Battle

class FieldFlags:
    def __init__(self, trainer1, trainer2, owner: Battle):
        self.trainer1 = trainer1
        self.trainer2 = trainer2
        self.owner = owner
        self.environment = Environment.BUILDING

        self.gravity = False
        self.gravity_counter = 0

        self.priority_block = False
        self.ion_deluge = False

        self.mold_breaker = False
        self.could_nine = False
        self.air_lock = False

        self.mud_sport = False
        self.mud_sport_counter = 0

        self.water_sport = False
        self.water_sport_counter = 0

    def on_turn_end(self):
        if self.ion_deluge:
            self.ion_deluge = False

        if self.gravity_counter > 0:
            self.gravity_counter -= 1
            if self.gravity_counter == 0:
                self.gravity = False

        if self.mud_sport_counter > 0:
            self.mud_sport_counter -= 1
            if self.mud_sport_counter == 0:
                print("Mud Sport subsided")
                self.mud_sport = False

        if self.water_sport_counter > 0:
            self.water_sport_counter -= 1
            if self.water_sport_counter == 0:
                print("Water Sport subsided")
                self.water_sport = False