class Terrain:
    def __init__(self):
        pass

    def on_turn_end(self):
        raise NotImplementedError("Function must be implemented by its subclasses")