#!/usr/bin/env python3
import collections
import enum
import heapq
import sys
import traceback

from common.utils import *


class Dirs(enum.Enum):
    R = 1 + 0j
    L = -1 + 0j
    U = 0 - 1j
    D = 0 + 1j

    def __repr__(self):
        return self.name

    def __lt__(self, other):
        return self.name < other.name


def parse_input(args):
    data = list(read_multilines(args.input))
    grids = []
    for block in data:
        grid = {}
        for y, line in enumerate(block):
            for x, c in enumerate(line):
                pos = x + y * 1j
                grid[pos] = c
        grids.append(grid)
    return grids


def compute_path_distance(start, paths):
    # Compute the distance from start for any connected position in paths
    path_distance = {start: 0}
    queue = collections.deque([start])
    while queue:
        pos = queue.popleft()
        cost = path_distance[pos]
        for _dir in Dirs:
            next_pos = pos + _dir.value
            if next_pos in path_distance:
                continue
            if next_pos not in paths:
                continue
            path_distance[next_pos] = cost + 1
            queue.append(next_pos)
    return path_distance


def solve_part1(grids):
    result = 1
    for grid in grids:
        block_cost = 0
        robots = [pos for pos, c in grid.items() if c == "@"]
        ends = {pos for pos, c in grid.items() if c == "S"}
        paths = {pos for pos, c in grid.items() if c in {"S", ".", "@"}}
        # Assume each robot can only reach a single end
        path_distances = {}
        for end in ends:
            path_distances.update(compute_path_distance(end, paths))
        for pos in robots:
            cost = path_distances[pos]
            block_cost += cost
        result *= block_cost
    return result


def solve_broadcast_path(grid):
    robots = tuple([pos for pos, c in grid.items() if c == "@"])
    ends = {pos for pos, c in grid.items() if c == "S"}
    paths = {pos for pos, c in grid.items() if c in {"S", ".", "@"}}
    # Pre-compute the cost of each path to a shelter
    path_distances = {}
    for end in ends:
        path_distances.update(compute_path_distance(end, paths))
    # Simulate robots moving to a shelter using broadcast messages
    explored = {robots, }
    hq = []
    n = 0  # Index used for sorting equal cost steps
    min_cost = max([path_distances[pos] for pos in robots])
    heapq.heappush(hq, [min_cost, 0, n, robots])
    while hq:
        _, cost, _, robots = heapq.heappop(hq)
        # Check for end condition
        if set(robots) == set(ends):
            return cost
        for _dir in Dirs:
            new_robots = [pos for pos in robots]
            for i, pos in enumerate(robots):
                new_pos = pos + _dir.value
                if new_pos in paths:
                    new_robots[i] = new_pos
            new_robots = tuple(new_robots)
            if new_robots in explored:
                continue
            n += 1
            min_cost = max([path_distances[pos] for pos in new_robots])
            explored.add(new_robots)
            heapq.heappush(hq, [min_cost + cost, cost + 1, n, new_robots])
    log.error(f"No solution found")
    return 0


def solve_part2(grids):
    result = 1
    for grid in grids:
        result *= solve_broadcast_path(grid)
    return result


def main():
    args = parse_args()
    grids = parse_input(args)

    log.always("Part 1:")
    result = solve_part1(grids)
    log.always(result)

    log.always("Part 2:")
    result = solve_part2(grids)
    log.always(result)


if __name__ == "__main__":
    # noinspection PyBroadException
    try:
        main()
    except KeyboardInterrupt:
        print("Killed")
    except Exception:
        traceback.print_exc()
        sys.exit(-1)
