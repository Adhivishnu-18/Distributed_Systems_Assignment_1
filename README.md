# Distributed Systems Parallel Computing

This repository contains implementations of distributed and parallel computing techniques using **MPI**, **MapReduce**, and **gRPC**.  
The project was developed as part of the **Distributed Systems (CS3.401)** course at **IIIT Hyderabad**.

## Tech Stack
- C++
- Python
- MPI (OpenMPI)
- gRPC
- Python Multiprocessing
- SLURM

---

# Project Components

## 1. MPI – Parallel Matrix Inversion

### Problem
Given a non-singular matrix, compute its **inverse in parallel** using **Gauss–Jordan elimination**.

### Approach
The matrix is augmented with the identity matrix:

```

[A | I]

````

Rows of the augmented matrix are distributed across multiple MPI processes.  
Each process performs elimination on its assigned rows while communicating pivot rows with other processes.

### MPI Operations Used
- `MPI_Scatterv` – distribute rows of the matrix
- `MPI_Bcast` – broadcast pivot rows
- `MPI_Allreduce` – global pivot selection
- `MPI_Sendrecv` – safe row swaps
- `MPI_Gatherv` – gather final matrix

### Compile

```bash
mpic++ -o matrix_inverse matrix_inverse.cpp
````

### Run

```bash
mpirun -np <num_processes> ./matrix_inverse < input.txt > output.txt
```

### Performance

* Sequential runtime: ~9.77 seconds
* Parallel runtime: ~0.47 seconds with 28 processes
* Achieved **~20× speedup** for a 1000×1000 matrix.

---

# 2. MapReduce – Parallel K-Means Clustering

### Problem

Cluster a dataset of points into **K clusters** using the **K-Means algorithm**.

### MapReduce Workflow

Each iteration consists of four stages:

1. **Partition**

   * Split dataset into chunks.

2. **Mapper**

   * Assign points to the nearest cluster center.

3. **Sorter**

   * Group points by cluster.

4. **Reducer**

   * Compute updated cluster centers.

Parallelization is implemented using **Python multiprocessing**.

### Run

```bash
bash run_mapreduce.sh K points.txt centers.txt max_iter output_dir n_cores
```

### Observations

* Execution time decreases as the number of cores increases.
* Efficiency decreases with higher core counts due to **parallel overhead and Amdahl's Law**.
* Performance stabilizes when the number of cores exceeds the number of clusters.

---

# 3. gRPC – Distributed Graph Query Service

### Problem

Build a distributed service that maintains the **union of graphs submitted by clients** and answers graph queries.

### Supported Queries

* `HasIndependentSet(k)`
* `HasMatching(k)`

### Architecture

* Clients send graph updates and queries.
* Server maintains a global union graph.
* Requests are handled concurrently using **ThreadPoolExecutor**.

### gRPC Service

Defined in `graphservice.proto`.

### Install Dependencies

```bash
pip install grpcio grpcio-tools protobuf
```

### Generate gRPC Stubs

```bash
python -m grpc_tools.protoc -I. --python_out=. --pyi_out=. --grpc_python_out=. graphservice.proto
```

### Run Server

```bash
sbatch run_server.sbatch <PORT>
```

### Run Client

```bash
sbatch run_client.sbatch <INPUT_FILE> <PORT>
```

Or run locally:

```bash
python3 client.py
```

---

# Results

The project demonstrates the effectiveness of distributed and parallel computing techniques:

* MPI significantly reduces matrix inversion time.
* MapReduce parallelization improves clustering performance.
* gRPC enables asynchronous distributed graph queries.

---

# Challenges

* Communication overhead in MPI at higher process counts
* Load imbalance in MapReduce when clusters < cores
* Exponential complexity of graph algorithms in gRPC queries

---

# Future Improvements

* Use non-blocking MPI collectives for better scalability
* Implement dynamic load balancing in MapReduce
* Optimize graph query algorithms
* Extend MapReduce implementation to distributed frameworks like **Hadoop or Spark**

---

# Author

**Adhivishnu Modapu**
M.Tech Computer Science and Information Security
International Institute of Information Technology Hyderabad

````
