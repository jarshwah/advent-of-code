from itertools import pairwise, product

import utils

MAPPED = {c: idx for idx, c in enumerate("roygbv")}
SZ = len(MAPPED)
GRAPH = {
    # adj matrix for distance between each node
    (inst, next_inst): ((MAPPED[next_inst] - MAPPED[inst]) % SZ) or SZ
    for inst, next_inst in product("roygbv", repeat=2)
}


class Puzzle(utils.Puzzle):
    """
    How far does the robot walk across a repeating path given a program of instructions?
    """

    def part_one(self, input: utils.Input) -> str | int:

        return sum(GRAPH[inst, next_inst] for inst, next_inst in pairwise("r" + input.string))

    def part_two(self, input: utils.Input) -> str | int:
        """
        How far does it go if we rearrange instructions to go the furthest possible?
        """
        # Reverse the path so we're always looking at the furthest next best step, but
        # put "r" at the end because that's our starting point. Then sort.
        new_program = "".join(sorted(input.string, key="oygbvr".index, reverse=True))
        return sum(GRAPH[inst, next_inst] for inst, next_inst in pairwise("r" + new_program))


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=2,
        test_answers=("16", "32"),
        test_input="""rybryb""",
    )
    runner.cli()
