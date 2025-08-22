class Screen:
    name = ""
    message = ""

    def __init__(self, turns_active, is_breakable=True):
        self.turns_active = turns_active
        self.is_breakable = is_breakable
    
    def on_turn_end(self):
        self.turns_active -= 1
        return self.turns_active <= 0
    
class Reflect(Screen):
    name = "Reflect"
    message = f"{name} raised your team's Defense!"

    def __init__(self, turns_active):
        super().__init__(turns_active)

class LightScreen(Screen):
    name = "Light Screen"
    message = f"{name} raised your team's Sp. Defense!"

    def __init__(self, turns_active):
        super().__init__("Light Screen", turns_active)

class AuroraVeil(Screen):
    name = "Aurora Veil"
    message = f"The veil protects your team!"
    def __init__(self, turns_active):
        super().__init__("Aurora Veil", turns_active)

class Mist(Screen):
    name = "Mist"
    message = "Your team became shrouded in mist!"
    def __init__(self, turns_active):
        super().__init__("Mist", turns_active, is_breakable=False)

class Safeguard(Screen):
    name = "Safeguard"
    message = "Your team became cloaked in a mystical veil!"
    def __init__(self, turns_active):
        super().__init__("Safeguard", turns_active, is_breakable=False)

class LuckyChant(Screen):
    name = "Lucky Chant"
    message = f"The {name} shielded your team from critical hits!"
    def __init__(self, turns_active):
        super().__init__("Lucky Chant", turns_active, is_breakable=False)
