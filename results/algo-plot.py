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


WORKLOADS = [
    ("lru",      "LRU"),
    ("mru",      "MRU"),
    ("rr",       "Random (RR)"),
    ("zipfian",  "Zipfian s=1.0"),
    ("zipfian2", "Zipfian s=1.5"),
    ("mru2",     "MRU 2"),
]

ALGOS = ["greedy", "linucb", "ucb1"]


def plot_workload(base, suffix, label, out_dir):
    plt.figure(figsize=(10, 6))
    for algo in ALGOS:
        path = os.path.join(base, algo, f"{algo}-{suffix}.txt")
        if not os.path.exists(path):
            print(f"WARNING: missing {path}, skipping")
            continue
        y = read_mean_accumulated(path)
        x = list(range(1, len(y) + 1))
        plt.plot(x, y, label=algo, linewidth=1.5)

    plt.xlabel("Number of requests")
    plt.ylabel("Mean accumulated reward")
    plt.title(f"Cumulative mean reward — {label} workload")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    out = os.path.join(out_dir, f"cumulative_mean_{suffix}.png")
    plt.savefig(out, dpi=150)
    plt.close()
    print(f"Saved plot to {out}")


def main():
    base = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."
    out_dir = os.path.join(base, "plots")
    os.makedirs(out_dir, exist_ok=True)
    for suffix, label in WORKLOADS:
        plot_workload(base, suffix, label, out_dir)


if __name__ == "__main__":
    main()