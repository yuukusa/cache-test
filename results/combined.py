import matplotlib.pyplot as plt
import os

def read_mean_accumulated(path):
    """Read the 'mean,mean_accumulated' CSV block from a results file."""
    means = []
    with open(path, "r") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    start = None
    for i, ln in enumerate(lines):
        if ln.lower().startswith("mean"):
            start = i + 1
            break
    if start is None:
        raise ValueError(f"No 'mean,mean_accumulated' header found in {path}")
    for ln in lines[start:]:
        parts = ln.split(",")
        if len(parts) != 2:
            continue
        try:
            means.append(float(parts[1]))
        except ValueError:
            continue
    return means


# ---------------------------------------------------------------------------
# Configurações
# ---------------------------------------------------------------------------
ALGOS = ["greedy", "linucb", "ucb1"]

WORKLOADS = [
    ("lru",      "LRU"),
    ("mru",      "MRU"),
    ("rr",       "Aleatório (RR)"),
    ("zipfian",  "Zipfian s=1.0"),
    ("zipfian2", "Zipfian s=1.5"),
    ("mru2",     "MRU 2"),
]

TRANS_ALGOS = ["greedy", "linucb", "ucb1"]

TRANSITIONS = [
    ("zipfian-lru",   "Zipfian → LRU"),
    ("mru-lru",       "MRU → LRU"),
    ("mru2-lru",      "MRU2 → LRU"),
    ("mru2-zipfian2", "MRU2 → Zipfian s=1.5"),
]

SWITCH_ROUND = 120

# Variantes de intervalo do workload zipfian
INTERVALS = [
    ("zipfian",        "5000 ms (normal)"),
    ("zipfian-fast",   "500 ms (fast)"),
    ("zipfian-faster", "100 ms (faster)"),
]


# ---------------------------------------------------------------------------
# Imagem 1: comparação dos 3 algoritmos em 6 cargas de trabalho (grade 2x3)
# ---------------------------------------------------------------------------
def plot_workloads_combined(base, out_dir):
    fig, axes = plt.subplots(2, 3, figsize=(20, 11))
    axes = axes.flatten()

    for idx, (suffix, label) in enumerate(WORKLOADS):
        ax = axes[idx]
        for algo in ALGOS:
            path = os.path.join(base, algo, f"{algo}-{suffix}.txt")
            if not os.path.exists(path):
                print(f"WARNING: missing {path}, skipping")
                continue
            y = read_mean_accumulated(path)
            x = list(range(1, len(y) + 1))
            ax.plot(x, y, label=algo, linewidth=1.5)

        ax.set_xlabel("Número de requisições")
        ax.set_ylabel("Recompensa acumulada média")
        ax.set_title(f"Carga de trabalho: {label}")
        ax.legend()
        ax.grid(True, alpha=0.3)

    fig.suptitle("Comparação de algoritmos por carga de trabalho",
                 fontsize=15, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.97])

    out = os.path.join(out_dir, "workloads_combined.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Saved combined workloads plot to {out}")


# ---------------------------------------------------------------------------
# Imagem 2: comparação nas transições (grade 4x1)
# ---------------------------------------------------------------------------
def plot_transitions_combined(base, out_dir):
    trans_dir = os.path.join(base, "transitions")
    n = len(TRANSITIONS)
    fig, axes = plt.subplots(n, 1, figsize=(12, 5 * n))
    if n == 1:
        axes = [axes]

    for idx, (suffix, label) in enumerate(TRANSITIONS):
        ax = axes[idx]
        for algo in TRANS_ALGOS:
            path = os.path.join(trans_dir, f"{algo}-{suffix}.txt")
            if not os.path.exists(path):
                print(f"WARNING: missing {path}, skipping")
                continue
            y = read_mean_accumulated(path)
            x = list(range(1, len(y) + 1))
            ax.plot(x, y, label=algo, linewidth=1.5)

        # Linha vertical marcando a troca de carga
        first, second = label.split(" → ")
        ax.axvline(
            SWITCH_ROUND,
            color="black",
            linestyle="--",
            linewidth=1.2,
            alpha=0.8,
            label=f"Troca de carga de trabalho (rodada {SWITCH_ROUND})",
        )

        # Anotações das cargas antes/depois da troca
        ymin, ymax = ax.get_ylim()
        ax.text(SWITCH_ROUND / 2, ymax * 0.98, first,
                ha="center", va="top", fontsize=10, style="italic", color="dimgray")
        ax.text(SWITCH_ROUND + (ax.get_xlim()[1] - SWITCH_ROUND) / 2, ymax * 0.98, second,
                ha="center", va="top", fontsize=10, style="italic", color="dimgray")

        ax.set_xlabel("Número de requisições")
        ax.set_ylabel("Recompensa acumulada média")
        ax.set_title(f"Transição: {label}")
        ax.legend(loc="lower right")
        ax.grid(True, alpha=0.3)

    fig.suptitle("Recompensa média acumulada — transições de carga de trabalho",
                 fontsize=15, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.97])

    out = os.path.join(out_dir, "transitions_combined.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Saved combined transitions plot to {out}")


# ---------------------------------------------------------------------------
# Imagem 3: variantes de intervalo do workload Zipfian (grade 3x1)
# Cada subplot = um intervalo; cada curva = um algoritmo
# ---------------------------------------------------------------------------
def plot_zipfian_intervals_combined(base, out_dir):
    n = len(INTERVALS)
    fig, axes = plt.subplots(n, 1, figsize=(12, 5 * n))
    if n == 1:
        axes = [axes]

    for idx, (int_suffix, int_label) in enumerate(INTERVALS):
        ax = axes[idx]
        for algo in ALGOS:
            path = os.path.join(base, algo, f"{algo}-{int_suffix}.txt")
            if not os.path.exists(path):
                print(f"WARNING: missing {path}, skipping")
                continue
            y = read_mean_accumulated(path)
            x = list(range(1, len(y) + 1))
            ax.plot(x, y, label=algo, linewidth=1.5)

        ax.set_xlabel("Número de requisições")
        ax.set_ylabel("Recompensa acumulada média")
        ax.set_title(f"Workload Zipfian — intervalo: {int_label}")
        ax.legend(loc="lower right")
        ax.grid(True, alpha=0.3)

    fig.suptitle(
        "Comparação de algoritmos no workload Zipfian por intervalo de adaptação\n"
        "(normal = 5000 ms, fast = 500 ms, faster = 100 ms)",
        fontsize=15, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.95])

    out = os.path.join(out_dir, "zipfian_intervals_combined.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Saved Zipfian intervals plot to {out}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    base = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."
    out_dir = os.path.join(base, "plots")
    os.makedirs(out_dir, exist_ok=True)

    plot_workloads_combined(base, out_dir)
    plot_transitions_combined(base, out_dir)
    plot_zipfian_intervals_combined(base, out_dir)


if __name__ == "__main__":
    main()