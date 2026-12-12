import heapq
from math import prod

import utils


class Puzzle(utils.Puzzle):
    def both_parts(self, input: utils.Input) -> tuple[str | int, str | int]:
        caves = input.group(sep="\n").strings
        p1 = []
        p2 = []
        for cave in caves:
            grid = utils.Grid.from_string("\n".join(cave))

            paths = []
            robots = grid.find_all("@")
            shelters = set(grid.find_all("S"))

            for robot in robots:
                for shelter in shelters:
                    try:
                        path = utils.dijkstra_shortest_path(grid, robot, shelter, unmovable="#")
                    except KeyError:
                        continue
                    paths.append((robot, shelter, len(path) - 1))
                    break
                shelters.discard(shelter)  # ty: ignore[possibly-unresolved-reference]

            score = sum(score for _, _, score in paths)
            p1.append(score)

            # compute a reverse distance map from shelter to all other points for
            # heuristic. Best-path doesn't work, because it skips paths "behind" the
            # robot.
            hmap = {}
            for _, shelter, _ in paths:
                hmap.update(utils.bfs_best_score(grid, shelter, unmovable="#"))

            for node in hmap:
                grid[node] = " " if grid[node] == "." else grid[node]

            robots = frozenset(robot for robot, _, _ in paths)
            dist = max(hmap[robot] for robot in robots)

            queue = [(dist, robots, 0)]
            seen: dict[frozenset[utils.Point], int] = {robots: 0}
            while queue:
                dist, robots, steps = heapq.heappop(queue)

                if dist == steps:
                    p2.append(steps)
                    break

                if steps > seen[robots]:
                    continue

                for dr in utils.DIRECTIONS_ASCII:
                    new_robots = frozenset(
                        nr if (nr := utils.moves(rob, dr)) in hmap else rob for rob in robots
                    )

                    next_steps = steps + 1
                    if seen.get(new_robots, next_steps + 1) > next_steps:
                        # stale entry elimination
                        seen[new_robots] = next_steps
                        heuristic = max(hmap[robot] for robot in new_robots)
                        heapq.heappush(queue, (heuristic + next_steps, new_robots, next_steps))

        return prod(p1), prod(p2)

    def part_two(self, input: utils.Input) -> str | int:
        return ""


if __name__ == "__main__":
    runner = Puzzle(
        year=2026,
        day=10,
        both=True,
        test_answers=("28", "21"),
        test_input="""###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################""",
    )
    runner.cli()
