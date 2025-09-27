MOVE_REGISTRY = {}

def register_move(name):
    def wrapper(cls):
        MOVE_REGISTRY[name] = cls
        return cls
    return wrapper