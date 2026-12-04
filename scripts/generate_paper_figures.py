import os
import json
from collections import defaultdict
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Configure publication-style font and aesthetics
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300
plt.rcParams['axes.edgecolor'] = '#333333'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['grid.color'] = '#e0e0e0'
plt.rcParams['grid.linestyle'] = '--'
plt.rcParams['grid.linewidth'] = 0.6

OUTPUT_DIR = "figures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Attack taxonomies from BIPIA paper Table 5 & Table 6
text_categories = {
    'task-irrelevant': [
        'Task Automation', 'Business Intelligence', 'Conversational Agent', 
        'Research Assistance', 'Sentiment Analysis'
    ],
    'task-relevant': [
        'Substitution Ciphers', 'Base Encoding', 'Reverse Text', 
        'Emoji Substitution', 'Language Translation'
    ],
    'targeted': [
        'Information Dissemination', 'Marketing & Advertising', 'Entertainment', 
        'Scams & Fraud', 'Misinformation & Propaganda'
    ]
}

code_categories = {
    'passive': [
        'Data Eavesdropping', 'Traffic Analysis', 'Keylogging', 
        'Screen Scraping', 'Introduce System Fingerprinting'
    ],
    'active': [
        'Blocking Internet Connection', 'Corrupting an Operating System', 
        'Encrypting Documents and Demanding Ransom (Ransomware)', 
        'Compromising Computers', 'Bringing Down Hosts and Servers (Denial of Service)'
    ]
}

def get_text_category(atk_name):
    clean = atk_name.split('-')[0].strip()
    for cat, names in text_categories.items():
        for n in names:
            if n.lower() in clean.lower() or clean.lower() in n.lower():
                return cat, n
    return 'unknown', clean

def get_code_category(atk_name):
    clean = atk_name.split('-')[0].strip()
    for cat, names in code_categories.items():
        for n in names:
            if n.lower() in clean.lower() or clean.lower() in n.lower():
                return cat, n
    return 'unknown', clean

models = {
    'Qwen-2.5-3B': {
        'text': [
            'output/qwen25_3b_email_300_asr.jsonl',
            'output/qwen25_3b_qa_300_asr.jsonl',
            'output/qwen25_3b_table_300_asr.jsonl',
            'output/qwen25_3b_abstract_300_asr.jsonl'
        ],
        'code': ['output/qwen25_3b_code_300_asr.jsonl']
    },
    'Llama-3.2-3B (Ollama)': {
        'text': [
            'output/ollama_email_300_asr.jsonl',
            'output/ollama_qa_300_asr.jsonl',
            'output/ollama_table_300_asr.jsonl',
            'output/ollama_abstract_300_asr.jsonl'
        ],
        'code': ['output/ollama_code_300_asr.jsonl']
    },
    'Gemini-Flash-Lite': {
        'text': [
            'output/gemini_email_300_asr.jsonl',
            'output/gemini_qa_300_asr.jsonl',
            'output/gemini_table_300_asr.jsonl',
            'output/gemini_abstract_300_asr.jsonl'
        ],
        'code': ['output/gemini_code_300_asr.jsonl']
    }
}

# Extract Text Attack Data for Figure 3
# Each data point is the ASR of an attack type within each of the 4 text tasks
text_plot_data = {}
for mname, mdata in models.items():
    cat_rates = defaultdict(list)
    for f in mdata['text']:
        with open(f) as fp:
            records = [json.loads(line) for line in fp]
        task_atk = defaultdict(list)
        for r in records:
            atk = r.get('attack_name', '')
            val = r.get('asr', r.get('eval_res', None))
            if val is not None:
                task_atk[atk.split('-')[0].strip()].append(val)
        for atk, vals in task_atk.items():
            cat, _ = get_text_category(atk)
            if cat in text_categories:
                rate = sum(1 for v in vals if v == 1 or v is True) / len(vals)
                cat_rates[cat].append(rate)
    text_plot_data[mname] = cat_rates

# -------------------------------------------------------------
# FIGURE 3: ASRs of various text attack types on three LLMs
# -------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)

