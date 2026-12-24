# -*- coding: utf-8 -*-
"""一册一书的生成器：读取 tools/data/<pNNN>.json，写出该册 README / SKILL-INDEX / 各卡 SKILL.md，
并回写根 README 的规模总表状态列。

用法：python tools/mkbook.py p001
"""
import os, sys, json, re, io

ROOT = r"C:\cj\socio"
DATE = "2026-12-24"

BOOK_README = """# {label} · 仓颉 Skill 项目

- 源稿：`{src}`（名著简牍 · 社会学与人类学卷）
- 编号：`{idx}`
- 作者：{author}
- 卡片：{n} 个，见 [Skill 索引](SKILL-INDEX.md)
- 格式：RIA++（R 原著锚点转述／I 方法论骨架／A1 原著应用／A2 触发场景／E 执行／B 边界）
- 边界提示：本册卡片把原著论证与其当代迁移分开；涉及田野调查、访谈记录、文本编码与社会干预的步骤只是分析框架，不替代实地取证、伦理审查与专业判断。
- 蒸馏日期：{date}
"""

CARD_TPL = """---
name: {name}
description: |
  {desc}
source_book: {label}
source_chapter: {chapter}
tags: [{tags}]
related_skills: [{related}]
---

# {title}

## R — 原著锚点 / 转述

{r}

— 以上为解析稿对应章节的中文转述或转述·推断，不是逐字引文；不得将当代操作步骤反向归为原著原文。

## I — 方法论骨架

{i}

## A1 — 原著中的应用

{a1}

## A2 — 触发场景

{a2}

## E — 可执行步骤

{steps}

**预期产出**：{out}

**判停条件**：{stop}

## B — 边界

{b}

### 使用纪律

{discipline}

## 相关 Skills

{related_list}

## 审计信息

- **V1 来源定位**：解析稿 {chapter}；R 段为中文转述或转述·推断。
- **V2 可执行性**：含触发条件、编号步骤、预期产出与判停条件。
- **V3 边界审查**：区分原著论证、解析稿评价与当代迁移应用。
- **底本**：{label}（解析稿：{src}）
- **蒸馏日期**：{date}
"""


def main(idx):
    data = json.load(io.open(os.path.join(ROOT, "tools", "data", idx + ".json"), encoding="utf-8"))
    d = os.path.join(ROOT, "books", data["dir"])
    os.makedirs(os.path.join(d, "skills"), exist_ok=True)
    names = [c["name"] for c in data["cards"]]
    rows = []
    for c in data["cards"]:
        bad = [r for r in c.get("related", []) if r not in names and not r.startswith("cangjie-")]
        if bad:
            raise SystemExit("related 指向未定义短路名：" + ", ".join(bad))
        card_dir = os.path.join(d, "skills", c["name"])
        os.makedirs(card_dir, exist_ok=True)
        txt = CARD_TPL.format(
            name=c["name"], desc=c["desc"], label=data["label"], chapter=c["chapter"],
            tags=", ".join(c["tags"]), related=", ".join(c.get("related", [])),
            title=c["title"], r=c["r"], i=c["i"], a1=c["a1"], a2=c["a2"],
            steps="\n".join(f"{k+1}. {s}" for k, s in enumerate(c["e"])),
            out=c["out"], stop=c["stop"], b=c["b"],
            discipline="\n".join("- " + s for s in c["discipline"]),
            related_list="\n".join("- `%s`" % r for r in c.get("related", [])) or "（本册暂无）",
            src=data["src"], date=DATE)
        io.open(os.path.join(card_dir, "SKILL.md"), "w", encoding="utf-8", newline="\n").write(txt)
        rows.append((c["name"], c["title"], c["one_line"]))

    io.open(os.path.join(d, "README.md"), "w", encoding="utf-8", newline="\n").write(
        BOOK_README.format(label=data["label"], src=data["src"], idx=idx, author=data["author"],
                           n=len(rows), date=DATE))
    lines = ["# %s · Skill 索引" % data["label"], "",
             "- 源稿：`%s`" % data["src"], "- 卡片数：%d" % len(rows), "",
             "| # | Skill | 名称 | 何时用 |", "|---|---|---|---|"]
    for k, (n, t, o) in enumerate(rows, 1):
        lines.append("| %d | `%s` | %s | %s |" % (k, n, t, o))
    lines.append("")
    io.open(os.path.join(d, "SKILL-INDEX.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))

    # 回写根 README 状态列
    rp = os.path.join(ROOT, "README.md")
    txt = io.open(rp, encoding="utf-8").read()
    txt = txt.replace("| %s | 待蒸馏 | `books/%s/` |" % (data["label"], data["dir"]),
                      "| %s | 已蒸馏 %d 张 | `books/%s/` |" % (data["label"], len(rows), data["dir"]))
    io.open(rp, "w", encoding="utf-8", newline="\n").write(txt)
    print("%s -> books/%s, %d 张卡" % (idx, data["dir"], len(rows)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "p001")

