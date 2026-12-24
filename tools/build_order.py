# -*- coding: utf-8 -*-
"""扫描「名著简牍/社会学与人类学」源目录，生成 _order.json（同名 .md/.docx 取 .md，一书一条）。"""
import os, re, json, io

SRC = r"E:\吴翔\书籍\哲学书\名著简牍\社会学与人类学"
OUT = r"C:\cj\socio\_order.json"

def stem_key(name):
    stem = os.path.splitext(name)[0]
    stem = re.sub(r"[A-Z@]{1,3}$", "", stem).strip()
    return stem

best = {}
for fn in os.listdir(SRC):
    ext = os.path.splitext(fn)[1].lower()
    if ext not in (".md", ".docx"):
        continue
    k = stem_key(fn)
    cur = best.get(k)
    if cur is None:
        best[k] = fn
    else:
        # .md 优先
        if ext == ".md" and cur.lower().endswith(".docx"):
            best[k] = fn

files = sorted(best.values(), key=lambda s: stem_key(s))
json.dump(files, io.open(OUT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("books:", len(files))
print("\n".join(files[:8]))
