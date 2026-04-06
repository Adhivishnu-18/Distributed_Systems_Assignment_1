import multiprocessing
import os
import shutil
import sys
import time
import argparse
from typing import List, Tuple, Dict

Points3D = Tuple[float, float, float]

MAPPER_INPUT_DIR = "./mapper"
REDUCER_INPUT_DIR = "./reducer"
RESULT_DIR = "./results"
CENTER_FILE = "./centers.txt"
MAX_ITERATIONS = 30
NUM_CORES = 4

def setupDirectory(dir_path):
    if os.path.isdir(dir_path):
        shutil.rmtree(dir_path)
    os.makedirs(dir_path, exist_ok=True)

def readCenters(file_path):
    if not os.path.exists(file_path):
        return []
    
    centers = []
    with open(file_path, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 3:
                center = tuple(round(float(p), 2) for p in parts)
                centers.append(center)
    
    return centers

def readPoints(file_path):

    points = []
    indices = []
    with open(file_path, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 4:
                point = tuple(map(float, parts[:3]))
                points.append(point)
                indices.append(int(parts[3]))
    return points, indices

def partitioner(points_info, centers_file, output_dir, n_files):
    setupDirectory(output_dir)

    centers = readCenters(centers_file)
    points, indices = points_info

    chunk_size = (len(points) + n_files - 1) // n_files
    centers_str = " ".join(" ".join(map(str, center)) for center in centers)

    for i in range(n_files):
        start_index = i * chunk_size
        end_index = min(start_index + chunk_size, len(points))
        
        if start_index >= end_index:
            continue

        point_chunk = points[start_index:end_index]
        index_chunk = indices[start_index:end_index]

        points_str = " ".join(
            f"{p[0]} {p[1]} {p[2]} {idx}" for p, idx in zip(point_chunk, index_chunk)
        )

        output_file_path = os.path.join(output_dir, f"part_{i}.txt")
        with open(output_file_path, "w") as f:
            f.write(centers_str + "\n")
            f.write(points_str + "\n")

def mapper(input_file):
    with open(input_file, "r") as f:
        centers_line = f.readline().strip()
        points_line = f.readline().strip()

        centers = [
            tuple(map(float, centers_line.split()[i : i + 3]))
            for i in range(0, len(centers_line.split()), 3)
        ]
        points = [
            tuple(map(float, points_line.split()[i : i + 3]))
            for i in range(0, len(points_line.split()), 4)
        ]
        indices = [
            points_line.split()[i + 3] for i in range(0, len(points_line.split()), 4)
        ]

    output_lines = []
    for idx, pt in zip(indices, points):
        dist = 1e9 + 7
        nearest_center = None
        nearest_center_i = -1
        for i, ct in enumerate(centers):
            dx = pt[0] - ct[0]
            dy = pt[1] - ct[1]
            dz = pt[2] - ct[2]
            curr_dist = (
                dx * dx + dy * dy + dz * dz
            ) ** 0.5
            if curr_dist < dist:
                dist = curr_dist
                nearest_center = ct
                nearest_center_i = i
        output_lines.append(f"{nearest_center[0]} {nearest_center[1]} {nearest_center[2]} {nearest_center_i} {pt[0]} {pt[1]} {pt[2]} {idx}\n")

    with open(input_file, "w") as f:
        f.writelines(output_lines)


def distMappers(input_dir, n_cores):
    
    files_to_process = [
        os.path.join(input_dir, f) for f in os.listdir(input_dir) if os.path.isfile(os.path.join(input_dir, f))
    ]
    if not files_to_process:
        return
    with multiprocessing.Pool(processes=n_cores) as pool:
        pool.map(mapper, files_to_process)

def sorter(input_dir, output_dir, result_dir, n_cores):

    setupDirectory(output_dir)

    cluster_points = {}
    cluster_point_indices = {}

    mapper_files = [os.path.join(input_dir, f) for f in os.listdir(input_dir)]

    for file_path in mapper_files:
        with open(file_path, 'r') as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) != 8:
                    continue
                
                center_idx = int(float(parts[3]))
                point = tuple(map(float, parts[4:7]))
                point_idx = int(float(parts[7]))

                cluster_points.setdefault(center_idx, []).append(point)
                cluster_point_indices.setdefault(center_idx, []).append(point_idx)

    reducer_file_contents = {i: [] for i in range(n_cores)}

    for i, (center_idx, points) in enumerate(cluster_points.items()):
        target_file_index = i % n_cores
        points_str = " ".join(f"{p[0]} {p[1]} {p[2]}" for p in points)
        reducer_file_contents[target_file_index].append(points_str)

    for file_index, lines in reducer_file_contents.items():
        if not lines:
            continue
        output_file_path = os.path.join(output_dir, f"center_{file_index}.txt")
        with open(output_file_path, 'w') as f_out:
            f_out.write("\n".join(lines) + "\n")

    mapping_file_path = os.path.join(result_dir, "mapping.txt")
    with open(mapping_file_path, 'w') as f_map:

        for center_idx in cluster_point_indices.keys():
            point_indices = cluster_point_indices[center_idx]
            for point_idx in point_indices:
                f_map.write(f"{center_idx} {point_idx}\n")

def reducer(input_file):

    new_centroids = []
    with open(input_file, "r") as file_handle:
        for line in file_handle:
            if not line.strip():
                continue

            str_coords = line.split()
            cluster_points = [
                (float(str_coords[i]), float(str_coords[i+1]), float(str_coords[i+2]))
                for i in range(0, len(str_coords), 3)
            ]

            if not cluster_points:
                continue

            num_points = len(cluster_points)
            avg_coords = tuple(sum(dim) / num_points for dim in zip(*cluster_points))
            new_centroids.append(avg_coords)
            
    return new_centroids


def distReducer(reducer_input_dir, centers_output_file):
    
    reducer_input_files = [os.path.join(reducer_input_dir, filename) for filename in os.listdir(reducer_input_dir)]
    if not reducer_input_files:
        return
    num_processes = len(reducer_input_files)
    with multiprocessing.Pool(processes=num_processes) as pool:
        nested_centroids = pool.map(reducer, reducer_input_files)
    all_new_centroids = [
        centroid for sublist in nested_centroids for centroid in sublist
    ]
    with open(centers_output_file, "w") as f_out:
        for center_point in all_new_centroids:
            line = f"{center_point[0]:.2f} {center_point[1]:.2f} {center_point[2]:.2f}\n"
            f_out.write(line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pointsFile")
    parser.add_argument("centersFile")
    parser.add_argument("maxIterations", type=int)
    parser.add_argument("nCores", type=int)
    parser.add_argument("resultDir")
    args = parser.parse_args()

    points_info = readPoints(args.pointsFile)
    CENTER_FILE = args.centersFile
    MAX_ITERATIONS = args.maxIterations
    NUM_CORES = args.nCores
    RESULT_DIR = args.resultDir


    start_time = time.time()
    for itr in range(MAX_ITERATIONS):

        oldCenters = sorted(readCenters(CENTER_FILE)) 

        partitioner(points_info, CENTER_FILE, MAPPER_INPUT_DIR, NUM_CORES)
        distMappers(MAPPER_INPUT_DIR, NUM_CORES)
        sorter(MAPPER_INPUT_DIR, REDUCER_INPUT_DIR, RESULT_DIR, NUM_CORES)
        distReducer(REDUCER_INPUT_DIR, CENTER_FILE)

        newCenters = sorted(readCenters(CENTER_FILE))

        if oldCenters == newCenters:
            print(f"Converged after {itr + 1} iterations.")
    else:
        print(f"Reached max iterations ({MAX_ITERATIONS}) without convergence.")


    end_time = time.time()
    print(f"Time taken: {end_time-start_time}")
