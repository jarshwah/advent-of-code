import heapq
import itertools
import math
from collections import defaultdict
from functools import cache

import utils

type Room = str
type Dir = str
type Entrance = str
type Exit = str
type Cost = float
type Level = int
type AdjMundane = dict[str, dict[str, float]]

FLIP = {"<": ">", "^": "v", ">": "<", "v": "^"}
ALL_DIRS = set(utils.DIRECTIONS_ASCII)
BLOCKED = math.inf


class Puzzle(utils.Puzzle):
    def part_two(self, input: utils.Input) -> str | int:
        return "no-answer"

    def part_one(self, input: utils.Input) -> str | int:
        # deploy T in recursive mode
        # do that recursive expansion 8 more times
        # then deploy the mundane maps (at level 10)
        # Enter at the left, exit at the right.
        # Note: the puzzle is crafted so entry/exit is always at exactly the midpoint at each level, so no
        # need to try and line up exact entries/exits elsewhere.

        MAPS = parse_maps(input)
        mun: dict[Room, AdjMundane] = {m: solve_mundane(MAPS[m]["M"]) for m in MAPS}
        meta = doors(MAPS["T"]["R"])

        @cache
        def go(room: Room, level: Level, entrance: Entrance, direction: Dir) -> Cost:
            # get the cost of beginning in a room, and trying to get to the exit at direction.
            if level == 10:
                return mun[room][entrance][direction]

            grid = MAPS[room]["R"]
            target = meta[direction]
            # (cost, cell, door of cell we're at)
            heap: list[tuple[Cost, utils.Point, Dir]] = [(0, meta[entrance], entrance)]
            while heap:
                steps, position, side = heapq.heappop(heap)
                # There are no cycles, so don't check for been here cheaper
                for dr in ALL_DIRS - {side}:
                    # cross the current cell from the door we entered by to the door at dr
                    cost = go(grid[position], level + 1, side, dr)
                    if cost == BLOCKED:
                        # you shall not pass
                        continue
                    if position == target and dr == direction:
                        # leaving the room through its exit door
                        # no cycles, so this is always best we can do.
                        return steps + cost

                    nb = utils.sum_points(position, utils.DIRECTIONS_ASCII[dr])
                    if nb in grid:
                        heapq.heappush(heap, (steps + cost, nb, FLIP[dr]))
            return BLOCKED

        steps = int(go("T", 1, "<", ">")) - 1  # minus the starting step
        return steps


def parse_maps(input: utils.Input) -> dict[Room, dict[str, utils.Grid[str]]]:
    maps = {}
    for grp in itertools.batched(input.group(sep="\n\n").strings, 3):
        name = grp[0][0][-3]
        recmap = grp[1][0]
        munmap = grp[2][0]
        maps[name] = {"R": utils.Grid.from_string(recmap), "M": utils.Grid.from_string(munmap)}
    return maps


def doors(grid: utils.Grid[str]) -> dict[Dir, utils.Point]:
    # all grids have a single exit at the midpoint of each side
    hh, hw = grid.height // 2, grid.width // 2
    return {
        "<": (hh, 0),
        ">": (hh, grid.width - 1),
        "^": (0, hw),
        "v": (grid.height - 1, hw),
    }


def mundane_paths(grid: utils.Grid[str]) -> dict[Entrance, dict[Exit, list[utils.Point]]]:
    # the shortest path between every pair of doors, empty when there's no way through
    meta = doors(grid)
    paths: dict[Entrance, dict[Exit, list[utils.Point]]] = defaultdict(dict)
    for a, b in itertools.combinations(meta, 2):
        try:
            pth = utils.dijkstra_shortest_path(grid, meta[a], meta[b], unmovable="#")
        except KeyError:
            pth = []
        paths[a][b] = pth
        paths[b][a] = pth[::-1]
    return dict(paths)


def solve_mundane(grid: utils.Grid[str]) -> AdjMundane:
    # impossible routes cost infinity, avoiding keyerror/defaults later
    return {
        entrance: {door: len(path) or math.inf for door, path in exits.items()}
        for entrance, exits in mundane_paths(grid).items()
    }


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=12,
        test_answers=("19472200", "no-answer"),
        test_input="""Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##""",
    )
    runner.cli()
