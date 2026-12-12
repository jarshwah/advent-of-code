from dataclasses import dataclass
from typing import cast

import utils


@dataclass(order=True)
class Range:
    """
    Integer range, with both ends being inclusive.
    """

    low: int
    high: int

    class SplitError(Exception): ...

    @classmethod
    def compress(cls, *ranges: Range) -> list[Range]:
        if not ranges:
            return []
        new = []
        ranges = tuple(sorted(ranges, key=lambda r: (r.low, r.high)))
        start, end = ranges[0]
        for rng in ranges[1:]:
            if rng.low <= end + 1:
                # overlapping or adjacent (integer ranges), compress
                end = max(rng.high, end)
                continue
            # we're outside the current range, start a new one.
            new.append(Range(start, end))
            start, end = rng
        new.append(Range(start, end))
        return new

    def split(self, at_inclusive: int) -> tuple[Range, Range]:
        """
        Produce two ranges at (low, at_inclusive), (at_inclusive+1, high)

        Raise SplitError if not within range.
        Raise SplitError if split == self.high
        """
        if at_inclusive not in self or at_inclusive == self.high:
            raise Range.SplitError
        return Range(self.low, at_inclusive), Range(at_inclusive + 1, self.high)

    def __iter__(self):
        return iter((self.low, self.high))

    def __getitem__(self, index: int) -> int:
        if index == 0:
            return self.low
        elif index == 1:
            return self.high
        raise KeyError(index)

    def __contains__(self, item: int) -> bool:
        return self.low <= item <= self.high

    def add(self, num: int) -> Range:
        self.low += num
        self.high += num
        return self

    def subtract(self, num: int) -> Range:
        self.low -= num
        self.high -= num
        return self


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        acc = 2026
        chop = len("acc = ")
        for line in input.lines().strings:
            if "if" in line:
                line += " else acc"
            acc = eval(line[chop:])
        return cast(int, acc)

    def part_two(self, input: utils.Input) -> str | int:
        LRG = 2**70
        chop = len("acc = ")
        ranges: list[Range] = [Range(2026, 2026)]
        for line in reversed(input.lines().strings):
            # go backwards, reverse the operations, track the applicable ranges that apply.
            if "if" in line:
                expression, condition = line[chop:].split("if")
            else:
                expression = line[chop:]
                condition = ""

            match expression.split():
                case ["acc", "+", rhs]:
                    op = int(rhs)
                    new_ranges = [Range(r.low - op, r.high - op) for r in ranges]
                case [lhs, "-", "acc"]:
                    op = int(lhs)
                    new_ranges = [Range(op - r.high, op - r.low) for r in ranges]
                case _:
                    raise ValueError(line[chop:])

            match condition.split():
                case []:
                    pos = neg = None
                case [_, ">", partition]:
                    pos, neg = Range(int(partition) + 1, LRG), Range(-LRG, int(partition))
                    # intersect new_ranges with low
                    # intersect ranges with high
                case [_, "<", partition]:
                    pos, neg = Range(-LRG, int(partition) - 1), Range(int(partition), LRG)
                    # intersect new_ranges with low
                    # intersect ranges with high
                case _:
                    raise ValueError(condition)

            if pos and neg:
                # use the condition on our matches
                new_ranges = [
                    Range(max(r.low, pos.low), min(r.high, pos.high))
                    for r in new_ranges
                    if r.low <= pos.high and r.high >= pos.low
                ]

                # use the condition on not the matches
                ranges = [
                    Range(max(r.low, neg.low), min(r.high, neg.high))
                    for r in ranges
                    if r.low <= neg.high and r.high >= neg.low
                ]
            else:
                # Don't carry the previous ranges unless there was a condition.
                ranges = []

            ranges = Range.compress(*new_ranges + ranges)
        return sum(r.high - r.low + 1 for r in ranges)


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=11,
        test_answers=("3545", "40"),
        test_input="""acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359""",
    )
    runner.cli()
