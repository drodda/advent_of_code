#!/usr/bin/env python3
import itertools
import math
import re
import sys
import traceback

from common.utils import *


def parse_input(args):
    buttons = []
    with open(args.input) as f:
        for button in f.read().strip().split(" "):
            if not button.startswith("[") or not button.endswith("]"):
                log.error(f"Invalid button: {button}")
            buttons.append(button[1:-1])
    return buttons


def evaluate(value, button):
    if button == "bksp":
        if value == 0:
            return 0
        return math.floor(value / 10)
    if button == "oct":
        return int(f"{value:0o}")
    if re.fullmatch(r"[0-9]", button):
        return value * 10 + int(button)
    if re.fullmatch(r"\*[0-9]", button):
        n = int(button[1])
        return value * n
    if re.fullmatch(r"/[0-9]", button):
        n = int(button[1])
        return math.floor(value / n)
    if re.fullmatch(r"[0-9]->[0-9]", button):
        n1 = button[0]
        n2 = button[3]
        return int(str(value).replace(n1, n2))
    log.error(f"Invalid button: {button}")
    return value


def solve_part1(buttons):
    results = {0}
    possible_values = set(results)
    for i in range(3):
        new_possible_values = set()
        for button in buttons:
            for value in possible_values:
                new_possible_values.add(evaluate(value, button))
        results.update(new_possible_values)
        possible_values = new_possible_values
    return sum(results)


def solve_part2(buttons):
    results = {0}
    new_possible_values = set(results)
    while new_possible_values:
        value = new_possible_values.pop()
        for button in buttons:
            new_value = evaluate(value, button)
            if len(str(new_value)) > 4:
                # Value is too large, ignore it
                continue
            if new_value not in results:
                new_possible_values.add(new_value)
                results.add(new_value)
    return sum(results)


def main():
    args = parse_args()
    buttons = parse_input(args)

    log.always("Part 1:")
    result = solve_part1(buttons)
    log.always(result)

    log.always("Part 2:")
    result = solve_part2(buttons)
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
