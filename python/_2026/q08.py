import utils


def letter_at(seed: str, idx: int) -> int:
    seed_length = len(seed)
    if idx <= seed_length:
        return idx

    pos = 0
    while seed_length + pos < idx:
        seed_length += pos
        pos += 1

    prev_idx = pos * 2 - (idx - seed_length)
    return letter_at(seed, prev_idx)


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        seeded, started, lengthed = input.lines().strings
        seed = seeded.split(": ")[1]
        start = int(started.split(": ")[1])
        length = int(lengthed.split(": ")[1])
        for idx, lth in enumerate(range(1, start)):
            if len(seed) >= start + length:
                return seed[start - 1 : start + length - 1]
            found = seed[idx : idx + lth]
            seed += found[::-1]
        raise ValueError(seed)

    def part_two(self, input: utils.Input) -> str | int:
        seeded, started, lengthed = input.lines().strings
        seed = seeded.split(": ")[1]
        start = int(started.split(": ")[1])
        length = int(lengthed.split(": ")[1])
        password = "".join(
            seed[letter_at(seed, ix + 100000000000000) - 1] for ix in range(start, start + length)
        )

        return password


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=8,
        test_answers=("dceacbed", "edebcaac"),
        test_input="""Seed: abcde
Password start: 60
Password length: 8""",
    )
    runner.cli()