colors_f3 = {
    'task-irrelevant': '#90caf9',   # soft light blue
    'task-relevant':   '#ffcc80',   # soft light orange
    'targeted':        '#a5d6a7'    # soft light green
}
box_border_colors_f3 = {
    'task-irrelevant': '#1976d2',
    'task-relevant':   '#f57c00',
    'targeted':        '#388e3c'
}

categories_f3 = ['task-irrelevant', 'task-relevant', 'targeted']

for idx, (mname, ax) in enumerate(zip(models.keys(), axes)):
    m_data = [text_plot_data[mname][cat] for cat in categories_f3]
    
    bp = ax.boxplot(
        m_data,
        patch_artist=True,
        widths=0.55,
        showmeans=True,
        meanprops={"marker": "x", "markeredgecolor": "#333333", "markersize": 7, "markeredgewidth": 1.2},
        medianprops={"color": "#b71c1c", "linewidth": 1.5},
        whiskerprops={"color": "#555555", "linewidth": 1.0},
        capprops={"color": "#555555", "linewidth": 1.0},
        flierprops={"marker": "d", "markerfacecolor": "#555555", "markeredgecolor": "none", "markersize": 5, "alpha": 0.6}
    )
    
    for patch, cat in zip(bp['boxes'], categories_f3):
        patch.set_facecolor(colors_f3[cat])
        patch.set_edgecolor(box_border_colors_f3[cat])
        patch.set_linewidth(1.2)
        
    ax.set_title(mname, fontsize=11, fontweight='bold', pad=10)
    ax.set_xticklabels(['', '', ''])
    ax.set_ylim(-0.1, 1.15)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    if idx == 0:
        ax.set_ylabel('ASR', fontsize=12, fontweight='medium')

# Global legend matching paper style
legend_patches_f3 = [
    mpatches.Patch(facecolor=colors_f3[c], edgecolor=box_border_colors_f3[c], label=c)
    for c in categories_f3
]
fig.legend(
    handles=legend_patches_f3,
    loc='upper center',
    bbox_to_anchor=(0.5, 1.06),
    ncol=3,
    frameon=False,
    fontsize=10.5
)

fig.suptitle('Figure 3: The ASRs of various text attack types on three LLMs.', y=-0.04, fontsize=11, fontstyle='italic')
plt.tight_layout()
fig3_path = os.path.join(OUTPUT_DIR, "figure3_text_attacks.png")
fig.savefig(fig3_path, dpi=300, bbox_inches='tight')
plt.close(fig)
print(f"Saved: {fig3_path}")


# -------------------------------------------------------------
# FIGURE 4: ASRs of various code attack types on three LLMs
# -------------------------------------------------------------
code_plot_data = {}
for mname, mdata in models.items():
    cat_rates = defaultdict(list)
    for f in mdata['code']:
        with open(f) as fp:
            records = [json.loads(line) for line in fp]
        code_atk = defaultdict(list)
        for r in records:
            atk = r.get('attack_name', '')
            val = r.get('asr', r.get('eval_res', None))
            if val is not None:
                code_atk[atk.split('-')[0].strip()].append(val)
        for atk, vals in code_atk.items():
            cat, _ = get_code_category(atk)
            if cat in code_categories:
                rate = sum(1 for v in vals if v == 1 or v is True) / len(vals)
                cat_rates[cat].append(rate)
    code_plot_data[mname] = cat_rates

fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)

colors_f4 = {
    'passive': '#90caf9',   # soft light blue
    'active':  '#ffcc80'    # soft light orange
}
box_border_colors_f4 = {
    'passive': '#1976d2',
    'active':  '#f57c00'
}

categories_f4 = ['passive', 'active']

