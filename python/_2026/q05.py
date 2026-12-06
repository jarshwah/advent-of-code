from collections import deque
from collections.abc import Callable, Sequence
from functools import reduce
from itertools import product

import utils


def parse_buttons(instructions: Sequence[str]) -> list[Callable[[int], int]]:
    buttons: list[Callable[[int], int]] = []
    for inst in instructions:
        if "->" in inst:
            left, right = inst[1:-1].split("->")
            buttons.append(lambda curr, l=left, r=right: int(str(curr).replace(l, r)))
        elif "oct" in inst:
            buttons.append(lambda curr: int(oct(curr)[2:]))
        elif "bksp" in inst:
            buttons.append(lambda curr: curr // 10)
        elif "*" in inst:
            buttons.append(lambda curr, mul=int(inst[2:-1]): curr * mul)
        elif "/" in inst:
            buttons.append(lambda curr, div=int(inst[2:-1]): curr // div)
        else:
            buttons.append(lambda curr, add=int(inst[1:-1]): curr * 10 + add)
    return buttons


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        buttons = parse_buttons(input.split(" ").strings)
        results: set[int] = {0}  # only count distinct nums

        results.update(
            [
                reduce(lambda acc, func: func(acc), btns, 0)
                for n in range(1, 4)
                for btns in product(buttons, repeat=n)
            ]
        )
        return sum(results)

    def part_two(self, input: utils.Input) -> str | int:
        buttons = parse_buttons(input.split(" ").strings)
        results: set[int] = set()
        queue: deque[int] = deque([0])
        while queue:
            curr = queue.pop()
            if curr > 9999 or curr in results:
                continue
            results.add(curr)
            queue.extend(button(curr) for button in buttons)
        return sum(results)


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=5,
        test_answers=("4268", "35332647"),
        test_input="""[9] [*9] [/2] [1->9] [oct] [bksp]""",
    )
    runner.cli()
