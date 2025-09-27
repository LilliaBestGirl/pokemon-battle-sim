from requests import get
from core.pokemon import Pokemon
from core.pokemon_components.pokemon_form import PokemonForm

class PokemonFactory:
    BASE_URL = "https://pokeapi.co/api/v2/"

    @classmethod
    def create(cls, name: str, gender: str, evs=None, ivs=None, hidden_power_type="Normal", nature="Hardy"):
        print(f"Creating {name}...")
        formatted_name = name.lower().replace(" ", "-")

        pokemon_response = get(f"{cls.BASE_URL}pokemon/{formatted_name}")

        if pokemon_response.status_code == 404:
            raise ValueError(f"Pokemon {name} not found.")
        
        pokemon_data = pokemon_response.json()

        pokemon_name = pokemon_data["species"]["name"].replace("-", " ").title()
        pokemon_weight = pokemon_data["weight"] / 10

        species_response = get(pokemon_data["species"]["url"])
        species_data = species_response.json()

        gender_rate = species_data["gender_rate"]
        print("Gender rate:", gender_rate)
        validated_gender = cls.validate_gender(gender.capitalize(), gender_rate)
        species_varieties = species_data["varieties"]
        forms = []

        for variety in species_varieties:
            form = cls.get_forms(f"{cls.BASE_URL}pokemon-form/{variety['pokemon']['name']}")

            if form:
                forms.append(form)

        validated_evs = cls.validate_evs(evs)
        validated_ivs = cls.validate_ivs(ivs)

        return Pokemon(
            name=pokemon_name,
            types=[t["type"]["name"].capitalize() for t in pokemon_data["types"]],
            gender=validated_gender,
            nature=nature,
            ability=pokemon_data["abilities"][0]["ability"]["name"],
            base_stats={
                "hp": pokemon_data["stats"][0]["base_stat"],
                "atk": pokemon_data["stats"][1]["base_stat"],
                "def": pokemon_data["stats"][2]["base_stat"],
                "spatk": pokemon_data["stats"][3]["base_stat"],
                "spdef": pokemon_data["stats"][4]["base_stat"],
                "spd": pokemon_data["stats"][5]["base_stat"],
            },
            evs=validated_evs,
            ivs=validated_ivs,
            weight=pokemon_weight,
            sprite=pokemon_data["sprites"]["other"]["showdown"]["back_default"],
            moves=[],
            available_forms=forms,
            hidden_power_type=hidden_power_type
        )

    @staticmethod
    def get_forms(url):
        print("Current form URL", url)
        forms_response = get(url)

        if forms_response.status_code == 404:
            print("Form not found, skipping...")
            return

        forms_data = forms_response.json()

        print("Is form battle only:", forms_data["is_battle_only"])

        if not forms_data["is_battle_only"]:
            print("Form is not battle only, skipping...")
            return
        
        form_data_response = get(forms_data["pokemon"]["url"])
        form_data = form_data_response.json()

        
        return PokemonForm(
            name=forms_data["names"][2]["name"],
            base_stats={
                "hp": form_data["stats"][0]["base_stat"],
                "atk": form_data["stats"][1]["base_stat"],
                "def": form_data["stats"][2]["base_stat"],
                "spatk": form_data["stats"][3]["base_stat"],
                "spdef": form_data["stats"][4]["base_stat"],
                "spd": form_data["stats"][5]["base_stat"],
            },
            types=[t["type"]["name"].capitalize() for t in form_data["types"]],
            ability=form_data["abilities"][0]["ability"]["name"],
            sprite=form_data["sprites"]["other"]["showdown"]["back_default"]
        )
    
    @staticmethod
    def validate_gender(gender, gender_rate):
        if gender_rate == -1:
            print("This pokemon can only be genderless, changing gender argument to genderless.")
            return "Genderless"
        
        if gender_rate == 0:
            print("This pokemon can only be male, changing gender argument to male.")
            return "Male"
        
        if gender_rate == 8:
            print("This pokemon can only be female, changing gender argument to female.")
            return "Female"
        
        return gender
    
    @staticmethod
    def validate_evs(evs):
        if not evs:
            return
        
        total = sum(evs.values())
        if total > 510:
            raise ValueError("Total EVs cannot exceed 510.")
        
        return evs

    @staticmethod
    def validate_ivs(ivs):
        if not ivs:
            return
        
        for stat, iv in ivs.values():
            if iv < 0 or iv > 31:
                raise ValueError(f"IV for {stat} must be between 0 and 31.")
            
        return ivs