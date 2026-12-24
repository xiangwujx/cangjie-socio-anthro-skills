import json, sys
REQ = ["name","title","one_line","desc","chapter","tags","related","r","i","a1","a2","e","out","stop","b","discipline"]
bad = 0
for p in sys.argv[1:]:
    d = json.load(open(f"tools/data/{p}.json", encoding="utf-8"))
    names = {c["name"] for c in d["cards"]}
    for c in d["cards"]:
        miss = [k for k in REQ if k not in c]
        if miss:
            bad += 1
            print(f"{p} {c.get('name')} MISSING:{','.join(miss)}")
        badrel = [x for x in c.get("related", []) if x not in names]
        if badrel:
            bad += 1
            print(f"{p} {c.get('name')} BAD_RELATED:{','.join(badrel)}")
    print(f"{p} cards={len(d['cards'])}")
print("OK" if bad == 0 else f"PROBLEMS={bad}")
