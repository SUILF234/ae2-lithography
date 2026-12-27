#!/usr/bin/env python3
"""Parse real recipe JSONs and build the dependency graph (product -> inputs).

Source of truth: src/main/resources/data/ae2lithography/recipe/{chemical,crafting,lithography}/*.json
Item ids keep `namespace:path`; fluids are prefixed `fluid:` to avoid name collision.
"""
import json, os, glob, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "src/main/resources/data/ae2lithography/recipe")

def parse(path):
    d = json.load(open(path, encoding="utf-8"))
    rtype = d.get("type", "")
    inputs = []  # (kind, id)
    for ing in d.get("ingredients", []) or []:
        if "item" in ing:
            inputs.append(("item", ing["item"]))
    for fl in d.get("fluids", []) or []:
        if "fluid" in fl:
            inputs.append(("fluid", fl["fluid"]))
    # product
    res = d.get("result", {}) or {}
    product = None
    if "id" in res:      # crafting
        product = ("item", res["id"])
    elif "item" in res:  # lithography
        product = ("item", res["item"])
    elif "fluid" in res: # chemical
        product = ("fluid", res["fluid"])
    return rtype, product, inputs

def main():
    recipes = []
    edges = {}          # product key -> list of input keys
    product_set = {}    # product key -> count recipes producing it
    for f in sorted(glob.glob(os.path.join(DATA, "*", "*.json"))):
        rtype, product, inputs = parse(f)
        if product is None:
            print("WARN no product:", f); continue
        pk = f"{product[0]}:{product[1]}"
        edges.setdefault(pk, [])
        for kind, iid in inputs:
            ik = f"{kind}:{iid}"
            edges[pk].append(ik)
        product_set[pk] = product_set.get(pk, 0) + 1
        recipes.append((os.path.basename(f), pk, rtype))

    all_inputs = collections.Counter()
    for ins in edges.values():
        for i in ins:
            all_inputs[i] += 1
    products = set(edges.keys())
    leaves = [i for i in all_inputs if i not in products]

    # namespace breakdown of inputs
    ns = collections.Counter()
    for i in all_inputs:
        _, iid = i.split(":", 1)
        ns[iid.split(":", 1)[0]] += 1

    print(f"recipes: {len(recipes)}")
    print(f"products: {len(products)}")
    print(f"distinct inputs: {len(all_inputs)}")
    print(f"leaf inputs (no product recipe): {len(leaves)}")
    print("input namespace breakdown:", dict(ns))

    # reachability from creative_element
    ROOT_PK = "item:ae2lithography:creative_element"
    reach = set()
    stack = [ROOT_PK]
    while stack:
        n = stack.pop()
        if n in reach: continue
        reach.add(n)
        for i in edges.get(n, []):
            stack.append(i)
    print(f"reachable from creative_element: {len(reach)}")

    # products not reachable from root
    unreachable = products - reach
    print(f"products NOT under root: {len(unreachable)}")
    for p in sorted(unreachable)[:40]:
        print("  orphan:", p)

    # cycle detection (DFS)
    WHITE, GRAY, BLACK = 0, 1, 2
    color = collections.defaultdict(int)
    cycles = []
    def dfs(n):
        color[n] = GRAY
        for i in edges.get(n, []):
            if color[i] == GRAY:
                cycles.append((n, i))
            elif color[i] == WHITE:
                dfs(i)
        color[n] = BLACK
    for p in products:
        if color[p] == WHITE: dfs(p)
    print(f"cycles: {len(cycles)}")
    for c in cycles[:20]: print("  cycle:", c)

if __name__ == "__main__":
    main()
