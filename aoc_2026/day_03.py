#!/usr/bin/env python3
import itertools
import sys
import traceback

from common.utils import *


def parse_input(args):
    lines = list(read_lines(args.input))
    data = []
    for y, line in enumerate(lines):
        for x, c in enumerate(line):
            if c == "#":
                # data.append([x, y])
                data.append(x + y * 1j)
    return data


def solve(data, cartesian_only=True):
    squares = set()
    for pt1, pt2 in itertools.combinations(data, 2):
        if cartesian_only:
            # Exclude squares that aren't parallel with x-axis
            if pt1.real != pt2.real:
                continue
        delta = pt2 - pt1
        pt3 = pt1 + delta * 1j
        pt4 = pt2 + delta * 1j
        if pt3 in data and pt4 in data:
            square = frozenset([pt1, pt2, pt3, pt4])
            if square not in squares:
                log.info(f"Square at {pt1} {pt2}  {pt3} {pt4}")
            squares.add(square)
    return len(squares)


def main():
    args = parse_args()
    data = parse_input(args)

    log.always("Part 1:")
    result = solve(data, cartesian_only=True)
    log.always(result)

    log.always("Part 2:")
    result = solve(data, cartesian_only=False)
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
