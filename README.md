# graph_to_obsidian.py — Turn a Graph JSON into an Obsidian Vault

One Python file, stdlib only. Takes a graph JSON (nodes + edges) and renders
a folder of linked `.md` files ready to open in Obsidian.

- Each node becomes a `.md` page with YAML frontmatter and `[[wikilinks]]`
- Incoming and outgoing edges rendered in a `## Relationships` section
- `_GraphIndex.md` MOC groups all nodes by community
- `--dedup` merges duplicate nodes by `norm_label` and re-points edges

## Quickstart

```bash
python graph_to_obsidian.py --graph example_graph.json --output ./output
```

Open `./output` in Obsidian to browse the graph.

```bash
# Wipe output dir first, then run with dedup
python graph_to_obsidian.py --graph example_graph.json --output ./vault --wipe --dedup
```

## Graph JSON format

```json
{
  "nodes": [
    {
      "id": "python",
      "label": "Python",
      "file_type": "concept",
      "source_file": "notes.md",
      "community": 0,
      "norm_label": "python"
    }
  ],
  "links": [
    {
      "source": "python",
      "target": "rust",
      "relation": "semantically_similar_to"
    }
  ]
}
```

- `links` or `edges` key accepted. `id` and `label` are required per node.
- `community` groups nodes in the index MOC (defaults to 0).
- `norm_label` enables `--dedup` to collapse variant spellings.
- All other fields are optional and written to frontmatter if present.

## CLI

```
usage: graph_to_obsidian.py --graph FILE --output DIR [--wipe] [--dedup]
```

| Flag | Effect |
|------|--------|
| `--graph FILE` | Input graph JSON (required) |
| `--output DIR` | Output vault directory (required, also `--out`) |
| `--wipe` | Clear output directory before writing |
| `--dedup` | Merge nodes with identical `norm_label` |
