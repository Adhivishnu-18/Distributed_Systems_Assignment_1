#include <bits/stdc++.h>
#include <vector>
#include <cstdlib>
#include <mpi.h>
#include <cmath> 
#include<iomanip>
#include <fstream>

using namespace std;

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);

    int no_process, process_rank;
    MPI_Comm_size(MPI_COMM_WORLD, &no_process);
    MPI_Comm_rank(MPI_COMM_WORLD, &process_rank);

    int n;
    
    vector<double> flat_Aug;
   
    // Root process reads input and creates augmented matrix [A|I]
    if(process_rank == 0){
        cin >> n;
        
        flat_Aug.resize(n * 2 * n, 0);
        
        
        // Create augmented matrix [A|I]
        for(int i = 0; i < n; i++){
            for(int j = 0; j < n; j++){
              cin >>  flat_Aug[i * (2 * n) + j]  ;
            }
            flat_Aug[i * (2 * n) + n + i] = 1.0;  
        }
    }
    
    double start_time = MPI_Wtime();


    MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);

    // Initialize memory on non-root processes
    if(process_rank != 0) {
        flat_Aug.resize(n * 2 * n);
    }

    // Calculate load distribution
    int rows_per_proc = n / no_process;
    int remainder = n % no_process;

    vector<int> sendcounts(no_process);
    vector<int> displs(no_process);

    int offset = 0;
    for(int i = 0; i < no_process; i++){
        int rows = rows_per_proc + ((i < remainder) ? 1 : 0);
        sendcounts[i] = rows * 2 * n;
        displs[i] = offset;
        offset += sendcounts[i];
    }

    int local_rows = rows_per_proc + ((process_rank < remainder) ? 1 : 0);
    vector<double> chunk(local_rows * 2 * n);

    // Distribute rows to all processes
    MPI_Scatterv(
        flat_Aug.data(),        // send buffer
        sendcounts.data(),      // send counts
        displs.data(),          // displacements
        MPI_DOUBLE,             // send type
        chunk.data(),           // receive buffer
        sendcounts[process_rank], // receive count
        MPI_DOUBLE,             // receive type
        0,                      // root
        MPI_COMM_WORLD          // communicator
    );

    // Gauss-Jordan elimination
    for(int pivot_col = 0; pivot_col < n; pivot_col++) {
        
        struct {
            double value;
            int row;
        } local_max, global_max;
        
        local_max.value = 0.0;  
        local_max.row = -1;

        //global start of the process
        
        int start_row = displs[process_rank] / (2 * n); 
        
        // Search for pivot in local rows
        for(int local_i = 0; local_i < local_rows; local_i++){
            int global_row = start_row + local_i;
            if(global_row >= pivot_col){  // Only consider rows at or below diagonal
                double abs_val = fabs(chunk[local_i * 2 * n + pivot_col]);
                if(abs_val > 1e-12 && abs_val > local_max.value){
                    local_max.value = abs_val;
                    local_max.row = global_row;
                }
            }
        }

        // Find global maximum pivot
        MPI_Allreduce(&local_max, &global_max, 1, MPI_DOUBLE_INT, MPI_MAXLOC, MPI_COMM_WORLD);


            if(global_max.row == -1 || global_max.value < 1e-12 ) {
                if(process_rank == 0) {
                    cout << "Error: Matrix is singular or nearly singular!" << endl;
                }
                MPI_Abort(MPI_COMM_WORLD, 1);
            }

            // Step 2: Row swapping if needed
            if(global_max.row != pivot_col) {
                
                // Find which processes contain the rows to swap
                int pivot_row_process = -1;
                int max_row_process = -1;
                
                int rows_processed = 0;
                for(int p = 0; p < no_process; p++) {
                    int rows_in_p = rows_per_proc + ((p < remainder) ? 1 : 0);
                    
                    if(pivot_col >= rows_processed && pivot_col < rows_processed + rows_in_p) {
                        pivot_row_process = p;
                    }
                    if(global_max.row >= rows_processed && global_max.row < rows_processed + rows_in_p) {
                        max_row_process = p;
                    }
                    
                    rows_processed += rows_in_p;
                }

                // Case 1: Both rows are in the same process - local swap
                if(pivot_row_process == max_row_process) {
                    if(process_rank == pivot_row_process) {
                        int local_pivot_idx = pivot_col - displs[process_rank] / (2 * n);
                        int local_max_idx = global_max.row - displs[process_rank] / (2 * n);
                        
                        vector<double> temp1(2 * n);
                        
                        
                        for(int i = 0; i < 2 * n; i++) {
                            temp1[i] = chunk[local_pivot_idx * 2 * n + i];
                        }
                        
                        
                        for(int i = 0; i < 2 * n; i++) {
                            chunk[local_pivot_idx * 2 * n + i] = chunk[local_max_idx * 2 * n + i];
                        }
                        
                       
                        for(int i = 0; i < 2 * n; i++) {
                            chunk[local_max_idx * 2 * n + i] = temp1[i];
                        }
                    }
                }
                // Case 2: Rows are in different processes - use send/recv
                else {
                    vector<double> temp1(2 * n), temp2(2 * n);
                    MPI_Status status;
                    
                    // Extract rows from respective processes
                    if(process_rank == pivot_row_process) {
                        int local_idx = pivot_col - displs[process_rank] / (2 * n);
                        for(int i = 0; i < 2 * n; i++) {
                            temp1[i] = chunk[local_idx * 2 * n + i];
                        }
                    }
                    
                    if(process_rank == max_row_process) {
                        int local_idx = global_max.row - displs[process_rank] / (2 * n);
                        for(int i = 0; i < 2 * n; i++) {
                            temp2[i] = chunk[local_idx * 2 * n + i];
                        }
                    }
                    
                    // Exchange rows between processes using Send/Recv
                    if(process_rank == pivot_row_process) {
                        // Send temp1 to max_row_process and receive temp2
                        MPI_Sendrecv(temp1.data(), 2 * n, MPI_DOUBLE, max_row_process, 0,
                                    temp2.data(), 2 * n, MPI_DOUBLE, max_row_process, 1,
                                    MPI_COMM_WORLD, &status);
                        
                        // Update local chunk with received data
                        int local_idx = pivot_col - displs[process_rank] / (2 * n);
                        for(int i = 0; i < 2 * n; i++) {
                            chunk[local_idx * 2 * n + i] = temp2[i];
                        }
                    }
                    
                    if(process_rank == max_row_process) {
                        // Send temp2 to pivot_row_process and receive temp1
                        MPI_Sendrecv(temp2.data(), 2 * n, MPI_DOUBLE, pivot_row_process, 1,
                                    temp1.data(), 2 * n, MPI_DOUBLE, pivot_row_process, 0,
                                    MPI_COMM_WORLD, &status);
                        
                        // Update local chunk with received data
                        int local_idx = global_max.row - displs[process_rank] / (2 * n);
                        for(int i = 0; i < 2 * n; i++) {
                            chunk[local_idx * 2 * n + i] = temp1[i];
                        }
                    }
                }
            }


        // Step 3: Find which process contains the pivot row
        int pivot_process = -1;
        int rows_processed = 0;
        for(int p = 0; p < no_process; p++) {
            int rows_in_p = rows_per_proc + ((p < remainder) ? 1 : 0);
            if(pivot_col >= rows_processed && pivot_col < rows_processed + rows_in_p) {
                pivot_process = p;
                break;
            }
            rows_processed += rows_in_p;
        }

        // Step 4: Normalize pivot row and broadcast it
        vector<double> pivot_row(2 * n);
        if(process_rank == pivot_process) {
            int local_idx = pivot_col - displs[pivot_process] / (2 * n);
            double pivot_value = chunk[local_idx * 2 * n + pivot_col];
            
            // Normalize the pivot row
            for(int i = 0; i < 2 * n; i++) {
                chunk[local_idx * 2 * n + i] /= pivot_value;
                pivot_row[i] = chunk[local_idx * 2 * n + i];
            }
        }
        
        MPI_Bcast(pivot_row.data(), 2 * n, MPI_DOUBLE, pivot_process, MPI_COMM_WORLD);

        // Step 5: Eliminate column in all other rows
        for(int local_i = 0; local_i < local_rows; local_i++) {
            int global_row = start_row + local_i;
            if(global_row != pivot_col) {  // Skip the pivot row itself
                double factor = chunk[local_i * 2 * n + pivot_col];
                for(int j = 0; j < 2 * n; j++) {
                    chunk[local_i * 2 * n + j] -= factor * pivot_row[j];
                }
            }
        }
    }

    // Gather all results back to root process
    MPI_Gatherv(
        chunk.data(),           // send buffer
        local_rows * 2 * n,     // send count
        MPI_DOUBLE,             // send type
        flat_Aug.data(),        // receive buffer
        sendcounts.data(),      // receive counts
        displs.data(),          // displacements
        MPI_DOUBLE,             // receive type
        0,                      // root
        MPI_COMM_WORLD          // communicator
    );


    double end_time = MPI_Wtime();
    double time_taken = end_time - start_time;

    // Extract and print the inverse matrix
    if(process_rank == 0) {
         ofstream file("total_time.txt", ios::app);
            if(file.is_open()) {
                file << no_process << ", " << fixed << setprecision(6) << time_taken << endl;
                file.close();
            }
        

        cout << fixed << setprecision(2);
        for(int i = 0; i < n; i++) {
            for(int j = 0; j < n; j++) {
               cout << setw(15) << flat_Aug[i * (2 * n) + n + j] << " ";
            }
            cout << endl;
        }
        
    }
   

    MPI_Finalize();
    return 0;
}



