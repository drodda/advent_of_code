#!/usr/bin/env python3
import itertools
import sys
import traceback

from common.utils import *


def parse_input(args):
    data = list(read_lines(args.input))
    return data


def min_barcode_len(barcode):
    for i in range(1, len(barcode)):
        sequence = ["?"] * i
        valid = True
        for chunk in itertools.batched(barcode, i):
            for j, color in enumerate(chunk):
                if color == "?":
                    # wildcard: can be any color
                    continue
                if sequence[j] == "?":
                    sequence[j] = color
                elif sequence[j] != color:
                    valid = False
                    break
            if not valid:
                break
        if valid:
            log.info(f"Shortest pattern for {barcode}: {''.join(sequence)}")
            return i
    return len(barcode)


def solve_part1(lines):
    result = 0
    for line in lines:
        result += min_barcode_len(line)
    return result


def solve_part2(lines):
    return min_barcode_len("".join(lines))


def main():
    args = parse_args()
    lines = parse_input(args)

    log.always("Part 1:")
    result = solve_part1(lines)
    log.always(result)

    log.always("Part 2:")
    result = solve_part2(lines)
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
