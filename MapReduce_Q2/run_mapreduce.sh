#!/bin/bash

if [ "$#" -ne 6 ]; then
    echo "Usage: $0 <k> <points_path> <centers> <max_iter> <output_dir> <n_cores>"
    exit 1
fi

k="$1"
points="$2"
centers="$3"
max_iter="$4"
output_dir="$5"
n_cores="$6"

run_output_dir="$output_dir/cores_$n_cores"
mkdir -p "$run_output_dir"
touch "$run_output_dir/centers.txt" "$run_output_dir/mapping.txt"

cp "$centers" "$run_output_dir/centers.txt"
awk '{print $0, NR-1}' "$points" > "$run_output_dir/points_indexed.txt"

echo "Running with $n_cores cores..."
python3 mapreduce.py "$run_output_dir/points_indexed.txt" "$run_output_dir/centers.txt" $max_iter $n_cores "$run_output_dir"

rm "$run_output_dir/points_indexed.txt"
echo "Finished run with $n_cores cores."
