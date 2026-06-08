"""Visualization helpers for benchmark results."""

from __future__ import annotations

from pathlib import Path

from camel_ai_starter.benchmark import BenchmarkResult, summarize_results


def save_speed_chart(results: list[BenchmarkResult], output_dir: Path) -> Path | None:
    summary = summarize_results(results)
    if not summary:
        return None

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_dir.mkdir(parents=True, exist_ok=True)
    labels = [result.model for result in summary]
    values = [result.tokens_per_second for result in summary]
    colors = [
        "#14b8a6" if result.provider.lower() == "openai" else "#f59e0b"
        for result in summary
    ]

    height = max(4.8, len(labels) * 0.7)
    fig, ax = plt.subplots(figsize=(12, height), facecolor="#0f172a")
    ax.set_facecolor("#111827")
    bars = ax.barh(labels, values, color=colors, edgecolor="#f8fafc", linewidth=0.6)
    ax.invert_yaxis()
    ax.set_xlabel("Output tokens per second", color="#e5e7eb", labelpad=12)
    ax.set_title(
        "CAMEL-AI Model Speed Benchmark",
        color="#f8fafc",
        fontsize=18,
        weight="bold",
        pad=18,
    )
    ax.tick_params(axis="x", colors="#cbd5e1")
    ax.tick_params(axis="y", colors="#f8fafc")
    ax.grid(axis="x", color="#334155", linestyle="--", alpha=0.55)
    ax.spines[:].set_visible(False)

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_width() + max(values) * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{value:.1f}",
            va="center",
            color="#f8fafc",
            fontsize=11,
            weight="bold",
        )

    fig.tight_layout()
    chart_path = output_dir / "benchmark_chart.png"
    fig.savefig(chart_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return chart_path
