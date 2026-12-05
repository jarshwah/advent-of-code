import utils


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        return sum(self.pattern_length(pattern) for pattern in input.lines().strings)

    def part_two(self, input: utils.Input) -> str | int:
        return self.pattern_length("".join(input.lines().strings))

    def pattern_length(self, pattern: str) -> int:
        # Does every n-th item match (ignoring ?)
        wildcard = {"?"}
        for nth in range(1, len(pattern) + 1):
            if all(len(set(pattern[offset::nth]) - wildcard) <= 1 for offset in range(nth)):
                return nth
        raise ValueError


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=4,
        test_answers=("16", "29"),
        test_input="""rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""",
    )
    runner.cli()
