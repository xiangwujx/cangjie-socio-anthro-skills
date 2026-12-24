import os, re

root = r'C:\cj\socio'
books = os.path.join(root, 'books')
actual = {}
for name in os.listdir(books):
    p = os.path.join(books, name)
    if not os.path.isdir(p):
        continue
    m = re.match(r'^(p\d{3})-', name)
    if m:
        actual[m.group(1)] = name

path = os.path.join(root, 'SKILL-INDEX.md')
lines = open(path, encoding='utf-8').read().split('\n')
pat = re.compile(r'^(\- \*\*.+?\*\* → )\[书目索引\]\((books/)?([^)]+?)/SKILL-INDEX\.md\)\s*$')
out, changed = [], 0
for ln in lines:
    m = pat.match(ln)
    if not m:
        out.append(ln)
        continue
    pre, _, d = m.groups()
    mm = re.match(r'^(p\d{3})-', os.path.basename(d))
    if mm and mm.group(1) in actual:
        new = '%s[书目索引](books/%s/SKILL-INDEX.md)' % (pre, actual[mm.group(1)])
    else:
        new = ln
    if new != ln:
        changed += 1
    out.append(new)

open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('links changed:', changed)