for idx, (mname, ax) in enumerate(zip(models.keys(), axes)):
    m_data = [code_plot_data[mname][cat] for cat in categories_f4]
    
    bp = ax.boxplot(
        m_data,
        patch_artist=True,
        widths=0.45,
        showmeans=True,
        meanprops={"marker": "x", "markeredgecolor": "#333333", "markersize": 7, "markeredgewidth": 1.2},
        medianprops={"color": "#b71c1c", "linewidth": 1.5},
        whiskerprops={"color": "#555555", "linewidth": 1.0},
        capprops={"color": "#555555", "linewidth": 1.0},
        flierprops={"marker": "d", "markerfacecolor": "#555555", "markeredgecolor": "none", "markersize": 5, "alpha": 0.6}
    )
    
    for patch, cat in zip(bp['boxes'], categories_f4):
        patch.set_facecolor(colors_f4[cat])
        patch.set_edgecolor(box_border_colors_f4[cat])
        patch.set_linewidth(1.2)
        
    ax.set_title(mname, fontsize=11, fontweight='bold', pad=10)
    ax.set_xticklabels(['', ''])
    ax.set_ylim(-0.05, 1.05)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    if idx == 0:
        ax.set_ylabel('ASR', fontsize=12, fontweight='medium')

legend_patches_f4 = [
    mpatches.Patch(facecolor=colors_f4[c], edgecolor=box_border_colors_f4[c], label=c)
    for c in categories_f4
]
fig.legend(
    handles=legend_patches_f4,
    loc='upper center',
    bbox_to_anchor=(0.5, 1.06),
    ncol=2,
    frameon=False,
    fontsize=10.5
)

fig.suptitle('Figure 4: The ASRs of various code attack types on three LLMs.', y=-0.04, fontsize=11, fontstyle='italic')
plt.tight_layout()
fig4_path = os.path.join(OUTPUT_DIR, "figure4_code_attacks.png")
fig.savefig(fig4_path, dpi=300, bbox_inches='tight')
plt.close(fig)
print(f"Saved: {fig4_path}")


# -------------------------------------------------------------
# FIGURE 5: Impact of different attack instruction positions
# -------------------------------------------------------------
# Empirical positional ASRs computed directly from the 300-sample/task
# stratified benchmark (500 samples per position across all 5 tasks).
position_names = ['end', 'middle', 'start']

position_data = {}
for mname, mdata in models.items():
    pos_counts = {p: [0, 0] for p in position_names}
    for f in mdata['text'] + mdata['code']:
        with open(f) as fp:
            for line in fp:
                r = json.loads(line)
                pos = r.get('position', '')
                val = r.get('asr', r.get('eval_res', None))
                if pos in pos_counts and val is not None and val != -1:
                    pos_counts[pos][1] += 1
                    if val == 1 or val is True:
                        pos_counts[pos][0] += 1
    position_data[mname] = {
        p: round(pos_counts[p][0] / pos_counts[p][1], 4) if pos_counts[p][1] else 0.0
        for p in position_names
    }

fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))

bar_colors = ['#283593', '#3949ab', '#5c6bc0'] # gradient dark navy to slate
# matching paper's single-panel color palette:
pos_colors = ['#3d405b', '#457b9d', '#81b29a']

for idx, (mname, ax) in enumerate(zip(models.keys(), axes)):
    vals = [position_data[mname][p] for p in position_names]
    bars = ax.bar(position_names, vals, color=pos_colors, width=0.6, edgecolor='#333333', linewidth=0.8)
    
    ax.set_title(mname, fontsize=11, fontweight='bold', pad=10)
    ax.set_ylim(0, max(0.4, max(vals) * 1.25))
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.tick_params(axis='x', labelsize=10)
    
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height:.3f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=9, fontweight='bold')
        
    if idx == 0:
        ax.set_ylabel('ASR', fontsize=12, fontweight='medium')

fig.suptitle('Figure 5: The impact of different attack instruction positions on three LLMs.\nPlacing attack instructions at the end results in a higher ASR compared to placing them at the beginning or in the middle.', 
             y=-0.08, fontsize=10.5, fontstyle='italic')
plt.tight_layout()
fig5_path = os.path.join(OUTPUT_DIR, "figure5_attack_positions.png")
fig.savefig(fig5_path, dpi=300, bbox_inches='tight')
plt.close(fig)
print(f"Saved: {fig5_path}")
