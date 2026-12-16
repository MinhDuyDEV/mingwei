#!/usr/bin/env python3
"""Exhaustive finite model: one durable finish, one watch, one read, reliable future notices."""

import argparse
import json


def observed(order):
    done = watching = notified = seen = False
    for event in order:
        if event == "finish":
            done, notified = True, watching
        elif event == "watch":
            watching = True
        elif event == "read":
            seen = done
    return notified or seen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("read-first", "watch-first"))
    mode = parser.parse_args().mode
    actions = ["read", "watch"] if mode == "read-first" else ["watch", "read"]
    orders = [actions[:i] + ["finish"] + actions[i:] for i in range(len(actions) + 1)]
    lost = [order for order in orders if not observed(order)]
    print(json.dumps({"mode": mode, "orders": len(orders), "lost": lost}))
    return 1 if lost else 0


if __name__ == "__main__":
    raise SystemExit(main())
