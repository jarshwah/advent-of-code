import networkx as nx

import utils


def manhattan_options(point: utils.Point, distance: int) -> set[utils.Point]:
    points: set[utils.Point] = set()
    for dist in range(distance):
        diff = distance - dist
        points.update(
            (
                (point[0] + dist, point[1] + diff),
                (point[0] + diff, point[1] - dist),
                (point[0] - dist, point[1] - diff),
                (point[0] - diff, point[1] + dist),
            )
        )
    return points


def triangulate_manhattan(
    graph: nx.Graph[int], coords: dict[int, utils.Point], target: int
) -> set[utils.Point]:
    return set.intersection(  # ty: ignore [unsound-return]
        *[
            manhattan_options(coord, int(nx.shortest_path_length(graph, source=p, target=target)))
            for p, coord in coords.items()
        ]
    )


class Puzzle(utils.Puzzle):
    def part_one(self, input: utils.Input) -> str | int:
        graph = nx.Graph()
        for line in input.lines().strings:
            node, rest = line.split("-")
            for other in rest.split(","):
                graph.add_edge(int(node), int(other))
        center = nx.center(graph)
        return str(center[0])

    def part_two(self, input: utils.Input) -> str | int:
        look_for = 2026
        coords = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
        if self.testing:
            look_for = 7
            coords = {1: (11, 20), 2: (10, 22), 3: (12, 20)}

        graph = nx.Graph()
        for line in input.lines().strings:
            node, rest = line.split("-")
            for other in rest.split(","):
                graph.add_edge(int(node), int(other))

        # The 3 points aren't enough to triangulate with manhattan on the large
        # input, so hunt for other single matches to enhance fidelity.
        candidates = set(graph.nodes) - {1, 2, 3}
        while True:
            matching = triangulate_manhattan(graph, coords, target=look_for)
            if len(matching) == 1:
                found = utils.only(matching)
                return f"{found[0]},{found[1]}"

            # otherwise, hunt for other single-matches to narrow in on
            while cand := candidates.pop():
                matching = triangulate_manhattan(graph, coords, target=cand)
                if len(matching) != 1:
                    continue
                coords[cand] = utils.only(matching)
                break


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=6,
        test_answers=("6", "12,22"),
        test_input="""7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""",
    )
    runner.cli()
