# -*- coding: utf-8 -*-
"""
Created on Mon Apr 27 17:25:04 2026

@author: DELL
"""

import math

# ============================================================
# NON-PREEMPTIVE SCHEDULING - Task Set
# Schedulability + Optimal Schedule (min waiting time)
# + Schedule with τ5 allowed to miss a deadline
# ============================================================

# ---- Task Definition ----
# (name, WCET, period/deadline)

C1 = 0.005

tasks = [
    {"name": "tau1", "C": C1, "T": 10, "D": 10},
    {"name": "tau2", "C": 3,  "T": 10, "D": 10},
    {"name": "tau3", "C": 2,  "T": 20, "D": 20},
    {"name": "tau4", "C": 2,  "T": 20, "D": 20},
    {"name": "tau5", "C": 2,  "T": 40, "D": 40},
    {"name": "tau6", "C": 2,  "T": 40, "D": 40},
    {"name": "tau7", "C": 3,  "T": 80, "D": 80},
]

# ============================================================
# STEP 1: Schedulability Analysis (Utilization Test)
# ============================================================

print("=" * 55)
print("    STEP 1: SCHEDULABILITY ANALYSIS")
print("=" * 55)

total_U = 0
for t in tasks:
    u = t["C"] / t["T"]
    total_U += u
    print(f"  {t['name']} : U = {t['C']}/{t['T']} = {u:.4f}")

print(f"\n  Total Utilization U = {total_U:.4f}")

if total_U <= 1.0:
    print("  → Schedulable (U ≤ 1) ✓")
else:
    print("  → NOT schedulable (U > 1) ✗")
    exit()

# ============================================================
# STEP 2: Hyperperiod Calculation
# ============================================================

def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def lcm(a, b):
    return a * b // gcd(a, b)

H = 1
for t in tasks:
    H = lcm(H, t["T"])

print(f"\n  Hyperperiod H = {H} ms")

# ============================================================
# STEP 3: Generation of all jobs over [0, H]
# ============================================================

jobs = []
for t in tasks:
    k = 0
    arrival = 0
    while arrival < H:
        jobs.append({
            "task": t["name"],
            "C": t["C"],
            "D": t["D"],
            "arrival": arrival,
            "deadline": arrival + t["D"],
            "id": f"{t['name']}_j{k}"
        })
        arrival += t["T"]
        k += 1

print(f"\n  Total number of jobs over H: {len(jobs)}")

# ============================================================
# STEP 4: Non-preemptive Scheduling Algorithm
# Non-preemptive EDF (Earliest Deadline First) Strategy
# → Minimizes global waiting time and maximizes idle gaps
#
# Complexity: O(n * log(n)) where n = total number of jobs
# ============================================================

def schedule_jobs(jobs_input, scenario_name):
    # Copy jobs
    remaining_jobs = [dict(j) for j in jobs_input]
    
    schedule = []          # List of scheduled jobs
    current_time = 0       # Current clock
    idle_time = 0          # CPU idle time
    total_waiting = 0      # Sum of waiting times

    while remaining_jobs:
        # Jobs available at the current time (arrived)
        available = [j for j in remaining_jobs if j["arrival"] <= current_time]

        if not available:
            # No job available → skip to the next arrival
            next_arrival = min(j["arrival"] for j in remaining_jobs)
            idle_time += next_arrival - current_time
            current_time = next_arrival
            continue

        # EDF Selection: job with the closest deadline
        available.sort(key=lambda j: j["deadline"])
        job = available[0]
        remaining_jobs.remove(job)

        # Waiting time for this job
        waiting = current_time - job["arrival"]
        total_waiting += waiting

        end_time = current_time + job["C"]
        schedule.append({
            "id": job["id"],
            "task": job["task"],
            "start": current_time,
            "end": end_time,
            "deadline": job["deadline"],
            "waiting": waiting,
            "missed": end_time > job["deadline"]
        })

        current_time = end_time

    # Remaining idle time until H
    if current_time < H:
        idle_time += H - current_time

    # Display results
    print(f"\n{'=' * 55}")
    print(f"    SCHEDULE: {scenario_name}")
    print(f"{'=' * 55}")
    print(f"  {'Job':<12} {'Start':>6} {'End':>6} {'Deadline':>9} {'Wait':>8} {'Missed':>6}")
    print(f"  {'-'*50}")

    missed_deadlines = 0
    for s in schedule:
        flag = "✗" if s["missed"] else "✓"
        if s["missed"]:
            missed_deadlines += 1
        print(f"  {s['id']:<12} {s['start']:>6} {s['end']:>6} {s['deadline']:>9} {s['waiting']:>8} {flag:>6}")

    print(f"\n  Total Waiting Time  : {total_waiting} ms")
    print(f"  Total Idle Time     : {idle_time} ms")
    print(f"  Missed Deadlines    : {missed_deadlines}")
    print(f"  Idle Verification   : Waiting ↑ ↔ Idle ↑ (max waiting = {total_waiting})")

    return total_waiting, idle_time

