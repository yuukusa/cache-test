import matplotlib.pyplot as plt
import numpy as np

# Define workloads and algorithm results
workloads = [
    'lru suited workload',
    'mru suited workload',
    'mru suited workload 2',
    'random suited workload',
    'zipfian s = 1.0',
    'zipfian s = 1.5',
]

# Results in order: FIFO, LRU, MRU, RR
results = {
    'FIFO': [
        0.7906797726196116,   # lru suited workload
        0.5,                  # mru suited workload
        0.0,                  # mru suited workload 2
        0.0,                  # random suited workload
        0.5636237497831994,   # zipfian s = 1.0
        0.7567079913858332,   # zipfian s = 1.5
    ],
    'LRU': [
        0.9029772329246935,   # lru suited workload (marked LRU)
        0.5000886786875554,   # mru suited workload
        0.0,                  # mru suited workload 2
        0.0,                  # random suited workload
        0.6195838573225106,   # zipfian s = 1.0 (marked LRU)
        0.8126197248505253,   # zipfian s = 1.5 (marked LRU)
    ],
    'MRU': [
        0.4527118944815757,   # lru suited workload
        0.7502072722965770,   # mru suited workload (marked MRU)
        0.5623645557428365,   # mru suited workload 2 (marked MRU)
        0.0,                  # random suited workload
        0.3757195185766614,   # zipfian s = 1.0
        0.3916436547004442,   # zipfian s = 1.5
    ],
    'RR': [
        0.7647546812040768,   # lru suited workload
        0.6117911566325256,   # mru suited workload
        0.2953860695929580,   # mru suited workload 2
        0.5741640468705344,   # random suited workload (marked RR)
        0.5601157742402315,   # zipfian s = 1.0
        0.7537694338515694,   # zipfian s = 1.5
    ],
}

# Set up the plot
fig, ax = plt.subplots(figsize=(16, 8))

# Bar width and positions
x = np.arange(len(workloads))
width = 0.2

# Colors for each algorithm
colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']

# Create bars for each algorithm
bars = []
for i, (algo, values) in enumerate(results.items()):
    bar = ax.bar(x + i * width - 1.5 * width, values, width, label=algo, color=colors[i])
    bars.append(bar)

    # Add value labels on top of bars
    for j, v in enumerate(values):
        ax.text(x[j] + i * width - 1.5 * width, v + 0.01, f'{v:.3f}',
                ha='center', va='bottom', fontsize=7, rotation=90)

# Customize the plot
ax.set_xlabel('Workload', fontsize=12, fontweight='bold')
ax.set_ylabel('Hit Rate', fontsize=12, fontweight='bold')
ax.set_title('Performance Comparison of Cache Replacement Algorithms\nAcross Different Workloads',
             fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(workloads, rotation=10, ha='right')
ax.set_ylim(0, 1.05)
ax.legend(title='Algorithm', loc='upper right', fontsize=10)
ax.grid(axis='y', linestyle='--', alpha=0.7)

# Highlight the best algorithm for each workload
for j, workload in enumerate(workloads):
    best_algo = None
    best_val = -1
    for algo, values in results.items():
        if values[j] > best_val:
            best_val = values[j]
            best_algo = algo
    # Add a star annotation for the best performer
    algo_idx = list(results.keys()).index(best_algo)
    ax.annotate('★', xy=(x[j] + algo_idx * width - 1.5 * width, best_val),
                xytext=(x[j] + algo_idx * width - 1.5 * width, best_val + 0.05),
                ha='center', fontsize=12, color='gold')

plt.tight_layout()

# Save the figure
plt.savefig('cache_algorithm_comparison.png', dpi=150, bbox_inches='tight')
plt.show()

# Print summary table
print("\n" + "=" * 90)
print("CACHE ALGORITHM PERFORMANCE SUMMARY (Hit Rate)")
print("=" * 90)
print(f"{'Workload':<25} {'FIFO':<12} {'LRU':<12} {'MRU':<12} {'RR':<12} {'Best':<10}")
print("-" * 90)
for j, workload in enumerate(workloads):
    values = [results[algo][j] for algo in results]
    best_algo = list(results.keys())[values.index(max(values))]
    print(f"{workload:<25} {values[0]:<12.4f} {values[1]:<12.4f} {values[2]:<12.4f} {values[3]:<12.4f} {best_algo:<10}")
print("=" * 90)