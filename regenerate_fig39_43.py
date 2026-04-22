import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import numpy as np

try:
    matplotlib.rcParams['font.family'] = 'Arial'
except Exception:
    pass
matplotlib.rcParams['axes.grid']        = False
matplotlib.rcParams['axes.facecolor']   = 'white'
matplotlib.rcParams['figure.facecolor'] = 'white'
matplotlib.rcParams['axes.edgecolor']   = 'black'
matplotlib.rcParams['axes.linewidth']   = 1.5
matplotlib.rcParams['axes.titlesize']   = 11
matplotlib.rcParams['axes.labelsize']   = 11
matplotlib.rcParams['xtick.labelsize']  = 10
matplotlib.rcParams['ytick.labelsize']  = 10
matplotlib.rcParams['legend.fontsize']  = 10
matplotlib.rcParams['figure.dpi']       = 150

PALETTE = {'AStar': '#2196F3', 'RL': '#FF5722'}

def clean_ax(ax):
    ax.set_facecolor('white')
    ax.grid(False)
    if hasattr(ax, 'set_theta_direction'):
        return
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_visible(True)
    ax.spines['bottom'].set_color('black')
    ax.spines['bottom'].set_linewidth(1.5)
    ax.spines['left'].set_visible(True)
    ax.spines['left'].set_color('black')
    ax.spines['left'].set_linewidth(1.5)
    ax.tick_params(colors='black', labelsize=10)
    for txt in [ax.title, ax.xaxis.label, ax.yaxis.label]:
        if txt.get_text():
            txt.set_fontsize(min(txt.get_fontsize(), 11))
            txt.set_color('black')
    leg = ax.get_legend()
    if leg:
        for ltext in leg.get_texts():
            ltext.set_fontsize(10)

def apply_usp_style(fig):
    fig.patch.set_facecolor('white')
    for ax in fig.get_axes():
        clean_ax(ax)


fig, axes = plt.subplots(3, 1, figsize=(14, 8),
                          gridspec_kw={'height_ratios': [1.2, 1, 1.5]})

ax1 = axes[0]
ax1.set_xlim(0, 60)
ax1.set_ylim(0, 1)
for i in range(60):
    ax1.add_patch(mpatches.Rectangle((i, 0.1), 0.85, 0.8,
                                      facecolor='#1976D2', edgecolor='white', lw=0.5))
ax1.text(30, 1.05, '1 segundo = 60 quadros (frames)', ha='center', va='bottom', fontsize=10,
         fontweight='bold', color='black', transform=ax1.transData)
ax1.set_xlabel('Tempo (segundos)', fontsize=9)
ax1.set_xticks([0, 15, 30, 45, 60])
ax1.set_xticklabels(['0s', '0.25s', '0.5s', '0.75s', '1s'], fontsize=9)
ax1.set_yticks([])
ax1.spines['left'].set_visible(False)
ax1.text(59, 0.5, '← cada quadro = 16,67 ms', ha='right', va='center', fontsize=8,
         color='gray', style='italic')

ax2 = axes[1]
ax2.set_xlim(0, 1)
ax2.set_ylim(0, 1)
segments = [
    ('Renderização\n(GPU)', 0.35, '#5C6BC0'),
    ('Física',             0.20, '#66BB6A'),
    ('Lógica de jogo',     0.25, '#FFA726'),
    ('IA — A*\n0,0001 ms', 0.015, '#2196F3'),
    ('IA — RL\n0,341%',    0.025, '#FF5722'),
    ('Margem livre',       0.16,  '#E0E0E0'),
]
x = 0
for label, w, color in segments:
    ax2.add_patch(mpatches.Rectangle((x, 0.15), w, 0.7,
                                      facecolor=color, edgecolor='white', lw=0.8))
    if w > 0.04:
        ax2.text(x + w / 2, 0.5, label, ha='center', va='center',
                 fontsize=7.5, color='white', fontweight='bold')
    x += w
