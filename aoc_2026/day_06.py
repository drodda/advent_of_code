#!/usr/bin/env python3
import collections
import itertools
import sys
import traceback
from math import sqrt

from common.utils import *

GRID_COORDINATES = {
    1: 47 + 30j,
    2: 29 + 59j,
    3: 56 + 35j,
}
PART2_TARGET = 2026


def parse_input(args):
    data = []
    for line in read_lines(args.input):
        origin, others = line.split("-")
        data.append([int(origin), list(map(int, others.split(",")))])
    return data


def compute_grid(data):
    # Construct the all-neighbors list of nodes
    node_neighbors = collections.defaultdict(set)
    for origin, others in data:
        for other in others:
            node_neighbors[origin].add(other)
            node_neighbors[other].add(origin)

    corners = [node for node, neighbors in node_neighbors.items() if len(neighbors) == 2]
    edges = [node for node, neighbors in node_neighbors.items() if len(neighbors) <= 3]

    # Construct the grid
    size = int(sqrt(len(node_neighbors)))
    grid = [([None] * size) for _ in range(size)]
    placed = set()

    # Populate the first row: pick any corner, and any x-axis neighbor
    grid[0][0] = min(corners)
    grid[0][1] = min(node_neighbors[grid[0][0]])
    # Fill in the grid
    for y in range(size):
        for x in range(size):
            if grid[y][x] is not None:
                placed.add(grid[y][x])
                # Skip placed nodes
                continue
            neighbors = set()
            if x > 0:
                neighbors.add(grid[y][x - 1])
            if y > 0:
                neighbors.add(grid[y - 1][x])
            candidates = edges if y == 0 else node_neighbors
            possible_nodes = [node for node in candidates if node_neighbors[node].issuperset(neighbors) and node not in placed]
            if len(possible_nodes) != 1:
                log.error(f"Unable to place node at {x, y}")
            else:
                node = possible_nodes[0]
                grid[y][x] = node
                placed.add(node)
    return grid


def solve_part1(grid):
    return grid[len(grid)//2][len(grid[0])//2]


def solve_part2(grid):
    # Calculate coordinates of each light
    coords = {}
    for y, row in enumerate(grid):
        for x, node in enumerate(row):
            coords[node] = x + y * 1j

    grids = []
    for orientation in [1, 1j, -1, -1j]:
        rotated_coords = {node: coord * orientation for node, coord in coords.items()}
        grids.append(rotated_coords)
        reflected_coords = {node: coord.conjugate() for node, coord in rotated_coords.items()}
        grids.append(reflected_coords)

    for test_grid in grids:
        scales = []
        for node_a, node_b in itertools.combinations(GRID_COORDINATES, 2):
            scale = (test_grid[node_b] - test_grid[node_a]) / (GRID_COORDINATES[node_b] - GRID_COORDINATES[node_a])
            scales.append(scale)
        if all(scale.imag == 0 and scale.real > 0 for scale in scales):
            scale = scales[0]
            offset = GRID_COORDINATES[1] - (test_grid[1] * scale)
            if PART2_TARGET in test_grid:
                result = test_grid[PART2_TARGET] * scale + offset
                return f"{int(result.real)},{int(result.imag)}"
    return None


def main():
    args = parse_args()
    data = parse_input(args)
    grid = compute_grid(data)

    log.always("Part 1:")
    result = solve_part1(grid)
    log.always(result)

    log.always("Part 2:")
    result = solve_part2(grid)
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
