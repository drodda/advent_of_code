#!/usr/bin/env python3
import enum
import itertools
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


REVERSE_DIRS = {
    Dirs.R: Dirs.L,
    Dirs.L: Dirs.R,
    Dirs.U: Dirs.D,
    Dirs.D: Dirs.U,
}

NEIGHBOURS = {
    "F": [Dirs.R, Dirs.D],
    "7": [Dirs.L, Dirs.D],
    "L": [Dirs.R, Dirs.U],
    "J": [Dirs.L, Dirs.U],
    "|": [Dirs.D, Dirs.U],
    "-": [Dirs.L, Dirs.R],
}


COST = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def dirs_to_sym(dirs):
    for sym, sym_dirs in NEIGHBOURS.items():
        if set(dirs) == set(sym_dirs):
            return sym
    return None


def parse_input(args):
    grid = {}
    for y, line in enumerate(read_lines(args.input)):
        for x, c in enumerate(line.strip()):
            grid[x + y * 1j] = c
    return grid


def print_grid(grid):
    x_max = max([int(pos.real) for pos in grid.keys()])
    y_max = max([int(pos.imag) for pos in grid.keys()])
    for y in range(y_max + 1):
        for x in range(x_max + 1):
            pos = x + y * 1j
            print(grid[pos], end="")
        print()



def possible_syms(grid, pos):
    required_dirs = set()
    possible_dirs = set()
    for _dir in Dirs:
        neighbour_sym = grid.get(pos + _dir.value)
        if neighbour_sym == ".":
            possible_dirs.add(_dir)
        if REVERSE_DIRS[_dir] in NEIGHBOURS.get(neighbour_sym, []):
            required_dirs.add(_dir)
            possible_dirs.add(_dir)
    if len(required_dirs) == 2:
        return [dirs_to_sym(required_dirs)]
    if len(possible_dirs) >= 2:
        return [dirs_to_sym(dirs) for dirs in itertools.combinations(possible_dirs, 2)]
    return []


def compute_cost(pos, sym) :
    base_cost = COST.get(sym)
    if base_cost is not None:
        return base_cost * (1 + int(pos.imag) + (1000 * int(pos.real)))
    return 0


def solve_part1(grid):
    grid = grid.copy()
    x_max = max([int(pos.real) for pos in grid.keys()])
    y_max = max([int(pos.imag) for pos in grid.keys()])
    loop = True
    while loop:
        loop = False
        for y in range(y_max + 1):
            for x in range(x_max + 1):
                pos = x + y * 1j
                if grid[pos] != ".":
                    continue
                syms = possible_syms(grid, pos)
                if len(syms) == 1:
                    grid[pos] = syms[0]
                    loop = True
    # Calculate cost
    cost = 0
    for pos, sym in grid.items():
        cost += compute_cost(pos, sym)
    return grid, cost


def solve_part2(grid, initial_cost):
    return None


def main():
    args = parse_args()
    grid = parse_input(args)

    log.always("Part 1:")
    grid_part1, cost = solve_part1(grid)
    log.always(cost)

    log.always("Part 2:")
    result = solve_part2(grid_part1, cost)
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
