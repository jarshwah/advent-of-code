from collections.abc import Sequence
from dataclasses import dataclass
from graphlib import TopologicalSorter

import z3

import utils

type Dependencies = list[str]


@dataclass
class Rule:
    label: str
    dependencies: Dependencies
    location: utils.Point | None = None
    offset: utils.Point | None = None
    is_between: bool = False

    def __hash__(self):
        return hash(self.label)


type Rules = dict[str, Rule]


def parse(lines: Sequence[str]) -> Rules:
    rules: Rules = {}
    for line in lines:
        match line.split(" "):
            case [label, "is", "at", coords]:
                at_loc = coords.partition(",")
                rules[label] = Rule(label, [], (int(at_loc[0]), int(at_loc[2])))
            case [label, "is", coords, "from", dep]:
                at_loc = coords.partition(",")
                rules[label] = Rule(label, [dep], None, (int(at_loc[0]), int(at_loc[2])))
            case [label, "is", "between", dep1, "and", dep2]:
                rules[label] = Rule(label, [dep1, dep2], None, None, True)
            case _:
                raise ValueError(line)
    return rules


class Puzzle(utils.Puzzle):
    def both_parts(self, input: utils.Input) -> tuple[str | int, str | int]:
        variables: dict[str, z3.ArithRef] = {}

        def v(l: str) -> tuple[z3.ArithRef, z3.ArithRef]:
            return (
                variables.setdefault(f"{l}_X", z3.Real(f"{l}_X")),
                variables.setdefault(f"{l}_Y", z3.Real(f"{l}_Y")),
            )

        solver = z3.Solver()
        for line in input.lines().strings:
            match line.split(" "):
                case [label, "is", "at", coords]:
                    rx, ry = v(label)
                    at_loc = coords.partition(",")
                    solver.add(rx == int(at_loc[0]), ry == int(at_loc[2]))
                case [label, "is", coords, "from", dep]:
                    at_loc = coords.partition(",")
                    lx, ly, dx, dy = *v(label), *v(dep)
                    solver.add(lx == dx + int(at_loc[0]), ly == dy + int(at_loc[2]))
                case [label, "is", "between", dep1, "and", dep2]:
                    lx, ly, d1x, d1y, d2x, d2y = *v(label), *v(dep1), *v(dep2)
                    solver.add(lx == (d1x + d2x) / 2, ly == (d1y + d2y) / 2)
                case _:
                    raise ValueError(line)

        solver.check()
        model = solver.model()
        shovel = f"{model[variables['SHOVEL_X']]},{model[variables['SHOVEL_Y']]}"
        loc_x = (
            "no-answer" if self.testing else f"{model[variables['X_X']]},{model[variables['X_Y']]}"
        )

        return shovel, loc_x

    def part_one_alt(self, input: utils.Input) -> str | int:
        rules = parse(input.lines().strings)
        subgraph = {}
        stack = ["SHOVEL"]
        while stack:
            node = rules[stack.pop()]
            if node not in subgraph:
                deps = {rules[dep] for dep in node.dependencies}
                subgraph[node] = deps
                stack.extend(node.dependencies)

        graph = TopologicalSorter(subgraph)
        ordered = list(graph.static_order())

        for rule in ordered:
            match rule:
                case Rule(is_between=True):
                    d1 = rules[rule.dependencies[0]]
                    d2 = rules[rule.dependencies[1]]
                    assert d1.location and d2.location
                    loc = (
                        max(d1.location[0], d2.location[0])
                        - abs(d1.location[0] - d2.location[0]) // 2,
                        max(d1.location[1], d2.location[1])
                        - abs(d1.location[1] - d2.location[1]) // 2,
                    )
                    rule.location = loc
                case Rule(offset=(_, _)):
                    dep = rules[rule.dependencies[0]]
                    assert dep.location and rule.offset
                    rule.location = utils.point_add(dep.location, rule.offset)
        shovel = rules["SHOVEL"].location
        assert shovel
        return f"{shovel[0]},{shovel[1]}"


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=7,
        both=True,
        test_answers=("10185,13797", "no-answer"),
        test_input="""A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""",
    )
    runner.cli()
