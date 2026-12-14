from __future__ import annotations

import ipaddress
import json
from typing import Any

import networkx as nx

from backend.app.schemas.graph import GraphEdge, GraphNode, GraphOut, GraphPath

HIGH_RISK_PORTS = {21, 23, 445, 3389, 6379, 27017, 3306, 1433}


def build_graph(assets: list[dict[str, Any]]) -> GraphOut:
    g = nx.DiGraph()
    nodes: list[GraphNode] = [
        GraphNode(id="attacker", label="Attacker (assumed entry)", kind="attacker")
    ]
    edges: list[GraphEdge] = []

    g.add_node("attacker")
    for asset in assets:
        nid = f"asset:{asset['id']}"
        label = asset.get("hostname") or asset["ip_address"]
        g.add_node(nid, ip=asset["ip_address"])
        nodes.append(GraphNode(id=nid, label=label, kind="asset"))

        risky = [
            s
            for s in asset.get("services", [])
            if int(s.get("port", 0)) in HIGH_RISK_PORTS
            and (s.get("state") or "open") == "open"
        ]
        if risky:
            ports = ",".join(str(s["port"]) for s in risky)
            g.add_edge("attacker", nid, label=f"expose:{ports}")
            edges.append(
                GraphEdge(
                    source="attacker",
                    target=nid,
                    label=f"exposed services {ports}",
                    assumption="Open high-risk ports are reachable from the attacker vantage point.",
                )
            )

    # Same-/24 adjacency (undirected as two directed edges)
    for i, a in enumerate(assets):
        try:
            net_a = ipaddress.ip_network(f"{a['ip_address']}/24", strict=False)
        except ValueError:
            continue
        for b in assets[i + 1 :]:
            try:
                ip_b = ipaddress.ip_address(b["ip_address"])
            except ValueError:
                continue
            if ip_b in net_a:
                a_id = f"asset:{a['id']}"
                b_id = f"asset:{b['id']}"
                assumption = "Hosts in the same /24 may communicate laterally (unverified)."
                g.add_edge(a_id, b_id, label="same_subnet")
                g.add_edge(b_id, a_id, label="same_subnet")
                edges.append(
                    GraphEdge(
                        source=a_id,
                        target=b_id,
                        label="same /24",
                        assumption=assumption,
                    )
                )
                edges.append(
                    GraphEdge(
                        source=b_id,
                        target=a_id,
                        label="same /24",
                        assumption=assumption,
                    )
                )

    paths: list[GraphPath] = []
    for asset in assets:
        nid = f"asset:{asset['id']}"
        if nx.has_path(g, "attacker", nid):
            path = nx.shortest_path(g, "attacker", nid)
            paths.append(
                GraphPath(
                    node_ids=path,
                    assumption="Shortest heuristic path; not a confirmed exploit chain.",
                )
            )

    return GraphOut(nodes=nodes, edges=edges, paths=paths[:20])


def graph_to_json(graph: GraphOut) -> str:
    return graph.model_dump_json()


def graph_from_json(raw: str) -> GraphOut:
    data = json.loads(raw)
    return GraphOut.model_validate(data)
