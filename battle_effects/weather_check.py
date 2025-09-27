from battle_effects.battle_effect import BattleEffect

class WeatherCheck(BattleEffect):
    def modify_accuracy(self, attacker, defender, move, weather):
        from utils.rules import WEATHER_EFFECTS
        weather_rules = WEATHER_EFFECTS.get(weather, {})

        if move.name in weather_rules.get("lower_accuracy_moves", []):
            return 50
        elif move.name in weather_rules.get("bypass_accuracy_checks", []):
            return 1000 # Move will not miss

        return move.accuracy
    
    def get_weather_multiplier(self, move_name, move_type, weather):
        from utils.rules import WEATHER_EFFECTS
        weather_data = WEATHER_EFFECTS.get(weather, {})
        type_modifiers = weather_data.get("types_modified", {})

        weather_modifier = type_modifiers.get(move_type, 1.0)

        if move_name in weather_data.get("move_nerf_immunity", []):
            weather_modifier = 1.5

        return weather_modifier