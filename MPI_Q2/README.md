# Distributed Systems Homework – 2

## Team-12  
### Team Members  
- M. Adhivishnu (2024202028) 
- Chetan Mahipal (2022101096) 

---

## Q1: Computing the Inverse of a Matrix in Parallel using Gauss-Jordan Elimination

### Approach
This project implements the computation of a matrix inverse using Gauss-Jordan elimination in a distributed manner with MPI.

- The input matrix is divided into equal chunks and distributed across multiple processes.  
- Each process performs elimination steps on its assigned portion.  
- Pivot rows are communicated between processes to ensure correctness using MPI.  
- After all operations, results are gathered at the root process, which assembles the final inverse matrix.  

This approach leverages parallelism to improve performance, especially for large matrices.

---

### Execution Instructions

#### Local Execution
**Step 1:** Compile the program  
```bash
mpic++ Q1.cpp -o matrix_inverse
```

**Step 2:** Run with N processes using input/output redirection  
```bash
mpirun -np <N> ./matrix_inverse < input_matrix.txt > output.txt
```

**Step 3:** Example  
```bash
mpirun -np 4 ./matrix_inverse < input_matrix.txt > output.txt
```

---

#### Cluster Execution (HPC Environment)
**Step 1:** Transfer files to cluster  
```bash
scp Q1.cpp username@cluster_address:/path/to/dir
```

**Step 2:** Load MPI module (on cluster)  
```bash
module load openmpi
```

**Step 3:** Compile on cluster  
```bash
mpic++ Q1.cpp -o matrix_inverse
```

**Step 4:** Run on cluster with input/output redirection  
```bash
mpirun -np <N> ./matrix_inverse < input_matrix.txt > output.txt
```

---

### Prerequisites
- MPI Implementation: OpenMPI or MPICH  
- C++ Compiler: Compatible with MPI (usually g++)  
- Input File: Matrix file in the correct format  

---

### Input Format
- The first line contains the matrix size `n`.  
- The next `n` lines contain the `n × n` matrix.  

---

### Output
- The program outputs the inverse matrix.  
- Precision is set to **up to 2 decimal points**.  
