#!/usr/bin/env python3
"""Build the real dependency graph from recipe JSONs and emit graph.json.

Nodes: `item:<ns>:<path>` or `fluid:<ns>:<path>`.
Edges: product -> each input (item/fluid).
Grouping by id word-stem; texture resolution with fallbacks.
"""
import json, os, glob, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "src/main/resources/data/ae2lithography/recipe")
ITEM_DIR = ROOT + "/src/main/resources/assets/ae2lithography/textures/item/"
BLOCK_DIR = ROOT + "/src/main/resources/assets/ae2lithography/textures/block/"
VAN_DIR = ROOT + "/tools/vanilla_assets/"
AE2_DIR = ROOT + "/tools/ae2_assets/"
GRAPH_JSON = os.path.join(ROOT, "tools", "graph.json")

ROOT_KEY = "item:ae2lithography:creative_element"

# group key -> Chinese label, color
GROUPS = [
    ("ore",      "矿石精炼", (255, 107, 138)),
    ("powder",   "粉末硅料", (210, 150, 90)),
    ("optics",   "光学掩膜", (90, 200, 220)),
    ("chem",     "化学品胶液", (170, 130, 255)),
    ("wafer",    "晶圆", (63, 196, 210)),
    ("die",      "裸片", (138, 122, 255)),
    ("board",    "主板", (245, 203, 92)),
    ("cpu",      "合成CPU", (120, 160, 255)),
    ("pcb",      "电路基板", (185, 139, 255)),
    ("machine",  "设备机器", (110, 224, 160)),
    ("tool",     "工具手册", (230, 180, 110)),
    ("upgrade",  "升级模块", (255, 143, 176)),
    ("vanilla",  "原版材料", (150, 175, 200)),
    ("ae2",      "AE2材料", (120, 200, 200)),
]
GROUP_LABEL = {k: v for k, v, _ in GROUPS}
GROUP_COLOR = {k: c for k, _, c in GROUPS}

def parse_recipe(path):
    d = json.load(open(path, encoding="utf-8"))
    res = d.get("result", {}) or {}
    if "id" in res:
        product = "item:" + res["id"]
    elif "item" in res:
        product = "item:" + res["item"]
    elif "fluid" in res:
        product = "fluid:" + res["fluid"]
    else:
        return None, []
    ins = []
    for i in d.get("ingredients", []) or []:
        if "item" in i: ins.append("item:" + i["item"])
    for f in d.get("fluids", []) or []:
        if "fluid" in f: ins.append("fluid:" + f["fluid"])
    return product, ins

def split_key(key):
    kind, rest = key.split(":", 1)
    ns, path = rest.split(":", 1)
    return kind, ns, path

def group_of(key):
    kind, ns, path = split_key(key)
    if ns == "minecraft": return "vanilla"
    if ns == "ae2": return "ae2"
    p = path
    if p.endswith(("pickaxe", "axe", "shovel", "hoe", "sword", "manual", "multimeter", "tweezers")):
        return "tool"
    if p.startswith("upgrade_"): return "upgrade"
    if "cpu_" in p: return "cpu"
    if "_board_" in p or "_board_mk" in p: return "board"
    if p.endswith("_die"): return "die"
    if "wafer" in p: return "wafer"
    if any(t in p for t in ("pcb", "circuit_board", "laminate", "substrate", "interposer")): return "pcb"
    if any(t in p for t in ("lens", "glass", "crucible", "carrier", "mirror", "coating",
                            "pellicle", "mask", "reticle", "stage", "frame")): return "optics"
    if any(t in p for t in ("lithonite", "ingot", "alloy", "shard", "concentrate", "sulfate",
                            "crude", "refined", "crushed", "raw_", "component")): return "ore"
    if any(t in p for t in ("powder", "nanopowder", "droplet", "sand", "silicon")): return "powder"
    if any(t in p for t in ("resin", "organics", "promoter", "dye", "quencher", "generator",
                            "source", "plasma", "slurry", "solution", "gas", "fluid", "cylinder",
                            "bucket", "polymer", "coat", "etchant", "stripper", "agent", "purge",
                            "barrier", "water", "liquid", "chemical", "doping", "copper_seed")):
        return "chem"
    return "machine"

def texture_path(key):
    kind, ns, path = split_key(key)
    if kind == "fluid":
        if ns == "minecraft":
            return VAN_DIR + "mc_water_bucket.png"
        return ITEM_DIR + path + "_bucket.png"
    if ns == "minecraft":
        return VAN_DIR + "mc_" + path + ".png"
    if ns == "ae2":
        return AE2_DIR + "ae2_" + path + ".png"
    p = ITEM_DIR + path + ".png"
    if os.path.exists(p): return p
    return BLOCK_DIR + path + "_front.png"

def main():
    edges = {}
    for f in sorted(glob.glob(os.path.join(DATA, "*", "*.json"))):
        product, ins = parse_recipe(f)
        if product is None: continue
        edges.setdefault(product, [])
        for i in ins: edges[product].append(i)

    all_inputs = collections.Counter(i for v in edges.values() for i in v)
    nodes = {}
    for k in list(edges.keys()) + list(all_inputs.keys()):
        kind, ns, path = split_key(k)
        nodes[k] = {
            "kind": kind, "ns": ns, "path": path,
            "group": group_of(k),
            "is_product": k in edges,
            "tex": texture_path(k),
            "tex_ok": os.path.exists(texture_path(k)),
        }

    # depth from root (BFS over product -> inputs)
    depth = {ROOT_KEY: 0}
    stack = [ROOT_KEY]
    while stack:
        n = stack.pop()
        for i in edges.get(n, []):
            if i not in depth:
                depth[i] = depth[n] + 1
                stack.append(i)
    for k in nodes:
        nodes[k]["depth"] = depth.get(k, -1)
        nodes[k]["on_root_line"] = k in depth

    missing = [k for k, v in nodes.items() if not v["tex_ok"]]
    by_group = collections.Counter(v["group"] for v in nodes.values())
    by_depth = collections.Counter(v["depth"] for v in nodes.values())

    out = {"root": ROOT_KEY, "nodes": nodes, "edges": edges}
    json.dump(out, open(GRAPH_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"nodes: {len(nodes)}  products: {len(edges)}  edges: {sum(len(v) for v in edges.values())}")
    print("by group:", dict(by_group))
    print("by depth (-1=parallel line):", dict(sorted(by_depth.items())))
    print(f"missing textures: {len(missing)}")
    for m in sorted(missing): print("  MISS:", m)

if __name__ == "__main__":
    main()
