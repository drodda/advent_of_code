#!/usr/bin/env python3
import math
import sys
import traceback

from common.utils import *


def parse_input(args):
    lines = list(read_lines(args.input))
    seed = lines[0].removeprefix("Seed: ")
    start = int(lines[1].removeprefix("Password start: "))
    length = int(lines[2].removeprefix("Password length: "))
    return seed, start, length


def solve_part1(data):
    # Solve the dumb way, kept for posterity
    password, start, length = data
    n = 1
    while len(password) < (start + length - 1):
        password = password + password[n - 1: 2 * n - 1][::-1]
        n += 1
    return password[(start - 1):(start + length - 1)]


def get_char_at(seed, index):
    while index >= len(seed):
        offset = index - len(seed)
        # Calculate the step that produced index
        # Solve for offset = n * (n + 1) / 2
        n = (-1 + math.isqrt(1 + 8 * offset)) // 2 + 1
        # Calculate the offset inside the nth block
        block_offset = offset - (n * (n - 1) // 2)
        # Calculate where that character came from
        index = 2 * (n - 1) - block_offset
    return seed[index]


def solve_part2(data):
    seed, start, length = data
    start += 100000000000000

    result = ""
    for i in range(start - 1, start + length - 1):
        result += get_char_at(seed, i)
    return result


def main():
    args = parse_args()
    data = parse_input(args)
    print(data)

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
