#!/usr/bin/env python3
import enum
import heapq
import itertools
import sys
import traceback

from common.utils import *


class Dirs(enum.Enum):
    E = 1 + 0j
    W = -1 + 0j
    N = 0 - 1j
    S = 0 + 1j

    @property
    def inverse(self):
        # Reverse of direction
        return self.__class__(self.value * -1)


NEIGHBOURS = {
    "F": [Dirs.E, Dirs.S],
    "7": [Dirs.W, Dirs.S],
    "L": [Dirs.E, Dirs.N],
    "J": [Dirs.W, Dirs.N],
    "|": [Dirs.S, Dirs.N],
    "-": [Dirs.W, Dirs.E],
}


COST = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def complex_sort_key(pos):
    return pos.real, pos.imag


def dirs_to_sym(dirs):
    for sym, sym_dirs in NEIGHBOURS.items():
        if set(dirs) == set(sym_dirs):
            return sym
    return None


def parse_input(args):
    grid = {}
    with open(args.input) as f:
        for y, line in enumerate(f.readlines()):
            if line.strip():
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
        if _dir.inverse in NEIGHBOURS.get(neighbour_sym, []):
            required_dirs.add(_dir)
            possible_dirs.add(_dir)
    if len(required_dirs) == 2:
        return [dirs_to_sym(required_dirs)]
    if len(possible_dirs) >= 2:
        return [dirs_to_sym(dirs) for dirs in itertools.combinations(possible_dirs, 2)]
    return []


def compute_cost(pos, sym) :
    return COST.get(sym, 0) * (1 + int(pos.imag) + (1000 * int(pos.real)))


def solve_part1(grid):
    grid = grid.copy()
    looping = True
    while looping:
        looping = False
        for pos in grid:
            if grid[pos] != ".":
                continue
            syms = possible_syms(grid, pos)
            if len(syms) == 1:
                grid[pos] = syms[0]
                looping = True
    # Calculate cost
    cost = 0
    for pos, sym in grid.items():
        cost += compute_cost(pos, sym)
    return grid, cost


def connected_neighbours(grid, pos):
    neighbours = [pos + _dir.value  for _dir in  NEIGHBOURS.get(grid[pos], [])]
    return sorted(neighbours, key=complex_sort_key)


def follow_chain(grid, pos):
    # Return the chain of linked nodes including pos, as well as the nodes the chain must connect to (and dir)
    # If the chain is a loop chain is all links and ends=[]
    chain = {pos, }
    ends = []
    pending = {pos,}
    while pending:
        _pos = pending.pop()
        for _dir in NEIGHBOURS[grid[_pos]]:
            neighbour = _pos + _dir.value
            if neighbour in chain:
                continue
            sym = grid.get(neighbour)
            if sym == ".":
                ends.append([neighbour, _dir.inverse])
            elif sym in NEIGHBOURS:
                chain.add(neighbour)
                pending.add(neighbour)
    return frozenset(chain), ends



def find_candidate_nodes(grid):
    for pos in sorted(grid, key=complex_sort_key):
        if len(possible_syms(grid, pos)) == 3:
            yield pos
    for pos in sorted(grid, key=complex_sort_key):
        if len(possible_syms(grid, pos)) == 4:
            yield pos


def solve_part2(grid, initial_cost):
    empty_nodes = [pos for pos, sym in grid.items() if sym == '.']
    path_length = len([pos for pos, sym in grid.items() if sym != "#"])
    # Nodes in known chains
    chained_nodes = set()

    # List of chains, used to get a chain index
    chains = []

    # Each chain has an end, which is the pos after the end of the chain.
    # If a wire connects to that pos it MUST be routed into the chain
    chain_ends = {}  # end of chain -> [idx, end of chain]
    for pos, sym in grid.items():
        if sym in NEIGHBOURS and pos not in chained_nodes:
            chain, ends = follow_chain(grid, pos)
            # Add to chains to get index
            chains.append(chain)
            chain_idx = chains.index(chain)
            chained_nodes.update(chain)
            # Record the ends of the chain
            [end1_pos, end1_dir], [end2_pos, end2_dir] = ends
            chain_ends[end1_pos] = [end1_dir, chain_idx, end2_pos, end2_dir]
            chain_ends[end2_pos] = [end2_dir, chain_idx, end1_pos, end1_dir]

    # heads = [
    #     []
    # ]
    # explored = set()
    # while heads:
    #     # Find the first node with 3 possible dirs
    #     possible_syms(grid, pos) for pos in grid


    start_pos = min(chain_ends, key=abs)
    start_dir, start_chain_idx, end_pos, end_dir = chain_ends[start_pos]
    # print(start_pos, start_dir, start_chain_idx, end_pos, end_dir)
    # to explore: [cost, index (for sorting), pos to explore, direction pos was entered, linked empty nodes, linked chains
    heads = []
    n = 0
    heapq.heappush(heads, [initial_cost, n, start_pos, start_dir, [start_pos], {start_chain_idx}])
    while heads:
        n += 1
        prev_cost, _, pos, from_dir, linked_empty_nodes, linked_chains = heapq.heappop(heads)
        # print(f"Exploring: {prev_cost, pos, from_dir, linked_empty_nodes, linked_chains}")
        # Check if this pos is the end of a chain, if it is the path must go through that chain
        if pos in chain_ends:
            # At a chain end, the chain _must_ be traversed
            chain_from_dir, chain_idx, next_pos, next_dir = chain_ends[pos]
            # Ensure this chain isn't the chain just traversed
            if chain_from_dir != from_dir:
                sym = dirs_to_sym([from_dir, chain_from_dir])
                if chain_idx == start_chain_idx:
                    # Returned to the start, check if the whole grid is filled
                    if linked_chains == set(range(len(chains))) and set(linked_empty_nodes) == set(empty_nodes):
                        # Compute the last symbol, and return
                        cost = prev_cost + compute_cost(pos, sym)
                        return cost
                    # print(f"  Completed loop but not completed map, aborting: {linked_chains} {linked_empty_nodes} = {len(linked_empty_nodes)}/{len(empty_nodes)} {set(linked_chains) == set(chains)} {set(linked_chains) == set(range(len(chains)))} {set(linked_empty_nodes) == set(empty_nodes)}")
                else:
                    # print(f"  Need to enter chain {chain_idx} at {pos} going {chain_from_dir}")
                    # Traverse chain
                    cost = prev_cost + compute_cost(pos, sym)
                    heapq.heappush(heads, [cost, n, next_pos, next_dir, linked_empty_nodes + [next_pos], linked_chains | {chain_idx}])
                continue
        # Explore around pos
        for _dir in Dirs:
            next_pos = pos + _dir.value
            if _dir == from_dir or grid.get(next_pos) != "." or next_pos in linked_empty_nodes:
                continue
            sym = dirs_to_sym([from_dir, _dir])
            cost = prev_cost + compute_cost(pos, sym)
            # print(f"  Can Explore: {cost, next_pos, sym}")
            heapq.heappush(heads, [cost, n, next_pos, _dir.inverse, linked_empty_nodes + [next_pos], linked_chains])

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
