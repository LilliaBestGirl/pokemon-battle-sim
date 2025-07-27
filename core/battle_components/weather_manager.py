from mechanics.weather import Weather
from core.pokemon import Pokemon
from utils.rules import WEATHER_EFFECTS

class WeatherManager:
    def __init__(self):
        self.weather: Weather | None = None

    def set_weather(self, weather_class: Weather, user: Pokemon):
        if weather_class.name == getattr(self.weather, "name", ""):
            print("But it failed!")
            return

        item_extension = WEATHER_EFFECTS[weather_class.name]['extended_by']
        print(item_extension)
        
        duration = 8 if user.held_item == item_extension else 5
        self.weather = weather_class(turns_active=duration)
        print(f"{self.weather.name} became active!")

    def on_turn_end(self):
        if self.weather:
            if self.weather.on_turn_end():
                self.weather = None