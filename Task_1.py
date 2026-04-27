# -*- coding: utf-8 -*-
"""
Created on Mon Apr 27 17:21:54 2026

@author: DELL
"""

import time
import random

# ============================================================
# TASK tau1: Calculation of the product of large random numbers
# Execution time measurement: Min, Max, Q1, Q2, Q3, WCET
# ============================================================

MEASURE_COUNT = 1000      # Number of measurements
DIGIT_COUNT = 500         # Size of large numbers (in digits)

execution_times = []

print(f"Measuring {MEASURE_COUNT} executions with {DIGIT_COUNT}-digit numbers :\n")

for i in range(MEASURE_COUNT):
    # Generation of two large random numbers
    a = random.randint(10**(DIGIT_COUNT - 1), 10**DIGIT_COUNT - 1)
    b = random.randint(10**(DIGIT_COUNT - 1), 10**DIGIT_COUNT - 1)

    # Execution time measurement in nanoseconds
    start_time = time.perf_counter_ns()
    result = a * b
    end_time = time.perf_counter_ns()

    duration = end_time - start_time
    execution_times.append(duration)

# ---- Manual array sorting ----
n = len(execution_times)
for i in range(n):
    for j in range(i + 1, n):
        if execution_times[j] < execution_times[i]:
            execution_times[i], execution_times[j] = execution_times[j], execution_times[i]

# ---- Statistics calculation ----
def get_quartile(data, q):
    # Simple linear method
    pos = q / 100 * (len(data) - 1)
    low = int(pos)
    high = low + 1
    if high >= len(data):
        return data[-1]
    frac = pos - low
    return data[low] + frac * (data[high] - data[low])

minimum = execution_times[0]
maximum = execution_times[-1]
q1      = get_quartile(execution_times, 25)
q2      = get_quartile(execution_times, 50)
q3      = get_quartile(execution_times, 75)

# WCET = Worst Case Execution Time (maximum observed value)
wcet = maximum

print(f"  Number of measurements: {MEASURE_COUNT}")
print(f"  Number size: {DIGIT_COUNT} digits")
print(f"  Min  : {minimum:>12.0f} ns")
print(f"  Q1   : {q1:>12.0f} ns")
print(f"  Q2   : {q2:>12.0f} ns  (median)")
print(f"  Q3   : {q3:>12.0f} ns")
print(f"  Max  : {maximum:>12.0f} ns")
print(f"  WCET (C1) : {wcet:>10.0f} ns")
print(f"  WCET (C1) : {wcet/1e6:>10.3f} ms")

# C1 value to be used in scheduling (rounded up to the next ms)
C1 = wcet
