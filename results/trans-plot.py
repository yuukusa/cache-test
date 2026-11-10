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


# Algorithm -> file prefix
ALGOS = ["linucb", "ucb1"]

# Transition pairs: (suffix, human-readable label)
TRANSITIONS = [
    ("zipfian-lru",   "Zipfian -> LRU"),
    ("mru2-lru",      "MRU2 -> LRU"),
    ("mru2-zipfian2", "MRU2 -> Zipfian s=1.5"),
]

# Round at which the workload switches
SWITCH_ROUND = 120


def main():
    base = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."
    trans_dir = os.path.join(base, "transitions")
    out_dir = os.path.join(base, "transition_plots")
    os.makedirs(out_dir, exist_ok=True)

    for suffix, label in TRANSITIONS:
        plt.figure(figsize=(10, 6))

        # Plot each algorithm's cumulative mean
        for algo in ALGOS:
            path = os.path.join(trans_dir, f"{algo}-{suffix}.txt")
            if not os.path.exists(path):
                print(f"WARNING: missing {path}, skipping")
                continue
            y = read_mean_accumulated(path)
            x = list(range(1, len(y) + 1))
            plt.plot(x, y, label=algo, linewidth=1.5)

        # Mark the workload switch
        first, second = label.split(" -> ")
        plt.axvline(
            SWITCH_ROUND,
            color="black",
            linestyle="--",
            linewidth=1.2,
            alpha=0.8,
            label=f"Workload switch (round {SWITCH_ROUND})",
        )
        # Annotate which workload is active on each side
        ymin, ymax = plt.ylim()
        plt.text(
            SWITCH_ROUND / 2,
            ymax * 0.98,
            first,
            ha="center",
            va="top",
            fontsize=10,
            style="italic",
            color="dimgray",
        )
        plt.text(
            SWITCH_ROUND + (plt.xlim()[1] - SWITCH_ROUND) / 2,
            ymax * 0.98,
            second,
            ha="center",
            va="top",
            fontsize=10,
            style="italic",
            color="dimgray",
        )

        plt.xlabel("Number of requests")
        plt.ylabel("Mean accumulated reward")
        plt.title(f"Cumulative mean reward — transition: {label}")
        plt.legend(loc="lower right")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        out = os.path.join(out_dir, f"transition_{suffix}.png")
        plt.savefig(out, dpi=150)
        plt.close()
        print(f"Saved plot to {out}")


if __name__ == "__main__":
    main()