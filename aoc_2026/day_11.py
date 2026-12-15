#!/usr/bin/env python3
import operator
import re
import sys
import traceback

from common.utils import *


def parse_input(args):
    lines = list(read_lines(args.input))
    return lines


OPERATORS = {
    "+": operator.add,
    "-": operator.sub,
    ">": operator.gt,
    "<": operator.lt,
}

REVERSE_OPERATORS = {
    "+": operator.sub,
    "-": operator.add,
}


def eval_name(name, acc):
    if name == "acc":
        return acc
    return int(name)


def compute(acc, line):
    action = line
    if " if " in line:
        action, condition = line.split(" if ")
        match = re.fullmatch(r"acc ([<>]) (-?\d+)", condition)
        if not match:
            log.error(f"'{line}': invalid condition '{condition}'")
            return acc
        sym, val = match.groups()
        if not OPERATORS[sym](acc, int(val)):
            return acc
    match = re.fullmatch(r"acc = (acc|-?[\d]+) ([+-]) (acc|-?[\d]+)", action)
    if not match:
        log.error(f"'{action}': invalid action")
        return acc
    v1, sym, v2 = match.groups()
    return OPERATORS[sym](eval_name(v1, acc), eval_name(v2, acc))


def solve_part1(lines):
    acc = 2026
    for line in lines:
        acc = compute(acc, line)
    return acc


def reverse_compute(output_low, output_high, line):
    action = line
    condition = None
    if " if " in line:
        action, condition = line.split(" if ")

    match = re.fullmatch(r"acc = (acc|-?[\d]+) ([+-]) (acc|-?[\d]+)", action)
    if not match:
        raise ValueError(f"'{action}': invalid action")
    v1, sym, v2 = match.groups()
    if v1 == "acc":
        # output = input +/- v2 -> input = output -/+ v2
        input_low = REVERSE_OPERATORS[sym](output_low, int(v2))
        input_high = REVERSE_OPERATORS[sym](output_high, int(v2))
    elif sym == "+":
        # output = v1 + input -> input = output - v1
        input_low = output_low - int(v1)
        input_high = output_high - int(v1)
    else:
        # output = v1 - input -> input = v1 - output
        input_low = int(v1) - output_high
        input_high = int(v1) - output_low

    # Check if the condition applies
    if condition is None:
        yield input_low, input_high
    else:
        match = re.fullmatch(r"acc ([<>]) (-?\d+)", condition)
        if not match:
            raise ValueError(f"'{line}': invalid condition '{condition}'")
        sym, val = match.groups()
        guard_val = int(val)
        if sym == "<":
            # Guard True (input < guard_val): action ran, so input must be in [input_low, input_high]
            yield input_low, min(input_high, guard_val - 1)
            # Guard False (input >= guard_val): action skipped, so input == output in [output_low, output_high]
            yield max(output_low, guard_val), output_high
        else:
            # Guard True (input > guard_val): action ran, so input must be in [input_low, input_high]
            yield max(input_low, guard_val + 1), input_high
            # Guard False (input <= guard_val): action skipped, so input == output in [output_low, output_high]
            yield output_low, min(output_high, guard_val)


def merge_ranges(ranges):
    merged_ranges = []
    ranges = sorted([(low, high) for (low, high) in ranges if low <= high])
    if len(ranges) == 0:
        return []
    prev_low, prev_high = ranges[0]
    for low, high in ranges[1:]:
        if low <= prev_high + 1:
            # Overlapping range: extend
            prev_high = max(prev_high, high)
        else:
            # New range
            merged_ranges.append((prev_low, prev_high))
            prev_low = low
            prev_high = high
    merged_ranges.append((prev_low, prev_high))
    return merged_ranges


def solve_part2(lines):
    outputs = [(2026, 2026), ]  # Range of valid solutions (min, max)
    for i, line in enumerate(reversed(lines)):
        new_outputs = []
        for output_low, output_high in outputs:
            new_outputs.extend(reverse_compute(output_low, output_high, line))
        outputs = merge_ranges(new_outputs)
    return sum(high - low + 1 for low, high in outputs)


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
