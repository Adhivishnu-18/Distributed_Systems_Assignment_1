#!/bin/bash

#SBATCH --job-name=mapreduce_sequential # Name of the job
#SBATCH --output=benchmark_seq_%J.out   # A single output file for all runs (%J is Job ID)
#SBATCH --error=benchmark_seq_%J.err    # A single error file
#SBATCH --nodes=1                       # Run on a single node
#SBATCH --ntasks=1                      # Run one task
#SBATCH --cpus-per-task=64              # Request all 16 CPUs for the entire job duration
#SBATCH --mem=16G                       # Memory request
#SBATCH --time=06:00:00                 # Increased time limit for all sequential runs

# --- User-configurable variables ---
POINTS_PATH="points.txt"
CENTERS_PATH="centers.txt"
MAX_ITER=30
BASE_OUTPUT_DIR="output"
NUM_POINTS=30000
# ------------------------------------

echo "========================================================"
echo "Starting Sequential Benchmark Job: $SLURM_JOB_ID"
echo "========================================================"

for K_VALUE in $(seq 10 5 20)
do
  python3 generate_test_case.py $K_VALUE $NUM_POINTS

  for N_CORES in 8 16 32 64
  do
    echo "--- Running benchmark for $N_CORES cores ---"

    # Run the script for the current core count
    bash run_mapreduce.sh $K_VALUE "$POINTS_PATH" "$CENTERS_PATH" $MAX_ITER "$BASE_OUTPUT_DIR" $N_CORES
  done
  
  echo "--- Finished benchmark for $N_CORES cores ---"
  echo "" # Add a blank line for readability
done

echo "========================================================"
echo "Sequential Benchmark Job Finished"
echo "========================================================"
