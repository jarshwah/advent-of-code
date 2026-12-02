from itertools import pairwise

import utils

PATH = "roygbv"


class Puzzle(utils.Puzzle):
    """
    How far does the robot walk across a repeating path given a program of instructions?
    """

    def part_one(self, input: utils.Input) -> str | int:
        return sum(
            ((PATH.index(next_inst) - PATH.index(inst)) % len(PATH)) or len(PATH)
            for inst, next_inst in pairwise("r" + input.string)
        )

    def part_two(self, input: utils.Input) -> str | int:
        """
        How far does it go if we rearrange instructions to go the furthest possible?
        """
        # Reverse the path so we're always looking at the furthest next best step, but
        # put "r" at the end because that's our starting point. Then sort.
        new_program = "".join(sorted(input.string, key=(PATH[1:] + PATH[0]).index, reverse=True))
        return sum(
            ((PATH.index(next_inst) - PATH.index(inst)) % len(PATH)) or len(PATH)
            for inst, next_inst in pairwise("r" + new_program)
        )


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=2,
        test_answers=("16", "32"),
        test_input="""rybryb""",
    )
    runner.cli()
