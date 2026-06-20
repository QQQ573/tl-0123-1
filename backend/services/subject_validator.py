from itertools import combinations

FIRST_CHOICE = {"物理", "历史"}
SECOND_CHOICE_POOL = {"化学", "生物", "政治", "地理"}
VALID_COMBOS: set[str] = set()

for first in FIRST_CHOICE:
    for pair in combinations(sorted(SECOND_CHOICE_POOL), 2):
        combo = f"语数外+{first}+{pair[0]}{pair[1]}"
        VALID_COMBOS.add(combo)


def validate_subject_combo(combo: str) -> bool:
    return combo in VALID_COMBOS


def get_valid_combos() -> list[str]:
    return sorted(VALID_COMBOS)
