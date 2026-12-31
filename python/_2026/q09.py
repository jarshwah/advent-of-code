import utils

type Direction = utils.Point
type Pos = utils.Point
type Grid = utils.Grid[frozenset[Direction]]

TILE = {"#": 0, ".": 0, "|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

RESOLVER: dict[frozenset[Direction], str] = {
    frozenset({utils.UP, utils.DOWN}): "|",
    frozenset({utils.LEFT, utils.RIGHT}): "-",
    frozenset({utils.DOWN, utils.RIGHT}): "F",
    frozenset({utils.DOWN, utils.LEFT}): "7",
    frozenset({utils.UP, utils.RIGHT}): "L",
    frozenset({utils.UP, utils.LEFT}): "J",
    frozenset(set()): "#",
    frozenset({utils.UP, utils.DOWN, utils.LEFT, utils.RIGHT}): ".",
}
DIRMAP: dict[str, set[Direction]] = {
    "#": set(),
    "|": {utils.UP, utils.DOWN},
    "-": {utils.LEFT, utils.RIGHT},
    "F": {utils.DOWN, utils.RIGHT},
    "7": {utils.DOWN, utils.LEFT},
    "L": {utils.UP, utils.RIGHT},
    "J": {utils.UP, utils.LEFT},
    ".": {utils.UP, utils.DOWN, utils.LEFT, utils.RIGHT},
}


def print_cost(grid: Grid) -> int:
    return sum(
        ((tile[0] + 1) + (tile[1] * 1000)) * TILE[RESOLVER.get(frozenset(grid[tile]), ".")]
        for tile in grid
    )


def constrain(grid: Grid, pos: Pos) -> set[Pos]:
    # Mutates allowed connections, and returns definite neighbouring matches
    up, down, left, right = [
        utils.sum_points(pos, mv) for mv in (utils.UP, utils.DOWN, utils.LEFT, utils.RIGHT)
    ]

    # Remove impossible directions
    dirs = set(grid[pos])
    if up not in grid or utils.DOWN not in grid[up]:
        dirs.discard(utils.UP)
    if down not in grid or utils.UP not in grid[down]:
        dirs.discard(utils.DOWN)
    if left not in grid or utils.RIGHT not in grid[left]:
        dirs.discard(utils.LEFT)
    if right not in grid or utils.LEFT not in grid[right]:
        dirs.discard(utils.RIGHT)
    grid[pos] = frozenset(dirs)

    matches = set()
    if up in grid and len(grid[up]) == 2 and utils.DOWN in grid[up]:
        matches.add(utils.UP)
    if down in grid and len(grid[down]) == 2 and utils.UP in grid[down]:
        matches.add(utils.DOWN)
    if left in grid and len(grid[left]) == 2 and utils.RIGHT in grid[left]:
        matches.add(utils.LEFT)
    if right in grid and len(grid[right]) == 2 and utils.LEFT in grid[right]:
        matches.add(utils.RIGHT)

    if len(matches) == 2:
        grid[pos] = frozenset(matches)
    return matches


def chain_end(grid: Grid, pos: Pos, direction: Direction) -> Pos:
    # Follow the solved path all the way back until we hit an unsolved tile.
    # TODO: this is slow. DisjointSet can help speed this up.
    prev, cur = pos, utils.sum_points(pos, direction)
    while len(grid[cur]) == 2:
        # the way we came from
        back = utils.point_subtract(prev, cur)
        # the way to continue on
        (step,) = grid[cur] - {back}
        prev, cur = cur, utils.sum_points(cur, step)
    return cur


def deduce(grid: Grid, greedy: bool) -> Grid:
    possibles = {pos for pos in grid if len(grid[pos]) > 2}
    stop = set()
    while True:
        if stop:
            possibles -= stop
            stop = set()

        finished = True
        for pos in possibles:
            prev_connections = len(grid[pos])
            matches = constrain(grid, pos)
            if greedy and len(matches) == 1:
                # If we can loop back to an adjacent tile, then we can remove that
                # direction from the candidates. If we end somewhere else, the direction
                # computed won't be in the candidate set anyway and will be a noop.
                end = chain_end(grid, pos, utils.only(matches))
                grid[pos] = grid[pos] - {utils.point_subtract(end, pos)}

            new_conns = len(grid[pos])
            if prev_connections != new_conns:
                finished = False
                if new_conns == 2:
                    # solved
                    stop.add(pos)
        if finished:
            break
    return grid


def as_grid(input: utils.Input) -> Grid:
    rows = ((frozenset(DIRMAP[cell]) for cell in row) for row in input.lines().strings)
    return utils.Grid(rows)


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        grid = as_grid(input)
        grid = deduce(grid, greedy=False)
        cost = print_cost(grid)
        return cost

    def part_two(self, input: utils.Input) -> str | int:
        grid = as_grid(input)
        grid = deduce(grid, greedy=True)
        cost = print_cost(grid)
        return cost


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
