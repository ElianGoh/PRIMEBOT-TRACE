"""Paired, deterministic grid experiments for TRACE. No sensors or user data."""
import csv
import json
import random
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path

SEED = 20261215
COUNT = 240
WIDTH, HEIGHT = 11, 9
START = (5, 4)
SLOTS = ((2, 1), (8, 1), (2, 7), (8, 7), (3, 3), (7, 5))
BUDGET = 5
POLICIES = ("fixed", "nearest", "active", "active-confirm")
NEIGHBORS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def scenes(seed):
    rng = random.Random(seed)
    kinds = ("unchanged", "moved", "cluttered", "missing")
    walls = {(5, y) for y in (0, 1, 2, 6, 7, 8)}
    cells = sorted({(x, y) for x in range(WIDTH) for y in range(HEIGHT)}
                   - walls - {START} - set(SLOTS))
    for index in range(COUNT):
        kind = kinds[index % len(kinds)]
        old = rng.choice(SLOTS)
        alternatives = [slot for slot in SLOTS if slot != old]
        actual = old if kind == "unchanged" else rng.choice(alternatives)
        if kind == "missing":
            actual = None
        remaining = [slot for slot in alternatives if slot != actual]
        decoys = rng.sample(remaining, 2 if kind == "cluttered" else 1)
        obstacles = walls | set(rng.sample(cells, 16 if kind == "cluttered" else 7))
        yield {
            "index": index, "kind": kind, "old": old, "actual": actual,
            "decoys": decoys, "obstacles": obstacles,
        }


def routes(origin, obstacles):
    paths = {origin: [origin]}
    queue = deque([origin])
    while queue:
        x, y = current = queue.popleft()
        for dx, dy in NEIGHBORS:
            point = (x + dx, y + dy)
            if 0 <= point[0] < WIDTH and 0 <= point[1] < HEIGHT:
                if point not in obstacles and point not in paths:
                    paths[point] = paths[current] + [point]
                    queue.append(point)
    return paths


def visible(view, slot, obstacles):
    dx, dy = slot[0] - view[0], slot[1] - view[1]
    if dx * dx + dy * dy > 17:
        return False
    # Sample the segment inside the grid, at eight substeps per grid unit.
    steps = max(abs(dx), abs(dy)) * 8
    for step in range(1, steps):
        point = (round(Fraction(view[0] * steps + dx * step, steps)),
                 round(Fraction(view[1] * steps + dy * step, steps)))
        if point in obstacles:
            return False
    return True


def simulate(scene, seed, policy, coverage, path_cache):
    location = START
    visits = set()
    scores = dict.fromkeys(SLOTS, 0)
    counts = dict.fromkeys(SLOTS, 0)
    positive = dict.fromkeys(SLOTS, 0)
    total_distance = 0
    events = []
    choice = None

    for _ in range(BUDGET):
        paths = path_cache[location]
        candidates = [view for view in paths if view not in visits and coverage[view]]
        if policy == "fixed":
            candidates = [START] if not visits else []
        if not candidates:
            break
        if policy.startswith("active"):
            def rank(view):
                gain = sum((3 if scores[s] > 0 else 0) + Fraction(3, 1 + counts[s])
                           for s in coverage[view])
                return gain / (2 + len(paths[view])), -len(paths[view]), view
            view = max(candidates, key=rank)
        else:
            view = min(candidates, key=lambda v: (len(paths[v]), v))
        route = paths[view]
        visits.add(view)
        total_distance += len(route) - 1
        location = view
        readings = []
        for slot in coverage[view]:
            counts[slot] += 1
            rng = random.Random(f"{seed}/{scene['index']}/{view}/{slot}")
            chance = .88 if slot == scene["actual"] else .40 if slot in scene["decoys"] else .06
            found = rng.random() < chance
            scores[slot] += 1 if found else -1
            positive[slot] += int(found)
            readings.append({"slot": slot, "match": found})
        events.append({"view": view, "route": route, "observations": readings})
        candidates = [slot for slot in SLOTS if scores[slot] > 0 and
                      (positive[slot] >= 2 if policy == "active-confirm" else True)]
        if candidates:
            ranked = sorted(candidates, key=lambda s: (-scores[s], s))
            if len(ranked) == 1 or scores[ranked[0]] > scores[ranked[1]]:
                choice = ranked[0]
                break

    actual = scene["actual"]
    asked = choice is None and not (
        policy == "active-confirm" and actual_absence_supported(counts, positive)
    )
    return {
        "policy": policy, "chosen": choice, "distance": total_distance,
        "views": len(events), "readings": sum(counts.values()),
        "correct_location": choice is not None and choice == actual,
        "false_location": choice is not None and choice != actual,
        "asked_user": asked, "unconfirmed": choice is None,
        "events": events,
    }


def actual_absence_supported(counts, positive):
    # Policy sees only simulated observations. Defer quietly after broad negative coverage.
    return min(counts.values()) >= 1 and sum(positive.values()) == 0


def main():
    output = Path(__file__).resolve().parent / "results"
    output.mkdir(exist_ok=True)
    totals = defaultdict(list)
    with (output / "episodes.jsonl").open("w", encoding="utf-8", newline="\n") as records:
        for scene in scenes(SEED):
            obstacles = scene["obstacles"]
            path_cache = {view: routes(view, obstacles) for view in routes(START, obstacles)}
            coverage = {view: [slot for slot in SLOTS if visible(view, slot, obstacles)]
                        for view in path_cache}
            for policy in POLICIES:
                result = simulate(scene, SEED, policy, coverage, path_cache)
                totals[(policy, "all")].append(result)
                totals[(policy, scene["kind"])].append(result)
                row = {**scene, **result, "seed": SEED, "obstacles": sorted(obstacles)}
                records.write(json.dumps(row, separators=(",", ":")) + "\n")

    schema = ("policy", "scenario", "episodes", "located", "false_location", "asked",
              "unconfirmed", "avg_distance", "avg_views", "avg_readings")
    with (output / "summary.csv").open("w", encoding="utf-8", newline="") as results:
        writer = csv.writer(results, lineterminator="\n")
        writer.writerow(schema)
        for (policy, subset), rows in sorted(totals.items()):
            n = len(rows)
            sums = [sum(row[key] for row in rows) for key in
                    ("correct_location", "false_location", "asked_user", "unconfirmed")]
            means = [round(sum(row[key] for row in rows) / n, 3)
                     for key in ("distance", "views", "readings")]
            writer.writerow((policy, subset, n, *sums, *means))


if __name__ == "__main__":
    main()