ax2.annotate('A*: 0,0001 ms', xy=(0.795, 0.85), xytext=(0.75, 1.05),
             fontsize=8, color='#2196F3', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#2196F3', lw=1))
ax2.annotate('RL: 0,057 ms\n(difícil de ver)', xy=(0.81, 0.85), xytext=(0.82, 1.05),
             fontsize=8, color='#FF5722', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#FF5722', lw=1))
ax2.set_xlim(0, 1)
ax2.set_ylim(0, 1.3)
ax2.set_yticks([])
ax2.set_xticks([0, 0.5, 1.0])
ax2.set_xticklabels(['0 ms', '8,33 ms', '16,67 ms'], fontsize=9)
ax2.set_xlabel('ms por quadro', fontsize=9)

ax3 = axes[2]
ax3.set_xscale('log')
algorithms = ['RL (Rede Neural)', 'A* (A-star)']
costs = [0.0569, 0.0001]
colors_bar = ['#FF5722', '#2196F3']
y_pos = [1, 0]
ax3.barh(y_pos, costs, color=colors_bar, height=0.4, edgecolor='none')
for yi, (label, val) in enumerate(zip(algorithms, costs)):
    ax3.text(val * 1.3, yi, f'{val:.4f} ms', va='center', fontsize=9,
             color=colors_bar[yi], fontweight='bold')
ax3.axvline(1000 / 60, color='red', lw=1.5, ls='--', alpha=0.7,
            label='Orçamento total (16,67 ms)')
ax3.set_yticks(y_pos)
ax3.set_yticklabels(algorithms, fontsize=9)
ax3.set_xlabel('ms por quadro, por agente', fontsize=9)
ax3.set_xlim(1e-5, 100)
ax3.legend(fontsize=8, loc='lower right')

ax3.text(0.72, 0.08, 'A*: 0,0037% do orçamento\nRL: 0,341% do orçamento',
         transform=ax3.transAxes, fontsize=8, color='gray', ha='right',
         va='bottom', style='italic')

plt.tight_layout()
apply_usp_style(fig)
plt.tight_layout()
plt.savefig('fig39_frame_budget.png', dpi=150, bbox_inches='tight')
plt.close()
print("fig39 saved")


map_labels  = ['Horizontal', 'Vertical', 'Mapa Completo']
astar_vals  = [0.0119, 0.0174, 0.0370]
rl_vals     = [0.462,  2.840,  3.460]
ratios      = [39, 163, 92]

fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(len(map_labels))
w = 0.35
bars_a = ax.bar(x - w/2, astar_vals, w, color='#2196F3', label='A* (A-star)', edgecolor='white')
bars_r = ax.bar(x + w/2, rl_vals,    w, color='#FF5722', label='RL (Rede Neural)', edgecolor='white')

ax.set_yscale('log')
ax.set_xticks(x)
ax.set_xticklabels(map_labels, fontsize=10)
ax.set_ylabel('Custo de CPU (ms por segundo de jogo)', fontsize=10)
ax.legend(fontsize=9)

for xi, (av, rv, ratio) in enumerate(zip(astar_vals, rl_vals, ratios)):
    ax.text(xi - w/2, av * 1.3, f'{av:.4f}', ha='center', va='bottom',
            fontsize=8, color='#2196F3')
    ax.text(xi + w/2, rv * 1.3, f'{ratio}×\nmais caro', ha='center', va='bottom',
            fontsize=8.5, color='#D32F2F', fontweight='bold')
    ax.text(xi + w/2, rv * 0.55, f'{rv:.3f}', ha='center', va='top',
            fontsize=8, color='white', fontweight='bold')

ax.yaxis.set_major_formatter(mticker.FuncFormatter(
    lambda y, _: f'{y:.3f} ms' if y < 0.1 else f'{y:.3f} ms'))
ax.text(0.5, -0.12,
        'Escala logarítmica. Cada barra representa o custo mediano para 1 agente.\n'
        'A razão acima de cada par indica quantas vezes o RL é mais caro que o A*.',
        ha='center', va='top', transform=ax.transAxes, fontsize=8, style='italic', color='gray')

plt.tight_layout()
apply_usp_style(fig)
plt.tight_layout()
plt.savefig('fig40_cpu_cost_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print("fig40 saved")


FRAME_BUDGET_MS = 16.67

rl_cost_per_frame = 4.445 / (60 * 10)
astar_burst_cost = 0.00955
astar_avg_cost   = 4.445e-2 / 600

n_agents = np.linspace(1, 5000, 500)
rl_pct   = (n_agents * rl_cost_per_frame / FRAME_BUDGET_MS) * 100
as_avg_pct   = (n_agents * astar_avg_cost   / FRAME_BUDGET_MS) * 100

fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(n_agents, rl_pct,     color='#FF5722', lw=2.5, label='RL (Rede Neural)')
ax.plot(n_agents, as_avg_pct, color='#2196F3', lw=2,   label='A* (média por quadro)')

ax.axhline(100, color='red',    lw=1.5, ls=':', alpha=0.8)
ax.axhline(50,  color='orange', lw=1.0, ls=':', alpha=0.6)
ax.axhline(25,  color='green',  lw=1.0, ls=':', alpha=0.6)
ax.axhline(5,   color='blue',   lw=1.0, ls=':', alpha=0.4)

ax.text(4950, 102, 'Zona crítica — travamentos',         fontsize=8, color='red',    ha='right', va='bottom')
ax.text(4950,  52, 'Impacto severo — FPS começa a cair', fontsize=8, color='orange', ha='right', va='bottom')
ax.text(4950,  27, 'Impacto moderado',                   fontsize=8, color='green',  ha='right', va='bottom')
ax.text(4950,   7, 'Impacto leve — imperceptível',       fontsize=8, color='#2196F3',ha='right', va='bottom')

n_as = 5000
a_as = (n_as * astar_avg_cost / FRAME_BUDGET_MS) * 100
ax.annotate(f'A*: mesmo com 5.000 agentes\nusa só {a_as:.1f}% do orçamento',
            xy=(n_as, a_as), xytext=(3000, 15),
            fontsize=8, color='#1565C0',
            arrowprops=dict(arrowstyle='->', color='#1565C0', lw=1.2))

n_rl_cross = FRAME_BUDGET_MS / rl_cost_per_frame
ax.axvline(n_rl_cross, color='#FF5722', ls=':', lw=1.2, alpha=0.7)
ax.text(n_rl_cross + 60, 105, f'RL atinge 100%\naos {n_rl_cross:.0f} agentes',
        fontsize=8, color='#BF360C',
        bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='#FF5722', alpha=0.8))

ax.set_xlabel('Número de Agentes', fontsize=10)
ax.set_ylabel('% do Orçamento de CPU Consumido (por quadro)', fontsize=10)
ax.set_ylim(0, 160)
ax.set_xlim(0, 5000)
ax.xaxis.set_major_locator(mticker.MultipleLocator(1000))
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{int(v):,}'.replace(',', '.')))
ax.legend(fontsize=9, loc='upper left')
ax.yaxis.set_major_formatter(mticker.PercentFormatter())

plt.tight_layout()
apply_usp_style(fig)
plt.tight_layout()
plt.savefig('fig41_scalability.png', dpi=150, bbox_inches='tight')
plt.close()
print("fig41 saved")


fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7))

