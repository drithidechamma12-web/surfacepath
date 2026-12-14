from pydantic import BaseModel


class GraphNode(BaseModel):
    id: str
    label: str
    kind: str


class GraphEdge(BaseModel):
    source: str
    target: str
    label: str
    assumption: str


class GraphPath(BaseModel):
    node_ids: list[str]
    assumption: str


class GraphOut(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    paths: list[GraphPath]
    disclaimer: str = (
        "A graph path is not proof of exploitability. Relationships are heuristic."
    )
