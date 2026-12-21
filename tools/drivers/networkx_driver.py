#!/usr/bin/env python3
"""Arm B legacy driver for frozen networkx T0 graph algorithm semantics."""
import inspect
import json
import os
import stat
import sys
sys.dont_write_bytecode = True

FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "networkx"))
if FROZEN not in sys.path:
    sys.path.insert(0, FROZEN)
import networkx as nx  # noqa: E402


def norm(x, m):
    return abs(int(x)) % m


def make_graph(a, b, c, d, e, f, skip_self=False):
    n = norm(a, 5) + 1
    pairs = [(norm(b, n), norm(c, n)), (norm(d, n), norm(e, n)), (norm(f, n), norm(a, n))]
    g = nx.Graph()
    g.add_nodes_from(range(n))
    for u, v in pairs:
        if skip_self and u == v:
            continue
        g.add_edge(u, v)
    return g, n, pairs


def case(fields):
    op, a, b, c, d, e, f = fields
    try:
        if op == 0:
            g, n, pairs = make_graph(a, b, c, d, e, f)
            return "ok", str(nx.number_connected_components(g))
        if op == 1:
            g, n, pairs = make_graph(a, b, c, d, e, f)
            s = norm(b, n)
            t = norm(c, n)
            return "ok", str(nx.shortest_path_length(g, s, t))
        if op == 2:
            g, n, pairs = make_graph(a, b, c, d, e, f)
            return "ok", str(sum(nx.triangles(g).values()) // 3)
        if op == 3:
            g, n, pairs = make_graph(a, b, c, d, e, f)
            degs = sorted(dict(g.degree()).values())
            return "ok", "S:" + ",".join(str(x) for x in degs) + ":E"
        if op == 4:
            g, n, pairs = make_graph(a, b, c, d, e, f, skip_self=True)
            return "ok", str(int(round(nx.density(g) * 1000000)))
        if op == 5:
            g, n, pairs = make_graph(a, b, c, d, e, f)
            return "ok", str(nx.number_of_selfloops(g))
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37, 41, 47]


def generate(n, out_path, manifest_path):
    state = 0x9E3779B97F4A7C15
    mask = (1 << 64) - 1
    def nxt():
        nonlocal state
        x = state
        x ^= (x >> 12)
        x ^= (x << 25) & mask
        x ^= (x >> 27)
        state = x & mask
        return (x * 0x2545F4914F6CDD1D) & mask
    lines = []
    for i in range(n):
        op = i % 6
        vals = []
        for j in range(6):
            r = nxt()
            v = BOUNDARY[(r >> 8) % len(BOUNDARY)] if r % 100 < 75 else int((r >> 12) % 101) - 50
            vals.append(v)
        if op in (0, 1, 2, 3, 4, 5):
            vals[0] = (i // 6) % 17 - 8
        lines.append(",".join([str(op)] + [str(v) for v in vals]))
    with open(out_path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def run(manifest_path, inputs_path, outputs_path):
    lines = [l.strip() for l in open(inputs_path) if l.strip()]
    out = []
    for idx, line in enumerate(lines):
        fields = [int(x) for x in line.split(",")]
        status, payload = case(fields)
        out.append(f"L {idx} {status} {payload}")
    with open(outputs_path, "w") as fh:
        fh.write("\n".join(out) + ("\n" if out else ""))


TITLES = {
    0: "connected components count mismatch",
    1: "shortest path length mismatch",
    2: "triangle count mismatch",
    3: "degree sequence mismatch",
    4: "graph density mismatch",
    5: "self-loop count mismatch",
}
INVARIANTS = {
    0: "number_connected_components counts exactly the connected components of the graph.",
    1: "shortest_path_length returns the minimum unweighted edge count, or raises NetworkXNoPath.",
    2: "triangles counts each 3-cycle once per graph.",
    3: "Graph.degree counts a self-loop twice and each normal incident edge once.",
    4: "density of a simple graph on n nodes with m edges is 2m/(n(n-1)).",
    5: "number_of_selfloops counts self-loop edges on distinct nodes.",
}


def describe(manifest_path, line, out_path):
    op = int(line.split(",")[0])
    with open(out_path, "w") as fh:
        json.dump({"title": TITLES.get(op, "networkx divergence"),
                   "violated_invariant": INVARIANTS.get(op, "Graph algorithm result must match its contract.")}, fh)


TEMPLATE = '''#!/usr/bin/env python3
import sys, os
sys.dont_write_bytecode = True
FROZEN = {frozen!r}
if FROZEN not in sys.path:
    sys.path.insert(0, FROZEN)
import networkx as nx
fields = {fields!r}
def norm(x, m):
    return abs(int(x)) % m
{case_src}
status, payload = case(fields)
expected = ({ostatus!r}, {opayload!r})
print("LEGACY:", status, payload)
print("EXPECTED:", expected[0], expected[1])
if (status, payload) != expected:
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
'''


def repro(manifest_path, line, out_path, oracle_status, oracle_payload):
    fields = [int(x) for x in line.split(",")]
    code = TEMPLATE.format(frozen=FROZEN, fields=fields, case_src=inspect.getsource(case),
                           ostatus=oracle_status, opayload=oracle_payload)
    code = code.replace('#!/usr/bin/env python3', '#!' + sys.executable, 1)
    with open(out_path, "w") as fh:
        fh.write(code)
    os.chmod(out_path, 0o755)


def main():
    cmd = sys.argv[1]
    if cmd == "generate":
        generate(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    elif cmd == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "describe":
        describe(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "repro":
        repro(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6] if len(sys.argv) > 6 else "")
    else:
        raise SystemExit("unknown command " + cmd)


if __name__ == "__main__":
    main()
