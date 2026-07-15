#!/usr/bin/env python3
"""Analyze ComfyUI workflow JSONs: nodes, custom-node packs, referenced model files.

Usage: analyze_comfy_workflow.py <workflow.json> [...]
"""
import json
import sys
from collections import Counter

# widget-bearing loader node types -> which widget values are model filenames
LOADER_HINTS = (
    "UNETLoader", "UnetLoaderGGUF", "CheckpointLoader", "VAELoader",
    "CLIPLoader", "DualCLIPLoader", "TripleCLIPLoader", "LoraLoader",
    "UpscaleModelLoader", "CLIPVisionLoader", "ControlNetLoader",
    "StyleModelLoader", "GGUF", "Florence", "DownloadAndLoad",
)

MODEL_EXTS = (".safetensors", ".sft", ".gguf", ".ckpt", ".pt", ".pth", ".bin", ".onnx")


def analyze(path):
    with open(path) as f:
        wf = json.load(f)

    nodes = wf.get("nodes", [])
    types = Counter(n.get("type", "?") for n in nodes)

    # model files: any widget value that looks like a model filename
    models = set()
    loaders = {}
    for n in nodes:
        ntype = n.get("type", "?")
        for v in n.get("widgets_values") or []:
            if isinstance(v, str) and v.lower().endswith(MODEL_EXTS):
                models.add(v)
                loaders.setdefault(ntype, set()).add(v)

    # custom node packs from properties.cnr_id / aux_id
    packs = set()
    for n in nodes:
        p = n.get("properties") or {}
        pack = p.get("cnr_id") or p.get("aux_id")
        if pack and pack != "comfy-core":
            packs.add(pack)

    # group titles give the workflow's functional sections
    groups = [g.get("title", "") for g in wf.get("groups", [])]

    # note/markdown nodes often carry author instructions
    notes = []
    for n in nodes:
        if n.get("type") in ("Note", "MarkdownNote"):
            for v in n.get("widgets_values") or []:
                if isinstance(v, str) and v.strip():
                    notes.append(v.strip())

    return {
        "path": path,
        "node_count": len(nodes),
        "link_count": len(wf.get("links", [])),
        "types": types,
        "models": sorted(models),
        "loaders": {k: sorted(v) for k, v in loaders.items()},
        "packs": sorted(packs),
        "groups": groups,
        "notes": notes,
    }


def main():
    for path in sys.argv[1:]:
        r = analyze(path)
        print(f"\n{'='*80}\n{r['path']}")
        print(f"  nodes: {r['node_count']}  links: {r['link_count']}")
        print(f"\n  CUSTOM NODE PACKS ({len(r['packs'])}):")
        for p in r["packs"]:
            print(f"    - {p}")
        print(f"\n  MODEL FILES ({len(r['models'])}):")
        for ntype, files in sorted(r["loaders"].items()):
            for fn in files:
                print(f"    [{ntype}] {fn}")
        print(f"\n  GROUPS ({len(r['groups'])}):")
        for g in r["groups"]:
            print(f"    - {g}")
        print(f"\n  TOP NODE TYPES:")
        for t, c in r["types"].most_common(15):
            print(f"    {c:3d}  {t}")
        if r["notes"]:
            print(f"\n  AUTHOR NOTES ({len(r['notes'])}):")
            for note in r["notes"]:
                one = " ".join(note.split())
                print(f"    * {one[:400]}")


if __name__ == "__main__":
    main()
