import utils

TILE = {
    "#": 0,
    ".": 0,
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}
TRACES = {t for t in TILE if t not in "#."}

RESOLVER = {
    frozenset({utils.UP, utils.DOWN}): "|",
    frozenset({utils.LEFT, utils.RIGHT}): "-",
    frozenset({utils.DOWN, utils.RIGHT}): "F",
    frozenset({utils.DOWN, utils.LEFT}): "7",
    frozenset({utils.UP, utils.RIGHT}): "L",
    frozenset({utils.UP, utils.LEFT}): "J",
}


def print_cost(grid: utils.Grid[str]) -> int:
    return sum(((tile[0] + 1) + (tile[1] * 1000)) * TILE[grid[tile]] for tile in grid)


def deduce(grid: utils.Grid[str]) -> None:

    def connects(grid: utils.Grid[str], pos: utils.Point, greedy: bool) -> set[utils.Point]:
        # If two neighbours point back to us, we can figure out the node
        up, down, left, right = [
            utils.sum_points(pos, mv) for mv in (utils.UP, utils.DOWN, utils.LEFT, utils.RIGHT)
        ]
        dirs = set()
        if up in grid and grid[up] in "|F7" + ("." if greedy else ""):
            dirs.add(utils.UP)
        if down in grid and grid[down] in "|LJ" + ("." if greedy else ""):
            dirs.add(utils.DOWN)
        if left in grid and grid[left] in "-FL" + ("." if greedy else ""):
            dirs.add(utils.LEFT)
        if right in grid and grid[right] in "-7J" + ("." if greedy else ""):
            dirs.add(utils.RIGHT)

        return dirs

    possibles = {pos for pos in grid.find_all(".")}

    stop = set()
    while True:
        if stop:
            _removed = [possibles.discard(s) for s in stop]
            stop.clear()

        finished = True
        for pos in possibles:
            connected = connects(grid, pos, greedy=False)
            if len(connected) != 2:
                connected = connects(grid, pos, greedy=True)

            if len(connected) == 2:
                grid[pos] = RESOLVER[frozenset(connected)]
                stop.add(pos)
                finished = False
                continue

        if finished:
            break


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        grid = input.grid()
        deduce(grid)
        cost = print_cost(grid)
        return cost

    def part_two(self, input: utils.Input) -> str | int:
        return ""


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=9,
        test_answers=("1853455", "2663193"),
        test_input="""..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""",
    )
    runner.cli()
