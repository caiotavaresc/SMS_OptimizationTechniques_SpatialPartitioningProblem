"""Builds the study-selection flow diagram (PRISMA-style) from selection_records.csv.
The original search (June-July 2024) and its update (August 2026) are drawn side by
side. Both applied the same protocol and eligibility criteria (protocol/protocol.md),
so every criterion is listed in both flows, including those with zero exclusions.
Usage: python make_flowchart.py   (requires Graphviz 'dot' on the PATH)
Outputs: selection_flowchart.dot / .pdf / .png
"""
import csv, collections, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, 'selection_records.csv'), encoding='utf-8')))
REPOS = ['Scopus', 'ACM', 'IEEE', 'Capes']
LABEL = {'i1': 'i1 (not peer-reviewed / before 2018)', 'i2': 'i2 (not focused on spatial partitioning)',
         'i3': 'i3 (no empirical evaluation)', 'e1': 'e1 (grey literature / unavailable)',
         'e2': 'e2 (outside computing or mathematics)', 'e3': 'e3 (insufficient technical detail)',
         'e4': 'e4 (superseded version)'}
ORDER = ['i1', 'i2', 'i3', 'e1', 'e2', 'e3', 'e4']
L = '\\l'


def stats(rnd):
    R = [r for r in rows if r['round'] == rnd]
    ident = collections.Counter(r['repository'] for r in R)
    dup = sum(r['stage'] == 'Duplicate removal' for r in R)
    elig = [r for r in R if r['stage'] == 'Eligibility criteria']
    crit = collections.Counter(c for r in elig for c in r['reason'].split(';'))
    full = [r for r in R if r['stage'] == 'Full-text reading']
    fcrit = collections.Counter(c for r in full for c in r['reason'].split(';'))
    inc = collections.Counter(r['repository'] for r in R if r['decision'] == 'Included')
    assert set(crit) | set(fcrit) <= set(ORDER), set(crit) | set(fcrit)
    return ident, dup, elig, crit, full, fcrit, inc


def block(rnd, title, date):
    ident, dup, elig, crit, full, fcrit, inc = stats(rnd)
    n = sum(ident.values()); scr = n - dup; ft = scr - len(elig); ninc = sum(inc.values())
    assert ft - len(full) == ninc
    by = L.join(f'{r}: {ident[r]}' for r in REPOS) + L
    cr = L.join(f'{LABEL[c]}: {crit[c]}' for c in ORDER) + L        # same list in both rounds
    fc = L.join(f'{LABEL[c]}: {fcrit[c]}' for c in ORDER if fcrit[c]) + L
    incl = L.join(f'{r}: {inc[r]}' for r in REPOS) + L
    p = rnd
    return f'''
  subgraph cluster_{p} {{ label="{title}\\n({date})"; fontname="Helvetica-Bold"; fontsize=12; style=rounded; color=gray60;
    id_{p}  [label="Records identified (n = {n}){L}{by}"];
    sc_{p}  [label="Records screened (title and abstract){L}(n = {scr}){L}"];
    ft_{p}  [label="Full texts assessed{L}(n = {ft}){L}"];
    in_{p}  [label="Studies included (n = {ninc}){L}{incl}", style="rounded,filled", fillcolor="#e8f0fb"];
    du_{p}  [label="Duplicates removed{L}(n = {dup}){L}", fillcolor="#f4f4f2", style="rounded,filled"];
    ex_{p}  [label="Excluded by eligibility criteria (n = {len(elig)}){L}criteria are not exclusive:{L}{cr}", fillcolor="#f4f4f2", style="rounded,filled"];
    ef_{p}  [label="Excluded after full-text reading (n = {len(full)}){L}{fc}", fillcolor="#f4f4f2", style="rounded,filled"];
    id_{p} -> sc_{p} -> ft_{p} -> in_{p};
    id_{p} -> du_{p}; sc_{p} -> ex_{p}; ft_{p} -> ef_{p};
    {{rank=same; sc_{p}; du_{p};}} {{rank=same; ft_{p}; ex_{p};}} {{rank=same; in_{p}; ef_{p};}}
  }}''', ninc


b1, n1 = block('2024', 'Original search', 'June-July 2024')
b2, n2 = block('2026', 'Search update', 'August 2026')
dot = f'''digraph G {{
  graph [rankdir=TB, nodesep=0.35, ranksep=0.45, fontname="Helvetica"];
  node  [shape=box, style=rounded, fontname="Helvetica", fontsize=10];
  edge  [color=gray30, arrowsize=0.7];
{b1}
{b2}
  total [label="Primary studies included in the mapping\\n(n = {n1 + n2})", style="rounded,filled", fillcolor="#cfe0f6", fontname="Helvetica-Bold"];
  in_2024 -> total; in_2026 -> total;
}}'''
open(os.path.join(HERE, 'selection_flowchart.dot'), 'w', encoding='utf-8').write(dot)
for fmt in ('pdf', 'png'):
    args = ['dot', f'-T{fmt}'] + (['-Gdpi=200'] if fmt == 'png' else []) + ['selection_flowchart.dot', '-o', f'selection_flowchart.{fmt}']
    subprocess.run(args, check=True, cwd=HERE)
print('total', n1 + n2)
