import utils


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        return ""

    def part_two(self, input: utils.Input) -> str | int:
        return ""


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=1,
        test_answers=("", ""),
        test_input="""""",
    )
    runner.cli()
