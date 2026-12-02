#!/usr/bin/env python3
import collections
import math
import sys
import traceback

from common.utils import *


def parse_input(args):
    data = list(read_list_int(args.input))
    return data


def solve_part1(data):
    counts = collections.Counter(data)
    return math.prod([v for v, _ in counts.most_common(3)])


def solve_part2(data):
    counts = collections.Counter(data)
    return math.prod([v for v, _ in counts.most_common()[-3:]])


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
