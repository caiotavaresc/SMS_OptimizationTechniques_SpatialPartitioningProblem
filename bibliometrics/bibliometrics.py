"""Bibliometric figures of the 54 primary studies (supplementary material).
Usage: python bibliometrics.py   (reads ../data_extraction/data_extraction.csv)
Outputs (PDF and PNG): fig_year, fig_venue_field, fig_country, fig_family_year, fig_instance_size
"""
import csv, os, re, collections
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data_extraction', 'data_extraction.csv'), encoding='utf-8')))

INK, MUTED, GRID = '#1f1f1f', '#5f5f5f', '#e4e4e0'
PAL = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17']   # categorical slots 1-6, fixed order
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': '#bbbbbb',
                     'axes.labelcolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED})

FAMILY = {'ILP': 'Exact (MILP)', 'LA': 'Hybrid', 'RPp': 'Hybrid', 'GR': 'Hybrid', 'CCC': 'Hybrid', 'SC': 'Hybrid',
          'IH': 'Iterative heuristics', 'EM': 'Evolutionary metaheuristics', 'HC': 'Hierarchical clustering', 'Oth': 'Other'}
FAM_ORDER = ['Exact (MILP)', 'Hybrid', 'Iterative heuristics', 'Evolutionary metaheuristics', 'Hierarchical clustering', 'Other']
YEARS = list(range(2018, 2027))

def style(ax, grid_axis='y'):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis=grid_axis, color=GRID, lw=0.8)
    ax.set_axisbelow(True)

def save(fig, name):
    fig.tight_layout()
    for ext in ('pdf', 'png'):
        fig.savefig(os.path.join(HERE, f'{name}.{ext}'), dpi=200, facecolor='white')
    plt.close(fig)

def label_bars(ax, xs, tops):
    for x, t in zip(xs, tops):
        if t:
            ax.text(x, t + 0.15, str(t), ha='center', va='bottom', fontsize=9, color=INK)

# 1) studies per year, by search round
fig, ax = plt.subplots(figsize=(7, 3.4))
c24 = [sum(r['year'] == str(y) and r['round'] == '2024' for r in rows) for y in YEARS]
c26 = [sum(r['year'] == str(y) and r['round'] == '2026' for r in rows) for y in YEARS]
ax.bar(YEARS, c24, color=PAL[0], width=0.7, label='Original search (2024)', edgecolor='white', linewidth=1)
ax.bar(YEARS, c26, bottom=c24, color=PAL[1], width=0.7, label='Search update (2026)', edgecolor='white', linewidth=1)
label_bars(ax, YEARS, [a + b for a, b in zip(c24, c26)])
ax.set_xticks(YEARS); ax.set_ylabel('Number of studies'); ax.set_ylim(0, max(a + b for a, b in zip(c24, c26)) + 1.5)
ax.legend(frameon=False, loc='upper left'); style(ax)
ax.set_title('Primary studies by publication year (n = 54)', loc='left', fontsize=11, color=INK)
save(fig, 'fig_year')

# 2) venue field
cnt = collections.Counter(r['venue_field'] for r in rows)
order = ['Operations Research', 'Computer Science', 'Geographic Information Science', 'Mathematics', 'Other']
fig, ax = plt.subplots(figsize=(7, 2.8))
ys = list(range(len(order)))[::-1]
ax.barh(ys, [cnt[o] for o in order], color=PAL[0], height=0.6)
for y, o in zip(ys, order):
    ax.text(cnt[o] + 0.3, y, str(cnt[o]), va='center', fontsize=9, color=INK)
ax.set_yticks(ys); ax.set_yticklabels(order); ax.set_xlabel('Number of studies'); style(ax, 'x')
ax.set_title('Primary studies by field of the publication venue', loc='left', fontsize=11, color=INK)
save(fig, 'fig_venue_field')

# 3) first author's country
cnt = collections.Counter(r['first_author_country'] for r in rows)
order = [c for c, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))]
fig, ax = plt.subplots(figsize=(7, 5))
ys = list(range(len(order)))[::-1]
ax.barh(ys, [cnt[o] for o in order], color=PAL[0], height=0.65)
for y, o in zip(ys, order):
    ax.text(cnt[o] + 0.2, y, str(cnt[o]), va='center', fontsize=9, color=INK)
ax.set_yticks(ys); ax.set_yticklabels(order); ax.set_xlabel('Number of studies'); style(ax, 'x')
ax.set_title("Primary studies by country of the first author's affiliation", loc='left', fontsize=11, color=INK)
save(fig, 'fig_country')

# 4) technique families over time
fig, ax = plt.subplots(figsize=(7.5, 3.8))
bottom = [0] * len(YEARS)
for fam, col in zip(FAM_ORDER, PAL):
    vals = [sum(r['year'] == str(y) and FAMILY[r['technique_code']] == fam for r in rows) for y in YEARS]
    ax.bar(YEARS, vals, bottom=bottom, color=col, width=0.7, label=fam, edgecolor='white', linewidth=1)
    bottom = [b + v for b, v in zip(bottom, vals)]
label_bars(ax, YEARS, bottom)
ax.set_xticks(YEARS); ax.set_ylabel('Number of studies'); ax.set_ylim(0, max(bottom) + 1.5); style(ax)
ax.legend(frameon=False, loc='upper left', bbox_to_anchor=(1.0, 1.0), fontsize=9)
ax.set_title('Technique families by publication year', loc='left', fontsize=11, color=INK)
save(fig, 'fig_family_year')

# 5) largest instance solved (n) by technique family, log scale
def max_n(s):
    ns = [int(a) for a in re.findall(r'\(\s*(\d+)\s*[/,]', s)]
    return max(ns) if ns else None
fig, ax = plt.subplots(figsize=(7.5, 3.6))
ys = {f: len(FAM_ORDER) - 1 - i for i, f in enumerate(FAM_ORDER)}
undef = collections.Counter()
for r in rows:
    n = max_n(r['largest_instance_n_k']); f = FAMILY[r['technique_code']]
    if n is None:
        undef[f] += 1; continue
    jitter = (sum(map(ord, r['bibkey'])) % 7 - 3) * 0.05   # deterministic vertical jitter
    ax.scatter(n, ys[f] + jitter, s=42, color=PAL[0], edgecolor='white', linewidth=1.5, zorder=3)
ax.set_xscale('log'); ax.set_yticks(list(ys.values()))
ax.set_yticklabels([f + (f' ({undef[f]} undef.)' if undef[f] else '') for f in ys])
ax.set_xlabel('Number of territorial units n in the largest instance solved (log scale)'); style(ax, 'x')
ax.set_title('Instance size by technique family', loc='left', fontsize=11, color=INK)
save(fig, 'fig_instance_size')
print('figures written to', HERE)
