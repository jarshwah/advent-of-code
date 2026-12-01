from collections import Counter
from math import prod

import utils


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        inventory = Counter(input.lines().strings)
        return prod(int(name) for name, _val in inventory.most_common(3))

    def part_two(self, input: utils.Input) -> str | int:
        inventory = Counter(input.lines().strings)
        return prod(int(name) for name, _val in inventory.most_common()[-3:])


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=1,
        test_answers=("186276", "193050"),
        test_input="""57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76""",
    )
    runner.cli()
