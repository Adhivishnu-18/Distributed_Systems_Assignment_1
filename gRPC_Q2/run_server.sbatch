#!/bin/bash

#SBATCH --job-name=grpc_server
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --output=server_%j.log

PORT="$1"
# Run the server in the foreground. This job will not end on its own.
srun python server.py $PORT
