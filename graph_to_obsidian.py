#!/usr/bin/env python3
"""
graph_to_obsidian.py — Convert a graph JSON into an Obsidian vault.

One Python file, stdlib only. Takes nodes + edges JSON and renders a folder of
interlinked .md files with [[wikilinks]], YAML frontmatter, and a _GraphIndex
MOC page grouped by community.

Usage:
  python graph_to_obsidian.py --graph my-graph.json --output ./browse-in-obsidian
  python graph_to_obsidian.py --graph my-graph.json --output ./vault --wipe --dedup
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict

ILLEGAL = re.compile(r'[\\/:*?"<>|#\^\[\]]')


def safe_filename(label: str, used: set) -> str:
    name = ILLEGAL.sub(" ", label).strip()
    name = re.sub(r"\s+", " ", name)[:100].strip() or "node"
    base, n = name, 2
    while name.lower() in used:
        name = f"{base} ({n})"
        n += 1
    used.add(name.lower())
    return name


def dedup_nodes(nodes: list, links: list) -> tuple[list, list]:
    """Merge nodes with identical norm_label into a canonical node."""
    canonical = {}
    for nd in nodes:
        key = (nd.get("norm_label") or nd.get("label", "")).strip().lower()
        if key not in canonical:
            canonical[key] = nd
    deduped = list(canonical.values())

    id_map = {}
    for nd in deduped:
        key = (nd.get("norm_label") or nd.get("label", "")).strip().lower()
        id_map[nd["id"]] = nd["id"]
    old_ids = {n["id"] for n in nodes}
    for nd in nodes:
        key = (nd.get("norm_label") or nd.get("label", "")).strip().lower()
        canon_id = canonical[key]["id"]
        for old_id in old_ids:
            id_map[old_id] = id_map.get(old_id, old_id)
        id_map[nd["id"]] = canon_id

    merged_links = []
    seen = set()
    for e in links:
        src = id_map.get(e["source"], e["source"])
        tgt = id_map.get(e["target"], e["target"])
        if src == tgt:
            continue
        sig = (src, tgt, e.get("relation", ""))
        if sig not in seen:
            seen.add(sig)
            merged_links.append({**e, "source": src, "target": tgt})
    return deduped, merged_links


def main():
    ap = argparse.ArgumentParser(
        description="Convert a graph JSON into linked Obsidian .md pages."
    )
    ap.add_argument("--graph", required=True, help="Path to graph.json")
    ap.add_argument("--output", "--out", dest="out", required=True,
                    help="Output directory for the vault")
    ap.add_argument("--wipe", action="store_true",
                    help="Clear the output directory before writing")
    ap.add_argument("--dedup", action="store_true",
                    help="Merge nodes with identical norm_label before rendering")
    args = ap.parse_args()

    with open(args.graph, encoding="utf-8") as fh:
        g = json.load(fh)
    nodes = g.get("nodes", [])
    links = g.get("links", g.get("edges", []))

    dedup_log = ""
    if args.dedup and nodes:
        n_before = len(nodes)
        l_before = len(links)
        nodes, links = dedup_nodes(nodes, links)
        dedup_log = (f"  dedup: {n_before} -> {len(nodes)} nodes, "
                     f"{l_before} -> {len(links)} edges merged")

    if args.wipe and os.path.isdir(args.out):
        import shutil
        shutil.rmtree(args.out)
    os.makedirs(args.out, exist_ok=True)

    used = set()
    page = {}
    node_by_id = {}
    for nd in nodes:
        nid = nd["id"]
        node_by_id[nid] = nd
        page[nid] = safe_filename(nd.get("label", nid), used)

    out_edges = defaultdict(list)
    in_edges = defaultdict(list)
    for e in links:
        s, t = e.get("source"), e.get("target")
        rel = e.get("relation") or "related to"
        if s in node_by_id and t in node_by_id:
            out_edges[s].append((rel, t))
            in_edges[t].append((rel, s))

    communities = defaultdict(list)

    def wl(nid):
        return f"[[{page[nid]}]]"

    for nd in nodes:
        nid = nd["id"]
        label = nd.get("label", nid)
        comm = nd.get("community", 0)
        communities[comm].append(nid)
        src = nd.get("source_file") or ""
        ftype = nd.get("file_type") or "entity"

        fm = [
            "---",
            f'title: "{label.replace(chr(34), chr(39))}"',
            "type: graph-node",
            f"node_id: {nid}",
            f"community: {comm}",
            f"file_type: {ftype}",
        ]
        if src:
            fm.append(f'source_file: "{src}"')
        fm += ["tags:", "  - graphify", f"  - community-{comm}", "---", ""]

        body = [f"# {label}", ""]
        oe, ie = out_edges.get(nid, []), in_edges.get(nid, [])
        if oe or ie:
            body.append("## Relationships")
            for rel, t in oe:
                body.append(f"- {rel} {wl(t)}")
            for rel, s in ie:
                body.append(f"- {wl(s)} {rel} this")
            body.append("")
        else:
            body.append("> [!note] No edges extracted for this node.\n")

        with open(os.path.join(args.out, page[nid] + ".md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(fm) + "\n".join(body) + "\n")

    idx = [
        "---", "title: Graph Index", "type: graph-moc",
        "tags:", "  - graphify", "---", "",
        "# Graph Index", "",
        f"{len(nodes)} nodes · {len(links)} edges · {len(communities)} communities",
        "",
    ]
    for comm in sorted(communities):
        idx.append(f"## Community {comm}")
        for nid in sorted(communities[comm], key=lambda x: page[x].lower()):
            idx.append(f"- [[{page[nid]}]]")
        idx.append("")
    with open(os.path.join(args.out, "_GraphIndex.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(idx) + "\n")

    print(f"wrote {len(nodes)} node pages + _GraphIndex.md to {args.out}")
    print(f"  {len(links)} edges rendered as wikilinks, {len(communities)} communities")
    if dedup_log:
        print(dedup_log)


if __name__ == "__main__":
    main()
