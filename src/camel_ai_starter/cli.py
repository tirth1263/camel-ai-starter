"""Command-line interface for CAMEL-AI Starter."""

from __future__ import annotations

import argparse
from pathlib import Path

from camel_ai_starter.benchmark import run_benchmark, save_results, summarize_results
from camel_ai_starter.config import DEFAULT_MODELS, DEFAULT_PROMPT, filter_models
from camel_ai_starter.visualization import save_speed_chart


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Benchmark OpenAI and Nebius models with CAMEL-AI."
    )
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Prompt sent to each model.")
    parser.add_argument("--runs", type=int, default=1, help="Runs per model.")
    parser.add_argument("--max-tokens", type=int, default=220, help="Maximum output tokens.")
    parser.add_argument("--temperature", type=float, default=0.2, help="Sampling temperature.")
    parser.add_argument(
        "--provider",
        action="append",
        choices=["OpenAI", "Nebius"],
        help="Filter by provider. Can be used more than once.",
    )
    parser.add_argument(
        "--model",
        action="append",
        help="Filter by model display name, model id, or provider:name selector.",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Directory for JSON, CSV, and chart artifacts.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate sample benchmark artifacts without API calls.",
    )
    args = parser.parse_args(argv)

    _load_dotenv()

    selected_models = filter_models(
        DEFAULT_MODELS,
        providers=set(args.provider or []),
        selectors=set(args.model or []),
    )
    if not selected_models:
        _print("No models matched your filters.")
        return 2

    results = run_benchmark(
        models=selected_models,
        prompt=args.prompt,
        runs=max(1, args.runs),
        max_tokens=args.max_tokens,
        temperature=args.temperature,
        dry_run=args.dry_run,
    )

    output_dir = Path(args.output_dir)
    json_path, csv_path = save_results(results, output_dir)
    chart_path = save_speed_chart(results, output_dir)

    _render_table(results)
    _print(f"\nSaved JSON: {json_path}")
    _print(f"Saved CSV:  {csv_path}")
    if chart_path:
        _print(f"Saved chart: {chart_path}")
    else:
        _print("No chart generated because no model completed successfully.")

    skipped = [result for result in results if result.status == "skipped"]
    if skipped:
        _print("\nAdd missing keys to .env, then rerun the command.")
        return 1

    failed = [result for result in results if result.status == "failed"]
    return 1 if failed else 0


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        return


def _render_table(results) -> None:
    summary = summarize_results(results)
    try:
        from rich.console import Console
        from rich.table import Table

        console = Console()
        table = Table(title="CAMEL-AI Starter Benchmark")
        table.add_column("Provider", style="cyan")
        table.add_column("Model", style="white")
        table.add_column("Status")
        table.add_column("Avg tokens/sec", justify="right", style="green")
        table.add_column("Avg latency", justify="right")

        summary_lookup = {(result.provider, result.model): result for result in summary}
        seen = set()
        for result in results:
            key = (result.provider, result.model)
            if key in seen:
                continue
            seen.add(key)
            average = summary_lookup.get(key)
            if average:
                table.add_row(
                    result.provider,
                    result.model,
                    "ok",
                    f"{average.tokens_per_second:.1f}",
                    f"{average.elapsed_seconds:.2f}s",
                )
            else:
                table.add_row(
                    result.provider,
                    result.model,
                    result.status,
                    "-",
                    "-",
                )
        console.print(table)
    except Exception:
        _print("Provider | Model | Status | Avg tokens/sec | Avg latency")
        for result in summary:
            _print(
                f"{result.provider} | {result.model} | ok | "
                f"{result.tokens_per_second:.1f} | {result.elapsed_seconds:.2f}s"
            )
        for result in results:
            if result.status != "ok":
                _print(
                    f"{result.provider} | {result.model} | "
                    f"{result.status} | - | {result.error}"
                )


def _print(message: str) -> None:
    print(message)
