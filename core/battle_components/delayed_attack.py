from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.pokemon import Pokemon 
    from moves.base import Move

class DelayedAttack:
    def __init__(self, attacker: Pokemon, move: Move, delay: int):
        self.attacker = attacker
        self.move = move
        self.delay = delay