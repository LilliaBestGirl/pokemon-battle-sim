
# * Base class
class Weather:
    name = ""

    def __init__(self, turns_active):
        self.turns_active = turns_active

    def on_turn_end(self):
        self.turns_active -= 1

        if self.turns_active is not None:
            self.turns_active -= 1
            if self.turns_active <= 0:
                print(f"{self.name} subsided")
                return True
        return False
    
class HarshSunlight(Weather):
    name = "Harsh Sunlight"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class Rain(Weather):
    name = "Rain"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class Sandstorm(Weather):
    name = "Sandstorm"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class Hail(Weather):
    name = "Snow"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class Snow(Weather):
    name = "Snow"

    def __init__(self, turns_active=5):
        super().__init__(turns_active)

class ExtremelyHarshSunlight(Weather):
    name = "Extremely Harsh Sunlight"

    def __init__(self, turns_active=None):
        super().__init__(turns_active)

class HeavyRain(Weather):
    name = "Heavy Rain"

    def __init__(self, turns_active=None):
        super().__init__(turns_active)