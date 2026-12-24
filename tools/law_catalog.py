# -*- coding: utf-8 -*-
"""法学卷：扫描源稿目录、去重、生成 tools/catalog-law.json，并向根 README 追加「法学卷规模总表」。"""
import os, re, json, io
from pypinyin import lazy_pinyin

ROOT = r"C:\cj\socio"
SRC = r"E:\吴翔\书籍\哲学书\名著简牍\法学"
START = 79
TAIL = re.compile(r"[\s]*(SY|LY|FY|WY|TS|JG|Y|J|@)$")

files = [f for f in os.listdir(SRC) if f.lower().endswith(".md")]
keyed = {}
for f in sorted(files):
    base = f[:-3]
    k = TAIL.sub("", base)
    k = TAIL.sub("", k).strip()
    # 同名 .md/.docx 已由只取 .md 解决；同 key 多份时保留第一个
    keyed.setdefault(k, f)

rows = []
for i, (k, f) in enumerate(sorted(keyed.items()), START):
    if "《" in k and k.endswith("》"):
        author = k.split("《")[0].strip()
        title = k.split("《")[1][:-1].strip()
    else:
        author, title = "", k
    slug = "-".join(lazy_pinyin(title))
    slug = re.sub(r"[^a-z0-9\-]", "", slug.lower())
    rows.append({"idx": "p%03d" % i, "dir": "p%03d-%s" % (i, slug),
                 "label": "%s《%s》" % (author, title) if author else "《%s》" % title,
                 "author": author, "title": title, "src": f})

json.dump(rows, io.open(os.path.join(ROOT, "tools", "catalog-law.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# 与既有 78 册比对
old = json.load(io.open(os.path.join(ROOT, "tools", "catalog.json"), encoding="utf-8"))
oldset = {(o["author"], o["title"]) for o in old}
dup = [(r["label"]) for r in rows if (r["author"], r["title"]) in oldset]
print("册数=%d 重叠=%s" % (len(rows), dup or "无"))

# 追加 README 新卷表
rp = os.path.join(ROOT, "README.md")
txt = io.open(rp, encoding="utf-8").read()
if "法学卷规模总表" not in txt:
    lines = ["", "## 法学卷规模总表（%d 册）" % len(rows), "",
             "本卷为并入本库的第二个学科卷（2026-12-24 起），源稿为「名著简牍·法学」目录（同名 .md/.docx 取 .md，按作者与书名去重），"
             "编号接续 p%03d 起；上表 %d 行不因本卷改动。" % (START, len(old)), "",
             "| # | 书目 | 状态 | 目录 |", "|---|---|---|---|"]
    for r in rows:
        lines.append("| %s | %s | 待蒸馏 | `books/%s/` |" % (r["idx"][1:].lstrip("0"), r["label"], r["dir"]))
    lines.append("")
    txt = txt.rstrip("\n") + "\n" + "\n".join(lines)
    io.open(rp, "w", encoding="utf-8", newline="\n").write(txt)
    print("README 已追加法学卷表")
else:
    print("README 已有法学卷表，跳过")
