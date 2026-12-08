#!/usr/bin/env python3
import collections
import enum
import re
import sys
import traceback

import numpy as np

from common.utils import *


RE_ABSOLUTE = re.compile(r"(?P<node>\S+) is at (?P<x>\d+),(?P<y>\d+)")
RE_RELATIVE = re.compile(r"(?P<node>\S+) is (?P<x>[+-]\d+),(?P<y>[+-]\d+) from (?P<node_b>\S+)")
RE_BETWEEN = re.compile(r"(?P<node>\S+) is between (?P<node_b>\S+) and (?P<node_c>\S+)")

TARGET_PART1 = "SHOVEL"
TARGET_PART2 = "X"


class RuleType(enum.StrEnum):
    ABSOLUTE = enum.auto()
    RELATIVE = enum.auto()
    BETWEEN = enum.auto()


def parse_input(args):
    nodes = set()
    rules = []
    for line in read_lines(args.input):
        if match := re.fullmatch(RE_ABSOLUTE, line):
            node = match.group("node")
            nodes.add(node)
            rules.append([RuleType.ABSOLUTE, [node, int(match.group("x")), int(match.group("y"))]])
        elif match := re.fullmatch(RE_RELATIVE, line):
            node = match.group("node")
            node_b = match.group("node_b")
            nodes.update({node, node_b})
            rules.append([RuleType.RELATIVE, [node, node_b, int(match.group("x")), int(match.group("y"))]])
        elif match := re.fullmatch(RE_BETWEEN, line):
            node = match.group("node")
            node_b = match.group("node_b")
            node_c = match.group("node_c")
            nodes.update({node, node_b, node_c})
            rules.append([RuleType.BETWEEN, [node, node_b, node_c]])
        else:
            log.error(f"Unknown line format: {line}")
    return rules, nodes


def solve_part1(rules):
    # Dumb iterative solution, kept for posterity
    points = {}
    rules_relative = collections.defaultdict(list)
    rules_between = collections.defaultdict(list)

    all_nodes = set()
    pending = set()

    for rule_type, rule_params in rules:
        if rule_type == RuleType.ABSOLUTE:
            # print(f"ABSOLUTE: {line}")
            node, x, y = rule_params
            points[node] = [x, y]
            pending.add(node)
            all_nodes.add(node)
        elif rule_type == RuleType.RELATIVE:
            node, node_b, dx, dy = rule_params
            rules_relative[node_b].append([node, dx, dy])
            all_nodes.add(node)
        elif rule_type == RuleType.BETWEEN:
            # print(f"BETWEEN: {line}")
            node, node_b, node_c = rule_params
            rules_between[node_b].append([node, node_b, node_c])
            rules_between[node_c].append([node, node_b, node_c])
            all_nodes.add(node)

    while pending:
        node_from = pending.pop()
        # relative rules can all be solved
        for [node, dx, dy] in rules_relative[node_from]:
            from_x, from_y = points[node_from]
            x = from_x + dx
            y = from_y + dy
            points[node] = [x, y]
            pending.add(node)
        # between rules may be able to be solved
        for [node, node_b, node_c] in rules_between[node_from]:
            if node_b in points and node_c in points:
                x1, y1 = points[node_b]
                x2, y2 = points[node_c]
                points[node] = [(x1 + x2) / 2, (y1 + y2) / 2]
                pending.add(node)

    target = points.get(TARGET_PART1)
    if target is not None:
        return f"{int(target[0])},{int(target[1])}"
    return None


def solve_part2(rules, nodes):
    # Numpy linalg solution
    node_names = sorted(nodes)

    num_equations = len(rules)
    num_locations = len(node_names)

    coefficient_matrix = np.zeros((num_equations, num_locations), dtype=np.float64)
    rhs_x = np.zeros(num_equations, dtype=np.float64)
    rhs_y = np.zeros(num_equations, dtype=np.float64)

    for i, (rule_type, rule_params) in enumerate(rules):
        if rule_type == RuleType.ABSOLUTE:
            node, x, y = rule_params
            coefficient_matrix[i, node_names.index(node)] = 1.0
            rhs_x[i] = x
            rhs_y[i] = y
        elif rule_type == RuleType.RELATIVE:
            node, node_b, dx, dy = rule_params
            coefficient_matrix[i, node_names.index(node)] = 1.0
            coefficient_matrix[i, node_names.index(node_b)] = -1.0
            rhs_x[i] = dx
            rhs_y[i] = dy
        elif rule_type == RuleType.BETWEEN:
            node, node_b, node_c = rule_params
            coefficient_matrix[i, node_names.index(node)] = 2.0
            coefficient_matrix[i, node_names.index(node_b)] = -1.0
            coefficient_matrix[i, node_names.index(node_c)] = -1.0


    # Solve coefficient_matrix * solved_x = rhs_x (and same for y)
    solved_x, _, _, _ = np.linalg.lstsq(coefficient_matrix, rhs_x, rcond=None)
    solved_y, _, _, _ = np.linalg.lstsq(coefficient_matrix, rhs_y, rcond=None)

    if TARGET_PART2 in node_names:
        target_index = node_names.index(TARGET_PART2)
        return f"{int(round(solved_x[target_index]))},{int(round(solved_y[target_index]))}"
    return None


def main():
    args = parse_args()
    rules, nodes = parse_input(args)

    log.always("Part 1:")
    result = solve_part1(rules)
    log.always(result)

    log.always("Part 2:")
    result = solve_part2(rules, nodes)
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
