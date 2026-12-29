import heapq
import itertools
import math
import time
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
# crossing a cell of a recursive room: the cell, the door entered by, the door left by
type Crossing = tuple[utils.Point, Entrance, Exit]
type Route = tuple[Crossing, ...]

FLIP = {"<": ">", "^": "v", ">": "<", "v": "^"}
ALL_DIRS = set(utils.DIRECTIONS_ASCII)
BLOCKED = math.inf
FRAME_DELAY = 0.1  # each step on a recursive map
MUNDANE_DELAY = FRAME_DELAY / 4  # each step on a mundane map, which has many more of them
DIVE_DELAY = 1.0  # holding on a recursive map's cell we're about to zoom into
EXIT_DELAY = 0.5  # holding on a room's exit door
ZOOM_DELAY = 0.5  # zooming between levels
ZOOM_FRAMES = 5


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

    def part_one_alt(self, input: utils.Input) -> str | int:
        # part_one's search, but each room crossing also remembers the route it took so the path
        # can be walked (and animated) level by level. A crossing is drilled into the first time
        # it's walked. After that the cache already knows the way, so we only step over the cell.
        MAPS = parse_maps(input)
        mun = {m: mundane_paths(MAPS[m]["M"]) for m in MAPS}
        meta = doors(MAPS["T"]["R"])

        @cache
        def go(room: Room, level: Level, entrance: Entrance, direction: Dir) -> tuple[Cost, Route]:
            if level == 10:
                # the mundane route is walked straight from `mun`
                return len(mun[room][entrance][direction]) or BLOCKED, ()

            grid = MAPS[room]["R"]
            target = meta[direction]
            heap: list[tuple[Cost, utils.Point, Dir, Route]] = [(0, meta[entrance], entrance, ())]
            while heap:
                steps, position, side, route = heapq.heappop(heap)
                for dr in ALL_DIRS - {side}:
                    cost, _ = go(grid[position], level + 1, side, dr)
                    if cost == BLOCKED:
                        continue
                    crossed = (*route, (position, side, dr))
                    if position == target and dr == direction:
                        return steps + cost, crossed

                    nb = utils.sum_points(position, utils.DIRECTIONS_ASCII[dr])
                    if nb in grid:
                        heapq.heappush(heap, (steps + cost, nb, FLIP[dr], crossed))
            return BLOCKED, ()

        shown: set[tuple[Room, Level, Entrance, Dir]] = set()
        walked = 0  # cells stepped on, including the starting cell
        TR = MAPS["T"]["R"]
        zoom_in = zoom_frames(TR.height, TR.width, inward=True)
        zoom_out = zoom_frames(TR.height, TR.width, inward=False)

        def frame(grid: utils.Grid[str], title: str, delay: float) -> None:
            if self.animate:
                animator.update(grid, header=f"{title} · Steps {max(walked - 1, 0):,}")
                time.sleep(delay)

        def zoom(frames: list[utils.Grid[str]], title: str) -> None:
            for grid in frames:
                frame(grid, title, ZOOM_DELAY / len(frames))

        def walk(room: Room, level: Level, entrance: Entrance, direction: Dir) -> None:
            nonlocal walked
            mode = "M" if level == 10 else "R"
            room_map = MAPS[room][mode]
            canvas = utils.Grid(room_map.rows())
            title = f"Level {level} ({mode}) · Room {room} {entrance}→{direction}"

            def step(here: utils.Point, leaving: Dir, delay: float) -> None:
                # stand on the cell, then leave an arrow behind pointing the way we went
                canvas[here] = utils.Color.RED_BRIGHT.colorize(room_map[here])
                frame(canvas, title, delay)
                canvas[here] = utils.Color.GREEN_BRIGHT.colorize(leaving)

            last: utils.Point
            if level == 10:
                path = mun[room][entrance][direction]
                headings = [
                    utils.DIRECTIONS_ASCII_REVERSE[(b[0] - a[0], b[1] - a[1])]
                    for a, b in itertools.pairwise(path)
                ]
                for here, leaving in zip(path, [*headings, direction], strict=True):
                    walked += 1
                    step(here, leaving, MUNDANE_DELAY)
                last = path[-1]
            else:
                route = go(room, level, entrance, direction)[1]
                for position, side, dr in route:
                    child = room_map[position]
                    crossing = (child, level + 1, side, dr)
                    if crossing in shown:
                        step(position, dr, FRAME_DELAY)
                        walked += int(go(*crossing)[0])
                    else:
                        shown.add(crossing)
                        step(position, dr, DIVE_DELAY)
                        zoom(zoom_in, f"Level {level} → {level + 1} · Room {child}")
                        walk(*crossing)
                        zoom(zoom_out, f"Level {level + 1} → {level} · Room {room}")
                last = route[-1][0]
            # hold on the exit so it's clear which door we leave by
            canvas[last] = utils.Color.RED_BRIGHT.colorize(direction)
            frame(canvas, title, EXIT_DELAY)

        with TR.animate(self.animate) as animator:
            walk("T", 1, "<", ">")
        return walked - 1  # minus the starting step


def parse_maps(input: utils.Input) -> dict[Room, dict[str, utils.Grid[str]]]:
    maps = {}
    for grp in itertools.batched(input.group(sep="\n\n").strings, 3):
        name = grp[0][0][-3]
        recmap = grp[1][0]
        munmap = grp[2][0]
        maps[name] = {"R": utils.Grid.from_string(recmap), "M": utils.Grid.from_string(munmap)}
    return maps


def zoom_frames(height: int, width: int, inward: bool) -> list[utils.Grid[str]]:
    # a triangle of chevrons sweeping down the grid when zooming in (v), or up when zooming out (^)
    chevron = utils.Color.YELLOW_BRIGHT.colorize("v" if inward else "^")
    triangle = [
        [chevron if k <= c < width - k else " " for c in range(width)]
        for k in range((width + 1) // 2)
    ]
    first, last = 1 - len(triangle), height - 1
    frames = []
    for i in range(ZOOM_FRAMES):
        top = first + (last - first) * i // (ZOOM_FRAMES - 1)
        rows = [
            triangle[r - top] if 0 <= r - top < len(triangle) else [" "] * width
            for r in range(height)
        ]
        frames.append(utils.Grid(rows if inward else rows[::-1]))
    return frames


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
