#!/bin/bash

#SBATCH --job-name=grpc_client
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --output=client_%j.log

# Check if an input file was provided as an argument
if [ -z "$1" ]; then
    echo "Error: No input file provided."
    echo "Usage: sbatch run_client.sbatch <input_file>"
    exit 1
fi

INPUT_FILE="$1"
PORT="$2"

# Run the client with the provided input file
srun python client.py $INPUT_FILE $PORT
