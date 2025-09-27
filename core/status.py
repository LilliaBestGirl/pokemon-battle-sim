import random

class StatusCondition:
    name = ""

    def on_turn_start(self, pokemon):
        return True
    
    def on_turn_end(self, pokemon):
        pass

    def is_persistent(self):
        return True
    
    def on_switchout(self):
        pass
    
class Paralysis(StatusCondition):
    name = "Paralyzed"

    def on_turn_start(self, pokemon):
        if random.randint(1, 100) <= 50:
            print(f"{pokemon.name} is paralyzed, it can't move!")
            return False
        return True
    
class Sleep(StatusCondition):
    name = "Asleep"
    def __init__(self):
        self.remaining_turns = random.randint(1, 3)

    def on_turn_start(self, pokemon):
        if self.remaining_turns > 0:
            print(f"{pokemon.name} is fast asleep.")
            self.remaining_turns -= 1
            return False
        else:
            print(f"{pokemon.name} woke up!")
            return True
        
    def is_persistent(self):
        return False
    
class Freeze(StatusCondition):
    name = "Frozen"
    
    def on_turn_start(self, pokemon):
        if random.randint(1, 100) <= 20:
            print(f"{pokemon.name} thawed out!")
            return True
        else:
            print(f"{pokemon.name} is frozen solid!")
            return False

class Burn(StatusCondition):
    name = "Burned"

    def on_turn_end(self, pokemon):
        damage = max(1, pokemon.stats.max_hp // 16)
        pokemon.take_damage(damage)
        print(f"{pokemon.name} is hurt by the burn!")

class Poison(StatusCondition):
    name = "Poisoned"

    def on_turn_end(self, pokemon):
        damage = max(1, pokemon.stats.max_hp // 8)
        pokemon.take_damage(damage)
        print(f"{pokemon.name} is hurt by the poison!")

class BadlyPoisoned(StatusCondition):
    name = "Badly Poisoned"

    def __init__(self):
        self.turns_active = 0
    
    def on_turn_end(self, pokemon):
        self.turns_active += 1
        damage = max(1, (pokemon.stats.max_hp // 16) * min(self.turns_active, 15))
        pokemon.take_damage(damage)
        print(f"{pokemon.name} is hurt by the poison!")
        
    def on_switchout(self, pokemon):
        pokemon.status = Poison()