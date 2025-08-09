from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from battle import Battle

class FieldFlags:
    def __init__(self, owner: Battle):
        self.owner = owner

        self.gravity = False
        self.gravity_counter = 0

        self.priority_block = False

        self.mold_breaker = False

    def on_turn_end(self):
        if self.gravity_counter > 0:
            self.gravity_counter -= 1
            if self.gravity_counter == 0:
                self.gravity = False