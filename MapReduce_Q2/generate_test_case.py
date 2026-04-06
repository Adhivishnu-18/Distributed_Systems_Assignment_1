import random
import os
import sys
# --- Configuration ---
NUM_POINTS = 20000
NUM_CENTERS = 25
COORD_MIN = 0.0
COORD_MAX = 1000.0
# Standard deviation for points within a cluster. A smaller value creates tighter, more distinct clusters.
CLUSTER_STD_DEV = 60.0

# --- Output Files ---
POINTS_FILE = 'points.txt'
# This file provides the starting points for your algorithm and will be overwritten by it.
INITIAL_CENTERS_FILE = 'centers.txt'
# This file contains the "correct" answer for comparison after your script runs.
CORRECT_CENTERS_FILE = 'correct_centers.txt'


def write_points_to_file(filename, points):
    try:
        with open(filename, 'w') as f:
            for p in points:
                f.write(f"{p[0]} {p[1]} {p[2]}\n")
    except IOError as e:
        print(f"Error writing to file {filename}: {e}")


def generate_test_case_with_solution():
    true_centers = []
    for _ in range(NUM_CENTERS):
        x = random.uniform(COORD_MIN, COORD_MAX)
        y = random.uniform(COORD_MIN, COORD_MAX)
        z = random.uniform(COORD_MIN, COORD_MAX)
        true_centers.append((x, y, z))

    write_points_to_file(CORRECT_CENTERS_FILE, true_centers)

    all_points = []
    points_per_cluster = NUM_POINTS // NUM_CENTERS
    for center in true_centers:
        for _ in range(points_per_cluster):
            px = random.gauss(center[0], CLUSTER_STD_DEV)
            py = random.gauss(center[1], CLUSTER_STD_DEV)
            pz = random.gauss(center[2], CLUSTER_STD_DEV)
            all_points.append((px, py, pz))
    
    while len(all_points) < NUM_POINTS:
        center = random.choice(true_centers)
        px = random.gauss(center[0], CLUSTER_STD_DEV)
        py = random.gauss(center[1], CLUSTER_STD_DEV)
        pz = random.gauss(center[2], CLUSTER_STD_DEV)
        all_points.append((px, py, pz))

    random.shuffle(all_points)
    write_points_to_file(POINTS_FILE, all_points)
    initial_centers = random.sample(all_points, NUM_CENTERS)
    write_points_to_file(INITIAL_CENTERS_FILE, initial_centers)


if __name__ == "__main__":
    if len(sys.argv) > 3:
        print("This script does not take any arguments. It generates its own test case.")
        sys.exit(1)
    NUM_CENTERS = int(sys.argv[1])
    NUM_POINTS = int(sys.argv[2])
    print(NUM_CENTERS)
    print(NUM_POINTS)

    generate_test_case_with_solution()