# ============================================================
# STEP 5: Response Time Analysis
# Rn_ij = C + max(R(n-1) - (a_n - a(n-1)), 0)
# ============================================================

def run_response_time_analysis(schedule):
    print(f"\n{'=' * 55}")
    print("    STEP 5: RESPONSE TIME ANALYSIS")
    print(f"{'=' * 55}")
    print(f"  Formula: R_n = C + max(R_(n-1) - (a_n - a_(n-1)), 0)")
    print(f"  {'Job':<12} {'C':>4} {'Arrival':>8} {'R_n':>8} {'Deadline':>9} {'OK':>5}")
    print(f"  {'-'*50}")

    from collections import defaultdict
    groups = defaultdict(list)
    for s in schedule:
        groups[s["task"]].append(s)

    for task_name, sjobs in sorted(groups.items()):
        R_prev = None
        a_prev = None
        for s in sjobs:
            arrival = s["start"] - s["waiting"]
            C = s["end"] - s["start"]
            if R_prev is None:
                R_n = C
            else:
                R_n = C + max(R_prev - (arrival - a_prev), 0)
            ok = "✓" if R_n <= s["deadline"] - arrival else "✗"
            print(f"  {s['id']:<12} {C:>4} {arrival:>8} {R_n:>8.1f} {s['deadline']:>9} {ok:>5}")
            R_prev = R_n
            a_prev = arrival

# ============================================================
# SCENARIO EXECUTION
# ============================================================

# Scenario 1: Normal Schedule (all deadlines met)
def get_detailed_schedule(jobs_input):
    remaining_jobs = [dict(j) for j in jobs_input]
    schedule = []
    current_time = 0

    while remaining_jobs:
        available = [j for j in remaining_jobs if j["arrival"] <= current_time]
        if not available:
            next_arrival = min(j["arrival"] for j in remaining_jobs)
            current_time = next_arrival
            continue
        available.sort(key=lambda j: j["deadline"])
        job = available[0]
        remaining_jobs.remove(job)
        waiting = current_time - job["arrival"]
        end_time = current_time + job["C"]
        schedule.append({
            "id": job["id"],
            "task": job["task"],
            "start": current_time,
            "end": end_time,
            "deadline": job["deadline"],
            "waiting": waiting,
            "missed": end_time > job["deadline"]
        })
        current_time = end_time
    return schedule

wait1, idle1 = schedule_jobs(jobs, "Non-preemptive EDF (Normal)")
sched1 = get_detailed_schedule(jobs)

# Response Time Analysis for Scenario 1
print(f"\n{'=' * 55}")
print("    RESPONSE TIME ANALYSIS (Normal Scenario)")
print(f"{'=' * 55}")
print(f"  Formula: R_n = C + max(R_(n-1) - (a_n - a_(n-1)), 0)")
print(f"  {'Job':<12} {'C':>4} {'Arrival':>8} {'R_n':>8} {'D_abs':>9} {'R≤D':>5}")
print(f"  {'-'*50}")

from collections import defaultdict
groups1 = defaultdict(list)
for s in sched1:
    groups1[s["task"]].append(s)

for task_name in sorted(groups1.keys()):
    sjobs = groups1[task_name]
    R_prev = None
    a_prev = None
    for s in sjobs:
        arrival = s["start"] - s["waiting"]
        C = s["end"] - s["start"]
        if R_prev is None:
            R_n = C
        else:
            R_n = C + max(R_prev - (arrival - a_prev), 0)
        ok = "✓" if (arrival + R_n) <= s["deadline"] else "✗"
        print(f"  {s['id']:<12} {C:>4} {arrival:>8} {R_n:>8.1f} {s['deadline']:>9} {ok:>5}")
        R_prev = R_n
        a_prev = arrival

# ============================================================
# SCENARIO 2: τ5 can miss ONE deadline
# Strategy: We remove the first occurrence of τ5 to release slack
# ============================================================

print(f"\n{'=' * 55}")
print("    SCENARIO 2: τ5 can miss 1 deadline")
print(f"{'=' * 55}")
print("  Strategy: removing job τ5_j0 (first job of τ5)")
print("  to further minimize global total waiting time.\n")

# Jobs without τ5_j0
jobs_scenario2 = [j for j in jobs if j["id"] != "tau5_j0"]
wait2, idle2 = schedule_jobs(jobs_scenario2, "Non-preemptive EDF (τ5 misses 1 deadline)")

print(f"\n{'=' * 55}")
print("    SCENARIO COMPARISON")
print(f"{'=' * 55}")
print(f"  {'Scenario':<35} {'Waiting':>8} {'Idle':>8}")
print(f"  {'-'*52}")
print(f"  {'Normal (0 missed deadline)':<35} {wait1:>8} {idle1:>8}")
print(f"  {'τ5 misses 1 deadline':<35} {wait2:>8} {idle2:>8}")
print(f"\n  → Reduction in waiting time: {wait1 - wait2} ms")
print(f"  → Gain in idle time       : {idle2 - idle1} ms")
print()