T = 10

repath_times = [0.3, 1.8, 4.1, 6.2, 8.7]
spike_height = 0.012

ax1.set_facecolor('#E3F2FD')
for t in repath_times:
    ax1.bar(t, spike_height, width=0.1, color='#2196F3', edgecolor='#1565C0', linewidth=0.8)
    ax1.text(t, spike_height * 1.08, f'{spike_height:.3f} ms', ha='center', va='bottom',
             fontsize=8, color='#1565C0', fontweight='bold')

ax1.text(4.5, spike_height * 0.5,
         'Sem custo de IA\nentre recálculos',
         ha='center', va='center', fontsize=9, color='gray',
         bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='gray', alpha=0.7))

total_astar = len(repath_times) * spike_height
ax1.text(0.99, 0.92, f'{len(repath_times)} recálculos × {spike_height:.3f} ms = {total_astar:.3f} ms total em {T} seg',
         transform=ax1.transAxes, ha='right', va='top', fontsize=9, color='#1565C0', fontweight='bold',
         bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='#1565C0', alpha=0.9))

ax1.set_ylabel('ms por decisão', fontsize=9)
ax1.set_title('A* — Recalcula o caminho APENAS quando necessário (≈ 3–5× por episódio)',
              fontsize=10, color='#1565C0', fontweight='bold')
ax1.set_xlim(0, T)
ax1.set_ylim(0, 0.022)
ax1.set_xticks([0, 2, 4, 6, 8, 10])
ax1.set_xticklabels([f'{i}s' for i in [0, 2, 4, 6, 8, 10]])

ax2.set_facecolor('#FBE9E7')
rl_cost = 0.0569
fps = 60
dt = 1.0 / fps
t_vals = np.arange(0, T, dt)
ax2.bar(t_vals, [rl_cost] * len(t_vals), width=dt * 0.85,
        color='#FF5722', edgecolor='none', alpha=0.75)

ax2.annotate('Cada barra =\nrede neural\n(0.0569 ms)',
             xy=(0.25, rl_cost), xytext=(1.0, rl_cost * 1.5),
             fontsize=8, color='#BF360C',
             arrowprops=dict(arrowstyle='->', color='#BF360C', lw=1.2))

total_rl = len(t_vals) * rl_cost
ax2.text(0.99, 0.92,
         f'{len(t_vals)} inferências × {rl_cost:.4f} ms = {total_rl:.1f} ms total em {T} seg',
         transform=ax2.transAxes, ha='right', va='top', fontsize=9, color='#BF360C', fontweight='bold',
         bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='#BF360C', alpha=0.9))

ax2.set_ylabel('ms por decisão', fontsize=9)
ax2.set_title('RL (Rede Neural) — Processa a CADA quadro, 60× por segundo',
              fontsize=10, color='#BF360C', fontweight='bold')
ax2.set_xlim(0, T)
ax2.set_ylim(0, rl_cost * 1.5)
ax2.set_xticks([0, 2, 4, 6, 8, 10])
ax2.set_xticklabels([f'{i}s' for i in [0, 2, 4, 6, 8, 10]])
ax2.set_xlabel('Tempo (segundos)', fontsize=9)

