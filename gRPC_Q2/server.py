import grpc
from concurrent import futures
import time
import threading
import sys

import graphservice_pb2
import graphservice_pb2_grpc

from collections import defaultdict

class GraphQueryServicer(graphservice_pb2_grpc.GraphQueryServicer):

    def __init__(self):
        self.union_graph = defaultdict(set)
        self.lock = threading.Lock()

    def UpdateGraph(self, request, context):
        with self.lock:
            for node, adj_list in request.adj_list.items():
                for neighbor in adj_list.neighbors:
                    self.union_graph[node].add(neighbor)
                    self.union_graph[neighbor].add(node)
        
        print(f"Graph updated. Union graph now has {len(self.union_graph)} nodes.")
        return graphservice_pb2.UpdateResponse(message="Graph updated successfully.")

    def HasIndependentSet(self, request, context):
        with self.lock:
            k = request.k
            print(f"Querying for Independent Set of size {k}")
            
            nodes = list(self.union_graph.keys())
            
            result = self._find_is_recursive(nodes, k, 0)
            print(f"Independent Set query result: {'Found' if result else 'Not Found'}")

        return graphservice_pb2.QueryResponse(result=result)

    def _find_is_recursive(self, potential_nodes, k, count):
        if count >= k:
            return True
        if not potential_nodes:
            return False

        v = potential_nodes[0]
        remaining_nodes = potential_nodes[1:]
        
        neighbors_of_v = self.union_graph.get(v, set())
        nodes_for_inclusion_case = [
            node for node in remaining_nodes if node not in neighbors_of_v
        ]
        if self._find_is_recursive(nodes_for_inclusion_case, k, count + 1):
            return True

        if self._find_is_recursive(remaining_nodes, k, count):
            return True

        return False

    def HasMatching(self, request, context):
        with self.lock:
            k = request.k
            print(f"Querying for Matching of size {k}")
            
            edge_set = set()
            for u, neighbors in self.union_graph.items():
                for v in neighbors:
                    if u < v:
                        edge_set.add((u, v))
            edges = list(edge_set)

            result = self._find_matching_recursive(edges, k, 0)
            print(f"Matching query result: {'Found' if result else 'Not Found'}")

        return graphservice_pb2.QueryResponse(result=result)

    def _find_matching_recursive(self, potential_edges, k, count):
        if count >= k:
            return True
        if not potential_edges:
            return False

        u, v = potential_edges[0]
        remaining_edges = potential_edges[1:]

        edges_for_inclusion_case = [
            edge for edge in remaining_edges if u not in edge and v not in edge
        ]
        if self._find_matching_recursive(edges_for_inclusion_case, k, count + 1):
            return True

        if self._find_matching_recursive(remaining_edges, k, count):
            return True

        return False

def serve(port):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    graphservice_pb2_grpc.add_GraphQueryServicer_to_server(
        GraphQueryServicer(), server
    )
    server_address = f"localhost:{port}"
    server.add_insecure_port(server_address)
    server.start()
    print(f"Server listening on {server_address}")
    try:
        while True:
            time.sleep(7200)
    except KeyboardInterrupt:
        server.stop(0)

if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Usage: python server.py [port]")
        sys.exit(1)
    port = sys.argv[1]
    serve(port)
