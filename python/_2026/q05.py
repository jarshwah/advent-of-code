from collections import defaultdict, deque
from collections.abc import Callable, Sequence
from functools import partial, reduce
from itertools import product

import utils


def replace(rep: int, num: int, curr: int) -> int:
    return int(str(curr).replace(str(rep), str(num)))


def backspace(curr: int) -> int:
    return curr // 10


def append(num: int, curr: int) -> int:
    return num if curr == 0 else curr * 10 + num


def mul(num: int, curr: int) -> int:
    return curr * num


def div(num: int, curr: int) -> int:
    return curr // num


def to_oct(curr: int) -> int:
    return int(oct(curr)[2:])


def parse_buttons(instructions: Sequence[str]) -> list[Callable[[int], int]]:
    buttons: list[Callable[[int], int]] = []
    for inst in instructions:
        if "->" in inst:
            l, r = map(int, inst[1:-1].split("->"))
            buttons.append(partial(replace, l, r))
        elif "oct" in inst:
            buttons.append(to_oct)
        elif "bksp" in inst:
            buttons.append(backspace)
        elif "*" in inst:
            buttons.append(partial(mul, int(inst[2:-1])))
        elif "/" in inst:
            buttons.append(partial(div, int(inst[2:-1])))
        else:
            buttons.append(partial(append, int(inst[1:-1])))
    return buttons


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        buttons = parse_buttons(input.split(" ").strings)
        results: set[int] = {0}  # only count distinct nums

        for n in range(1, 4):
            combos = product(buttons, repeat=n)
            results.update([reduce(lambda acc, func: func(acc), btns, 0) for btns in combos])
        return sum(results)

    def part_two(self, input: utils.Input) -> str | int:
        buttons = parse_buttons(input.split(" ").strings)
        results: set[int] = {0}  # only count distinct nums
        results: dict[int, set[Callable[[int], int]]] = defaultdict(set)
        queue = deque((0, button) for button in buttons)
        while queue:
            curr, btn = queue.pop()
            if curr in results and btn in results[curr]:
                # already calculated this press
                continue
            results[curr].add(btn)

            curr = btn(curr)
            if curr > 9999:
                # only 4 digits, this is an invalid state
                continue
            queue.extendleft((curr, button) for button in buttons)
        return sum(results)


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=5,
        test_answers=("4268", "35332647"),
        test_input="""[9] [*9] [/2] [1->9] [oct] [bksp]""",
    )
    runner.cli()
