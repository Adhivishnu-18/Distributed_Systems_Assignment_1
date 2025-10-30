#!/bin/bash



#=======================================================================

# SBATCH DIRECTIVES

#=======================================================================

#SBATCH --job-name=mpi_inverse_benchmark    # A descriptive name for your job

#SBATCH --output=slurm_output_%j.out        # Standard output file, %j is the job ID

#SBATCH --error=slurm_error_%j.err          # Standard error file



#SBATCH --nodes=2                           # Request 1 compute node

#SBATCH --ntasks-per-node=16                 # Request 8 tasks (cores) on that node

#SBATCH --time=00:10:00                     # Max runtime of 10 minutes (HH:MM:SS)



# --- IMPORTANT ---

#SBATCH --partition=debug                   # The partition (queue) to submit to. 

                                            # Common names: debug, shared, compute.

                                            # CHECK YOUR CLUSTER'S DOCUMENTATION FOR THIS!

#=======================================================================



echo "========================================================="

echo "Starting benchmark run"

echo "Job ID: $SLURM_JOB_ID"

echo "Running on nodes: $SLURM_NODELIST"

echo "Number of tasks: $SLURM_NTASKS"

echo "========================================================="

echo ""



# Load the same MPI module you used for compilation

# This ensures the runtime environment matches the compile environment.

module load openmpi



# The input file must exist in the directory where you run sbatch

INPUT_FILE="matrix.txt"

EXECUTABLE="./matrix_inverse"



# Check if files exist

if [ ! -f "$INPUT_FILE" ] || [ ! -f "$EXECUTABLE" ]; then

    echo "Error: Input file or executable not found!"

    exit 1

fi



# Loop through a different number of processes to test scalability

for processes in 1 2 4 8 16

do

    echo "--- Running with $processes process(es) ---"

    

    # Use 'time' to measure execution and 'srun' to launch the MPI job

    # srun is the Slurm-native way to run parallel tasks.

    # It automatically gets the number of processes from the loop variable.

    time mpirun --mca pml ^ucx --mca osc ^ucx -n $processes $EXECUTABLE < $INPUT_FILE > /dev/null

    

    # We redirect the matrix output to /dev/null because we only care about the timing.

    

    echo "" # Add a blank line for readability

done



echo "========================================================="

echo "Benchmark finished."

echo "========================================================="
