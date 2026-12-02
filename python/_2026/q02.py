import utils

PATH = "roygbv"


class Puzzle(utils.Puzzle):
    """
    How far does the robot walk across a repeating path given a program of instructions?
    """

    def part_one(self, input: utils.Input) -> str | int:
        program = input.string
        pointer = 0
        distance = 0
        for inst in program:
            next_pointer = PATH.index(inst)
            distance += (
                (next_pointer - pointer) % len(PATH) if pointer != next_pointer else len(PATH)
            )
            pointer = next_pointer
        return distance

    def part_two(self, input: utils.Input) -> str | int:
        """
        How far does it go if we rearrange instructions to go the furthest possible?
        """
        program = input.string
        # We start at "r", so rearrange the path so that "r" sorts at the beginning, so we
        # get the biggest jump possible.
        NEW_PATH = PATH[1:] + PATH[0]
        # Sort the program so that we always attempt self next, or the
        # previous step, as that's the biggest step possible.
        new_program = sorted(program, key=NEW_PATH.index, reverse=True)
        pointer = 0
        distance = 0
        for inst in new_program:
            next_pointer = PATH.index(inst)
            distance += (
                (next_pointer - pointer) % len(PATH) if pointer != next_pointer else len(PATH)
            )
            pointer = next_pointer
        return distance


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=2,
        test_answers=("16", "32"),
        test_input="""rybryb""",
    )
    runner.cli()
