"""Graph visualization using matplotlib."""

from typing import List, Tuple, Dict, Optional
import matplotlib.pyplot as plt


def visualize_graphs(
        n1: int,
        edges1: List[Tuple[int, int]],
        n2: int,
        edges2: List[Tuple[int, int]],
        mapping: Optional[Dict[int, int]] = None
) -> None:
    """Display two graphs side by side with optional mapping."""
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    _draw_both_graphs(ax, n1, edges1, n2, edges2, mapping)
    plt.tight_layout()
    plt.show()


def _draw_both_graphs(
        ax,
        n1: int,
        edges1: List[Tuple[int, int]],
        n2: int,
        edges2: List[Tuple[int, int]],
        mapping: Optional[Dict[int, int]] = None
) -> None:
    import math

    positions_g1 = {}
    positions_g2 = {}

    for i in range(n1):
        angle = 2 * math.pi * i / n1
        positions_g1[i] = (math.cos(angle) - 2, math.sin(angle))

    for i in range(n2):
        angle = 2 * math.pi * i / n2
        positions_g2[i] = (math.cos(angle) + 2, math.sin(angle))

    color_map = plt.cm.tab10

    colors_g1 = []
    colors_g2 = []

    if mapping:
        for i in range(n1):
            color_idx = i % 10
            colors_g1.append(color_map(color_idx))

        for i in range(n2):
            for src, dst in mapping.items():
                if dst == i:
                    color_idx = src % 10
                    colors_g2.append(color_map(color_idx))
                    break
            else:
                colors_g2.append('lightgray')
    else:
        colors_g1 = ['skyblue'] * n1
        colors_g2 = ['lightcoral'] * n2

    for u, v in edges1:
        x1, y1 = positions_g1[u]
        x2, y2 = positions_g1[v]
        ax.plot([x1, x2], [y1, y2], 'k-', alpha=0.3, linewidth=1.5, zorder=1)

    for u, v in edges2:
        x1, y1 = positions_g2[u]
        x2, y2 = positions_g2[v]
        ax.plot([x1, x2], [y1, y2], 'k-', alpha=0.3, linewidth=1.5, zorder=1)

    if mapping:
        for src, dst in mapping.items():
            x1, y1 = positions_g1[src]
            x2, y2 = positions_g2[dst]
            ax.plot([x1, x2], [y1, y2], '--', color='gray', alpha=0.2, linewidth=1, zorder=0)

    for i in range(n1):
        x, y = positions_g1[i]
        ax.scatter(x, y, s=500, c=[colors_g1[i]], edgecolors='black',
                   linewidths=2, zorder=2)
        ax.text(x, y, str(i), ha='center', va='center',
                fontsize=12, fontweight='bold', zorder=3)

    for i in range(n2):
        x, y = positions_g2[i]
        ax.scatter(x, y, s=500, c=[colors_g2[i]], edgecolors='black',
                   linewidths=2, zorder=2)
        ax.text(x, y, str(i), ha='center', va='center',
                fontsize=12, fontweight='bold', zorder=3)

    ax.text(-2, 1.5, 'Graph 1', ha='center', fontsize=14, fontweight='bold')
    ax.text(2, 1.5, 'Graph 2', ha='center', fontsize=14, fontweight='bold')

    if mapping:
        legend_text = "Graphs are isomorphic! Mapped vertices have same color in the visualization"
    else:
        legend_text = "No isomorphism found"
    ax.text(0, -1.8, legend_text, ha='center', fontsize=11,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_xlim(-3.5, 3.5)
    ax.set_ylim(-2, 2)
