#!/usr/bin/env python3

import sys
import traceback

from common.utils import *


PATTERN = "roygbv"
# REVERSE_PATTERN = "".join(reversed(PATTERN))


def parse_input(args):
    with open(args.input) as f:
        return f.read().strip()


def distance(from_pos, to_pos):
    # Calculate the distance from from_pos to to_pos
    from_index = PATTERN.index(from_pos)
    to_index = PATTERN.index(to_pos)
    result = (to_index - from_index - 1) % len(PATTERN) + 1
    return result


def solve_part1(data):
    result = 0
    pos = PATTERN[0]
    for next_pos in data:
        result += distance(pos, next_pos)
        pos = next_pos
    return result


def furthest_steps(pos):
    # Calculate the furthest possible step from pos
    index = PATTERN.index(pos)
    return reversed(PATTERN[index + 1:] + PATTERN[:index + 1])


def solve_part2(data):
    steps = list(data)
    result = 0
    pos = PATTERN[0]
    while steps:
        for next_pos in furthest_steps(pos):
            if next_pos in steps:
                steps.remove(next_pos)
                result += distance(pos, next_pos)
                pos = next_pos
                break
    return result


def main():
    args = parse_args()
    data = parse_input(args)

    log.always("Part 1:")
    result = solve_part1(data)
    log.always(result)

    log.always("Part 2:")
    result = solve_part2(data)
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
