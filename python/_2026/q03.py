import itertools

import utils


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        """How many squares are in the map?"""
        input.data = input.data.replace("#", "1").replace(".", "0")
        grid = input.grid_int()
        return sum(num_squares(grid, point) for point in grid)

    def part_two(self, input: utils.Input) -> str | int:
        """How many squares are in the map? Include rotated squares."""
        input.data = input.data.replace("#", "1").replace(".", "0")
        grid = input.grid_int()
        return sum(num_squares_diag(grid, point) for point in grid)

    def part_two_alt(self, input: utils.Input) -> str | int:
        input.data = input.data.replace("#", "1").replace(".", "0")
        grid = input.grid_int()
        trees = set(grid.find_all(1))
        found = 0
        for p1, p2 in itertools.permutations(trees, 2):
            if p1 >= p2:
                continue
            dr = p2[0] - p1[0]
            dc = p2[1] - p1[1]
            if (
                dc >= 0
                and dr > 0
                and (p1[0] + dc, p1[1] - dr) in trees
                and (p2[0] + dc, p2[1] - dr) in trees
            ):
                found += 1
        return found


def num_squares(grid: utils.Grid[int], point: utils.Point) -> int:
    if not grid[point]:
        return 0

    sz = min(grid.width - point[0], grid.height - point[1])

    return sum(
        grid[point[0] + cc, point[1]]
        and grid[point[0], point[1] + cc]
        and grid[point[0] + cc, point[1] + cc]
        for cc in range(1, sz)
    )


def num_squares_diag(grid: utils.Grid[int], point: utils.Point) -> int:
    if not grid[point]:
        return 0

    sz = max(grid.width - point[1], grid.height - point[0])

    return sum(
        # Find a point down and to the right
        int(
            (grid.get((point[0] + rc, point[1] + cc), 0))
            # Then down to the left of the origin, switching row/col offset
            and (grid.get((point[0] + cc, point[1] - rc), 0))
            # Then down to the left of the downright match, switching row/col offset
            and (grid.get((point[0] + rc + cc, point[1] + cc - rc), 0))  # ty: ignore[invalid-argument-type]
        )
        for rc in range(1, sz)
        for cc in range(1, sz)
    ) + num_squares(grid, point)


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=3,
        test_answers=("91", "196"),
        test_input="""#######
#######
#######
#######
#######
#######
#######""",
    )
    runner.cli()
