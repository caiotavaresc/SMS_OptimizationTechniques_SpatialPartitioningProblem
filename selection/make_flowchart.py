"""Builds the study-selection flow diagram (PRISMA-style) from selection_records.csv.
The original search (June-July 2024) and its update (August 2026) applied the same
protocol and the same eligibility criteria (see protocol/protocol.md), so a single
flow is drawn; the two search dates only appear in the identification box.
Usage: python make_flowchart.py   (requires Graphviz 'dot' on the PATH)
Outputs: selection_flowchart.dot / .pdf / .png
"""
import csv, collections, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, 'selection_records.csv'), encoding='utf-8')))
REPOS = [('Scopus', 'Elsevier Scopus'), ('ACM', 'ACM Digital Library'), ('IEEE', 'IEEE Xplore'),
         ('Capes', 'Capes Periodicals Portal')]
ROUNDS = [('2024', 'June-July 2024'), ('2026', 'August 2026 (update)')]
LABEL = {'i1': 'i1 (not peer-reviewed / before 2018)', 'i2': 'i2 (not focused on spatial partitioning)',
         'i3': 'i3 (no empirical evaluation)', 'e1': 'e1 (grey literature / unavailable)',
         'e2': 'e2 (outside computing or mathematics)', 'e3': 'e3 (insufficient technical detail)',
         'e4': 'e4 (superseded version)'}
ORDER = ['i1', 'i2', 'i3', 'e1', 'e2', 'e3', 'e4']

ident = collections.Counter(r['repository'] for r in rows)
by_round = collections.Counter(r['round'] for r in rows)
dup = sum(r['stage'] == 'Duplicate removal' for r in rows)
elig = [r for r in rows if r['stage'] == 'Eligibility criteria']
crit = collections.Counter(c for r in elig for c in r['reason'].split(';'))
full = [r for r in rows if r['stage'] == 'Full-text reading']
fcrit = collections.Counter(c for r in full for c in r['reason'].split(';'))
inc = collections.Counter(r['repository'] for r in rows if r['decision'] == 'Included')
assert set(crit) | set(fcrit) <= set(ORDER), set(crit) | set(fcrit)

n = len(rows); scr = n - dup; ft = scr - len(elig); ninc = sum(inc.values())
assert ft - len(full) == ninc
L = '\\l'
by = L.join(f'{name}: {ident[k]}' for k, name in REPOS) + L
rd = L.join(f'{d}: {by_round[k]}' for k, d in ROUNDS) + L
cr = L.join(f'{LABEL[c]}: {crit[c]}' for c in ORDER if crit[c]) + L
fc = L.join(f'{LABEL[c]}: {fcrit[c]}' for c in ORDER if fcrit[c]) + L
incl = L.join(f'{name}: {inc[k]}' for k, name in REPOS) + L

dot = f'''digraph G {{
  graph [rankdir=TB, nodesep=0.4, ranksep=0.45, fontname="Helvetica"];
  node  [shape=box, style=rounded, fontname="Helvetica", fontsize=10];
  edge  [color=gray30, arrowsize=0.7];
  id [label="Records identified (n = {n}){L}{by}{L}Search date:{L}{rd}"];
  sc [label="Records screened (title and abstract){L}(n = {scr}){L}"];
  ft [label="Full texts assessed{L}(n = {ft}){L}"];
  in [label="Primary studies included in the mapping (n = {ninc}){L}{incl}", style="rounded,filled", fillcolor="#cfe0f6", fontname="Helvetica-Bold"];
  du [label="Duplicates removed{L}(n = {dup}){L}", style="rounded,filled", fillcolor="#f4f4f2"];
  ex [label="Excluded by eligibility criteria (n = {len(elig)}){L}criteria are not exclusive:{L}{cr}", style="rounded,filled", fillcolor="#f4f4f2"];
  ef [label="Excluded after full-text reading (n = {len(full)}){L}{fc}", style="rounded,filled", fillcolor="#f4f4f2"];
  id -> sc -> ft -> in;
  id -> du; sc -> ex; ft -> ef;
  {{rank=same; sc; du;}} {{rank=same; ft; ex;}} {{rank=same; in; ef;}}
}}'''
open(os.path.join(HERE, 'selection_flowchart.dot'), 'w', encoding='utf-8').write(dot)
for fmt in ('pdf', 'png'):
    args = ['dot', f'-T{fmt}'] + (['-Gdpi=200'] if fmt == 'png' else []) + ['selection_flowchart.dot', '-o', f'selection_flowchart.{fmt}']
    subprocess.run(args, check=True, cwd=HERE)
print('identified', n, 'duplicates', dup, 'excluded', len(elig), 'full-text excluded', len(full), 'included', ninc)
