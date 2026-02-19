from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
from collections import defaultdict, deque

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PipelineData(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

def is_dag(nodes, edges):
    """
    Check if the graph is a Directed Acyclic Graph (DAG) using Kahn's algorithm.
    Returns True if DAG, False if there are cycles.
    """
    graph = defaultdict(list)
    in_degree = defaultdict(int)
    
    node_ids = [n['id'] for n in nodes]
    for node_id in node_ids:
        in_degree[node_id] = 0
    for edge in edges:
        source = edge['source']
        target = edge['target']
        graph[source].append(target)
        in_degree[target] += 1
    
    queue = deque()
    for node_id in node_ids:
        if in_degree[node_id] == 0:
            queue.append(node_id)
    
    visited_count = 0
    
    while queue:
        node = queue.popleft()
        visited_count += 1
        for neighbor in graph[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    return visited_count == len(node_ids)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
def parse_pipeline(data: PipelineData):
    """
    Parse a pipeline and return analysis results.
    - num_nodes: Total number of nodes
    - num_edges: Total number of edges (connections)
    - is_dag: Whether the pipeline is a valid DAG (no cycles)
    """
    num_nodes = len(data.nodes)
    num_edges = len(data.edges)
    dag_result = is_dag(data.nodes, data.edges)
    
    return {
        'num_nodes': num_nodes,
        'num_edges': num_edges,
        'is_dag': dag_result
    }
