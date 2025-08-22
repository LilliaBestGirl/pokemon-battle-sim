from core.effects import boost_or_drop_stat, apply_status
from core.status import Burn, Poison

PROTECTION_CONDITIONS = {
    "always": lambda attacker, defender, move: True,
    "damaging_only": lambda attacker, defender, move: move.category in ["Physical", "Special"],
    "priority_only": lambda attacker, defender, move: move.priority > 0,
    "spread_only": lambda attacker, defender, move: move.target == "all_opponents",
    "status_only": lambda attacker, defender, move: move.category == "Status"
}

PROTECTION_EXTRA_EFFECTS = {
    None: None,
    "lower_attack_on_contact": lambda attacker, defender, move: attacker.stats.modify_stat("atk", -1),
    "lower_defense_on_contact": lambda attacker, defender, move: attacker.stats.modify_stat("def", -2),
    "lower_speed_on_contact": lambda attacker, defender, move: attacker.stats.modify_stat("spd", -1),
    "deals_damage_on_contact": lambda attacker, defender, move: attacker.stats.take_damage(attacker.stats.max_hp // 8),
    "burns_on_contact": lambda attacker, defender, move: apply_status(attacker, attacker, Burn()),
    "poisons_on_contact": lambda attacker, defender, move: apply_status(attacker, attacker, Poison()),
}