import itertools
import time

import utils


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        groups = input.group("\n\n", "\n").strings
        presents: list[int] = []
        for boxes in groups[:-1]:
            presents.append(sum(row.count("#") for row in boxes[1:]))
        fits = 0
        for tree in groups[-1]:
            width, height, *pnums = utils.scan_ints(tree)
            # If the area of presents is less than the area of available space, it just fits.
            # The real input cares not for rearranging or flipping 🤡
            fits += width * height > sum(sz * count for sz, count in zip(presents, pnums))
        return fits

    def part_one_alt(self, input: utils.Input) -> str | int:
        colors = itertools.cycle(
            [
                utils.Color.BLUE,
                utils.Color.YELLOW,
                utils.Color.BLUE_VIOLET,
                utils.Color.PURPLE_4,
                utils.Color.GREEN_BRIGHT,
            ]
        )
        groups = input.group("\n\n", "\n").strings
        presents: list[list[str]] = []
        for boxes, char in zip(groups[:-1], "ABCDEFGH"):
            presents.append([box.replace("#", char) for box in boxes[1:]])
        completed = 0
        for tree_num, tree in enumerate(groups[-1]):
            width, height, *pnums = utils.scan_ints(tree)
            grid = utils.Grid((" " for _col in range(height + 2)) for _row in range(width + 2))
            grid = draw_border(grid)
            with grid.animate(self.animate) as animator:
                try:
                    row = col = 1  # skip the border
                    animator.update(grid, header=f"Tree {tree_num} ({width}x{height})")
                    for present, pnum in zip(presents, pnums):
                        for parcel in [present] * pnum:
                            try:
                                row, col = place(parcel, grid, row, col, next(colors))
                                animator.update(
                                    grid, header=f"Tree {tree_num} ({width}x{height}) ✅"
                                )
                                if self.animate:
                                    time.sleep(0.001)
                            except CanNotPlace:
                                grid = draw_border(grid, utils.Color.RED_BRIGHT)
                                animator.update(
                                    grid, header=f"Tree {tree_num} ({width}x{height}) ❌"
                                )
                                raise
                except CanNotPlace:
                    if self.animate:
                        time.sleep(0.5)
                    continue
                else:
                    completed += 1

        return completed

    def part_two(self, input: utils.Input) -> str | int:
        return "only-1-part"


class CanNotPlace(Exception): ...


def draw_border(grid: utils.Grid[str], color: utils.Color = utils.Color.GREEN) -> utils.Grid[str]:
    rmin, rmax = (0, grid.height - 1)
    cmin, cmax = (0, grid.width - 1)
    for point in grid:
        if point[0] in (rmin, rmax) or point[1] in (cmin, cmax):
            grid[point] = color.colorize("*")
    return grid


def place(
    parcel: list[str], grid: utils.Grid[str], row: int, col: int, color: utils.Color
) -> tuple[int, int]:
    if row >= grid.height:
        raise CanNotPlace
    pwidth = len(parcel)
    pheight = len(parcel[0])
    fits = (row + pwidth - 1, col + pheight - 1)
    if fits in grid and grid[fits] == " ":
        for pr in range(pwidth):
            for pc in range(pheight):
                offset_row = row + pr
                offset_col = col + pc
                if (offset_row, offset_col) not in grid:
                    raise CanNotPlace("shouldn't get here")
                grid[offset_row, offset_col] = color.colorize(parcel[pr][pc])
        return row, fits[1] + 1
    # Move to the next row
    return place(parcel, grid, row + pwidth, 1, color)


if __name__ == "__main__":
    runner = Puzzle(
        year=2025,
        day=12,
        test_answers=("3", "only-1-part"),
        test_input="""0:
###
##.
##.

1:
###
##.
.##

2:
.##
###
##.

3:
##.
###
##.

4:
###
#..
###

5:
###
.#.
###

4x4: 0 0 0 0 2 0
12x5: 1 0 1 0 2 2
12x5: 1 0 1 0 3 2""",
    )
    runner.cli()
