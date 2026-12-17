#!/usr/bin/env python3

import enum
import heapq
import itertools
import math
import sys
import traceback

from common.utils import *

# Assumptions:
# 1. Each grid has a single entry/exit on each edge, in the middle of the edge
# 2. When recursing, only the entry/exit in the middle of each edge is used

START_ROOM = "T"
LEVELS = 8


class Dirs(enum.Enum):
    N = (0, -1)
    S = (0, 1)
    W = (-1, 0)
    E = (1, 0)


REVERSE_DIRS = {
    Dirs.N: Dirs.S,
    Dirs.S: Dirs.N,
    Dirs.W: Dirs.E,
    Dirs.E: Dirs.W,
}


def dir_combination(_dir1, _dir2):
    return "".join(sorted([_dir1.name, _dir2.name]))


def parse_input(args):
    with open(args.input) as f:
        data = f.read().split("\n\n\n")
    rooms = {}
    for block in data:
        room_name_str, room_recurse_str, room_mundane_str = block.split("\n\n")
        room_name = room_name_str.split('"')[1]
        rooms[room_name] = (
            [line.strip() for line in room_recurse_str.split("\n") if line.strip()],
            [line.strip() for line in room_mundane_str.split("\n") if line.strip()],
        )
    return rooms


def compute_room_paths(room_map, room_costs):
    room_map_dict = {(x, y): c for y, line in enumerate(room_map) for x, c in enumerate(line)}
    room_max = len(room_map) - 1
    room_centre = room_max // 2
    route_costs = {}
    ends = {
        (room_centre, 0): Dirs.N,
        (room_centre, room_max): Dirs.S,
        (0, room_centre): Dirs.W,
        (room_max, room_centre): Dirs.E,
    }
    for start_coord, start_dir in ends.items():
        n = 0  # Index used for sorting equal paths
        hq = [[0, n, start_coord, start_dir]]
        while hq:
            cost, _, pos, entry_dir = heapq.heappop(hq)
            room_label = room_map_dict[pos]
            room_cost = room_costs[room_label]
            for exit_dir in Dirs:
                if exit_dir == entry_dir:
                    continue
                dir_combo = dir_combination(entry_dir, exit_dir)
                if dir_combo in room_cost:
                    # Traverse room
                    new_cost = cost + room_cost[dir_combo]
                    if ends.get(pos) == exit_dir:
                        # Found a possible exit
                        route_cost_combo = dir_combination(start_dir, exit_dir)
                        route_costs[route_cost_combo] = min(new_cost, route_costs.get(route_cost_combo, math.inf))
                    else:
                        # Not an exit, traverse into the next room if there is one
                        new_pos = (pos[0] + exit_dir.value[0], pos[1] + exit_dir.value[1])
                        if new_pos in room_map_dict:
                            new_entry_dir = REVERSE_DIRS[exit_dir]
                            new_cost += 1
                            n += 1
                            heapq.heappush(hq, [new_cost, n, new_pos, new_entry_dir])
    return route_costs



def solve_part1(rooms):
    # For each mundane room identify the cost of traversing each path (N,S,E,W)
    base_room_costs = {
        # Path: move any direction for cost 0
        ".": {dir_combination(_dir1, _dir2): 0 for _dir1, _dir2 in itertools.combinations(Dirs, 2)},
        # wall: can't move
        "#": {},
    }
    room_costs = {}
    for room_name, (_, room_mundane) in rooms.items():
        room_costs[room_name] = compute_room_paths(room_mundane, base_room_costs)

    # Recurse
    for _ in range(LEVELS + 1):
        new_room_costs = {}
        for room_name, (room_map_recurse, _) in rooms.items():
            new_room_costs[room_name] = compute_room_paths(room_map_recurse, room_costs)
        room_costs = new_room_costs

    return room_costs[START_ROOM].get("EW")


def main():
    args = parse_args()
    rooms = parse_input(args)

    log.always("Part 1:")
    result = solve_part1(rooms)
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