ratio = total_rl / total_astar
fig.text(0.5, 0.01,
         f'Razão: RL acumula {ratio:.0f}× mais custo total de CPU no mesmo episódio',
         ha='center', va='bottom', fontsize=10, color='#BF360C', fontweight='bold',
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#FFF3E0', edgecolor='#FF5722', alpha=0.9))

plt.tight_layout(rect=[0, 0.05, 1, 1])
apply_usp_style(fig)
# Keep the colored backgrounds for these panels (they're part of the encoding)
ax1.set_facecolor('#E3F2FD')
ax2.set_facecolor('#FBE9E7')
plt.tight_layout(rect=[0, 0.05, 1, 1])
plt.savefig('fig42_decision_pattern.png', dpi=150, bbox_inches='tight')
plt.close()
print("fig42 saved")


astar_cost_pf = 0.0497 / (60 * 10)
rl_cost_pf    = 0.0069
budget        = 16.67

agent_counts = [1, 10, 50, 100]
astar_pcts   = [n * astar_cost_pf / budget * 100 for n in agent_counts]
rl_pcts      = [n * rl_cost_pf    / budget * 100 for n in agent_counts]

fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(14, 6))

y_positions = np.arange(len(agent_counts)) * 1.5
bar_h = 0.5
for i, (n, ap, rp) in enumerate(zip(agent_counts, astar_pcts, rl_pcts)):
    y = y_positions[i]
    ax_left.barh(y + bar_h/2 + 0.02, ap, height=bar_h, color='#2196F3', edgecolor='none')
    ax_left.barh(y - bar_h/2 - 0.02, rp, height=bar_h, color='#FF5722', edgecolor='none')
    ax_left.text(ap + 0.1, y + bar_h/2 + 0.02, f'{ap:.3f}%', va='center', fontsize=8.5, color='#1565C0')
    ax_left.text(rp + 0.1, y - bar_h/2 - 0.02, f'{rp:.3f}%', va='center', fontsize=8.5, color='#BF360C')

ax_left.set_yticks(y_positions)
ax_left.set_yticklabels([f'{n} agentes' for n in agent_counts], fontsize=9)
ax_left.set_xlabel('% do núcleo de CPU consumido por quadro', fontsize=9)
ax_left.axvline(100, color='red', ls='--', lw=1.5, alpha=0.7)
ax_left.axvline(25,  color='orange', ls=':', lw=1, alpha=0.6)

legend_patches = [
    mpatches.Patch(color='#2196F3', label='A* (A-star)'),
    mpatches.Patch(color='#FF5722', label='RL (Rede Neural)'),
    mpatches.Patch(color='red', label='Limite máximo (60 FPS)', fill=False, linestyle='--'),
    mpatches.Patch(color='orange', label='Impacto severo (25%)', fill=False, linestyle=':'),
]
ax_left.legend(handles=legend_patches, fontsize=8, loc='lower right')

n_range = np.logspace(0, 4, 300)
ax_right.semilogx(n_range, [n * astar_cost_pf / budget * 100 for n in n_range],
                  color='#2196F3', lw=2.5, label='A* (A-star)')
ax_right.semilogx(n_range, [n * rl_cost_pf / budget * 100 for n in n_range],
                  color='#FF5722', lw=2.5, label='RL (Rede Neural)')

ax_right.axhline(100, color='red', ls='--', lw=1.5, alpha=0.8)
ax_right.set_xlabel('Número de agentes', fontsize=9)
ax_right.set_ylabel('% do núcleo de CPU consumido', fontsize=9)
ax_right.set_ylim(0, 200)
ax_right.legend(fontsize=9)

n_rl_100 = budget / rl_cost_pf
n_as_100 = budget / astar_cost_pf
ax_right.axvline(n_rl_100, color='#FF5722', ls=':', lw=1.2, alpha=0.7)
ax_right.text(n_rl_100 * 1.1, 105,
              f'Com RL 300 agentes já\nconsomem 100% do núcleo',
              fontsize=8, color='#BF360C',
              bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='#FF5722', alpha=0.8))
ax_right.text(1.2, 15,
              f'Com A*: 1.000 agentes usam\napenas 2.2% de 1 núcleo',
              fontsize=8, color='#1565C0',
              bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='#2196F3', alpha=0.8))
ax_right.yaxis.set_major_formatter(mticker.PercentFormatter())

plt.tight_layout()
apply_usp_style(fig)
plt.tight_layout()
plt.savefig('fig43_hardware_analogy.png', dpi=150, bbox_inches='tight')
plt.close()
print("fig43 saved")

print("\nAll fig39-43 regenerated with USP/ESALQ formatting.")
