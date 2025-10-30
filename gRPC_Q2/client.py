import grpc
import sys
import os
import time

import graphservice_pb2
import graphservice_pb2_grpc

class GraphClient:

    def __init__(self, target):
        self.channel = grpc.insecure_channel(target)
        self.stub = graphservice_pb2_grpc.GraphQueryStub(self.channel)
        print(f"Client connected to server at {target}")

    def update_graph(self, graph_proto):
        try:
            response = self.stub.UpdateGraph(graph_proto)
            print(f"Graph updated successfully: {response.message}")
        except grpc.RpcError as e:
            print(f"Failed to update graph: {e.details()}")

    def has_independent_set(self, k):
        request = graphservice_pb2.QueryRequest(k=k)
        try:
            response = self.stub.HasIndependentSet(request)
            if response.result:
                print(f"Independent set of size {k} exists.")
            else:
                print(f"Independent set of size {k} does not exist.")
        except grpc.RpcError as e:
            print(f"Query failed: {e.details()}")

    def has_matching(self, k):
        request = graphservice_pb2.QueryRequest(k=k)
        try:
            response = self.stub.HasMatching(request)
            if response.result:
                print(f"Matching of size {k} exists.")
            else:
                print(f"Matching of size {k} does not exist.")
        except grpc.RpcError as e:
            print(f"Query failed: {e.details()}")

def run_from_file(client, filename):
    print(f"Reading commands from file: {filename}")
    with open(filename, 'r') as f:
        lines = f.readlines()

    line_iter = iter(lines)
    for line in line_iter:
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        command = parts[0]

        if command == "UPDATE":
            print("\nProcessing UPDATE Command")
            next(line_iter)
            
            edges_line = next(line_iter).strip()
            num_edges = int(edges_line.split()[1])
            
            graph_proto = graphservice_pb2.Graph()
            for _ in range(num_edges):
                edge_line = next(line_iter).strip()
                u, v = edge_line.split()
                graph_proto.adj_list[u].neighbors.append(v)
                graph_proto.adj_list[v].neighbors.append(u)
            client.update_graph(graph_proto)

        elif command == "MATCHING":
            k = int(parts[1])
            print(f"\nProcessing MATCHING {k}")
            client.has_matching(k)

        elif command == "INDEPENDENT_SET":
            k = int(parts[1])
            print(f"\nProcessing INDEPENDENT_SET {k}")
            client.has_independent_set(k)

        elif command == "SLEEP":
            duration_ms = int(parts[1])
            print(f"\nProcessing SLEEP for {duration_ms} ms")
            time.sleep(duration_ms / 1000.0)
        
        else:
            print(f"Unknown command encountered: {command}", file=sys.stderr)

def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input_file> <port>", file=sys.stderr)
        sys.exit(1)
    
    filename = sys.argv[1]
    target = f"localhost:{sys.argv[2]}"
    
    client = GraphClient(target)
    run_from_file(client, filename)

    print(f"\nClient disconnected from server at {target}")

if __name__ == "__main__":
    main()
