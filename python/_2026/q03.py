import utils


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        """How many squares are in the map?"""
        input.data = input.data.replace("#", "1").replace(".", "0")
        grid = input.grid_int()
        trees = set(grid.find_all(1))
        return sum(num_squares(tree, trees) for tree in trees)

    def part_two(self, input: utils.Input) -> str | int:
        """How many squares are in the map? Include rotated squares."""
        input.data = input.data.replace("#", "1").replace(".", "0")
        grid = input.grid_int()
        trees = set(grid.find_all(1))
        return sum(num_squares(tree, trees, diag=True) for tree in trees)


def num_squares(tree: utils.Point, trees: set[utils.Point], diag: bool = False) -> int:
    found = 0
    for check in trees:
        if check == tree:
            continue

        dr = check[0] - tree[0]
        dc = check[1] - tree[1]

        if (
            dc > 0
            and dr >= 0
            and (True if diag else dr == 0)  # allow rotations or restrict to same row?
            and (tree[0] + dc, tree[1] - dr) in trees  # down from tree
            and (check[0] + dc, check[1] - dr) in trees  # down from check
        ):
            found += 1
    return found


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
