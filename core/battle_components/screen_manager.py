from trainer.trainer import Trainer
from mechanics.screens import Screen

class ScreenManager:
    def __init__(self, trainer1: Trainer, trainer2: Trainer, owner):
        self.trainer1 = trainer1
        self.trainer2 = trainer2
        self.screens = {
            self.trainer1: {},
            self.trainer2: {},
        }
        self.owner = owner

    def set_screens(self, screen: type[Screen], user):
        weather = self.owner.weather_manager.weather

        if screen.name == "Aurora Veil" and (not weather or weather.name not in ["Hail", "Snow"]):
            print("But it failed!")
            return
        
        trainer = self.owner.get_trainer_of(user)

        team_screens = self.screens[trainer]
        if screen.name in team_screens:
            print(f"{screen.name} is already active!")
            return

        duration = 8 if user.held_item == "Light Clay" and screen.name in ["Reflect", "Light Screen", "Aurora Veil"] else 5
        team_screens[screen.name] = screen(duration)
        print(screen.message)

    def shatter_screens(self, trainer):
        for key, screen in self.screens:
            if screen.is_breakable:
                del self.screeens[trainer][key]

    def on_turn_end(self):
        for trainer, screen in self.screens.items():
            for key, screen in screen.items():
                if screen.on_turn_end():
                    del self.screens[trainer][key]