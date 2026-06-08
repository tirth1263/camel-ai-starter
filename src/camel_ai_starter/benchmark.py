"""Benchmark execution logic."""

from __future__ import annotations

import csv
import json
import os
import random
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from camel_ai_starter.config import ModelSpec


@dataclass(frozen=True)
class BenchmarkResult:
    provider: str
    model: str
    model_id: str
    run: int
    output_tokens: int
    elapsed_seconds: float
    tokens_per_second: float
    status: str
    error: str = ""
    response_preview: str = ""


def count_tokens(text: str) -> int:
    """Count output tokens with tiktoken, falling back to a word estimate."""

    if not text:
        return 0

    try:
        import tiktoken

        encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text))
    except Exception:
        return max(1, int(len(text.split()) * 1.3))


def run_benchmark(
    models: Iterable[ModelSpec],
    prompt: str,
    runs: int,
    max_tokens: int,
    temperature: float,
    dry_run: bool = False,
) -> list[BenchmarkResult]:
    results: list[BenchmarkResult] = []
    for model in models:
        if dry_run:
            results.extend(_simulate_model_runs(model, runs))
            continue

        api_key = os.getenv(model.api_key_env)
        if not api_key:
            results.append(
                BenchmarkResult(
                    provider=model.provider,
                    model=model.display_name,
                    model_id=model.model_id,
                    run=0,
                    output_tokens=0,
                    elapsed_seconds=0.0,
                    tokens_per_second=0.0,
                    status="skipped",
                    error=f"Missing {model.api_key_env}",
                )
            )
            continue

        try:
            agent = _create_camel_agent(
                model=model,
                api_key=api_key,
                max_tokens=max_tokens,
                temperature=temperature,
            )
        except Exception as exc:
            results.append(
                BenchmarkResult(
                    provider=model.provider,
                    model=model.display_name,
                    model_id=model.model_id,
                    run=0,
                    output_tokens=0,
                    elapsed_seconds=0.0,
                    tokens_per_second=0.0,
                    status="failed",
                    error=f"Could not initialize model: {exc}",
                )
            )
            continue

        for run_number in range(1, runs + 1):
            started = time.perf_counter()
            try:
                response = agent.step(prompt)
                elapsed = time.perf_counter() - started
                content = _extract_content(response)
                output_tokens = count_tokens(content)
                tokens_per_second = output_tokens / elapsed if elapsed > 0 else 0.0
                results.append(
                    BenchmarkResult(
                        provider=model.provider,
                        model=model.display_name,
                        model_id=model.model_id,
                        run=run_number,
                        output_tokens=output_tokens,
                        elapsed_seconds=elapsed,
                        tokens_per_second=tokens_per_second,
                        status="ok",
                        response_preview=content[:240].replace("\n", " "),
                    )
                )
            except Exception as exc:
                elapsed = time.perf_counter() - started
                results.append(
                    BenchmarkResult(
                        provider=model.provider,
                        model=model.display_name,
                        model_id=model.model_id,
                        run=run_number,
                        output_tokens=0,
                        elapsed_seconds=elapsed,
                        tokens_per_second=0.0,
                        status="failed",
                        error=str(exc),
                    )
                )

    return results


def save_results(results: list[BenchmarkResult], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "benchmark_results.json"
    csv_path = output_dir / "benchmark_results.csv"

    json_path.write_text(
        json.dumps([asdict(result) for result in results], indent=2),
        encoding="utf-8",
    )

    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(asdict(results[0]).keys()))
        writer.writeheader()
        writer.writerows(asdict(result) for result in results)

    return json_path, csv_path


def summarize_results(results: Iterable[BenchmarkResult]) -> list[BenchmarkResult]:
    ok_results = [result for result in results if result.status == "ok"]
    grouped: dict[tuple[str, str, str], list[BenchmarkResult]] = {}
    for result in ok_results:
        grouped.setdefault((result.provider, result.model, result.model_id), []).append(result)

    summaries: list[BenchmarkResult] = []
    for (provider, model, model_id), model_results in grouped.items():
        total_tokens = sum(result.output_tokens for result in model_results)
        total_elapsed = sum(result.elapsed_seconds for result in model_results)
        average_tps = (
            sum(result.tokens_per_second for result in model_results)
            / len(model_results)
        )
        summaries.append(
            BenchmarkResult(
                provider=provider,
                model=model,
                model_id=model_id,
                run=0,
                output_tokens=round(total_tokens / len(model_results)),
                elapsed_seconds=total_elapsed / len(model_results),
                tokens_per_second=average_tps,
                status="ok",
            )
        )

    return sorted(summaries, key=lambda result: result.tokens_per_second, reverse=True)


def _create_camel_agent(
    model: ModelSpec,
    api_key: str,
    max_tokens: int,
    temperature: float,
):
    from camel.agents import ChatAgent
    from camel.models import ModelFactory
    from camel.types import ModelPlatformType

    platform = getattr(ModelPlatformType, model.model_platform, model.model_platform)
    model_kwargs: dict[str, object] = {
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    create_kwargs: dict[str, object] = {
        "model_platform": platform,
        "model_type": model.model_id,
        "model_config_dict": model_kwargs,
        "api_key": api_key,
    }

    if model.base_url_env:
        base_url = os.getenv(model.base_url_env, model.default_base_url or "")
        if base_url:
            create_kwargs["url"] = base_url

    backend_model = ModelFactory.create(**create_kwargs)
    return ChatAgent(
        system_message=(
            "You are a precise benchmarking assistant. Answer clearly, "
            "without markdown tables, and keep the response compact."
        ),
        model=backend_model,
    )


def _extract_content(response: object) -> str:
    msgs = getattr(response, "msgs", None)
    if msgs:
        first = msgs[0]
        return str(getattr(first, "content", first))

    msg = getattr(response, "msg", None)
    if msg is not None:
        return str(getattr(msg, "content", msg))

    content = getattr(response, "content", None)
    if content is not None:
        return str(content)

    return str(response)


def _simulate_model_runs(model: ModelSpec, runs: int) -> list[BenchmarkResult]:
    baselines = {
        "GPT-4O Mini": 155.0,
        "GPT-4O": 95.0,
        "Kimi-K2-Instruct": 142.0,
        "Qwen3-Coder-480B-A35B-Instruct": 112.0,
        "GLM-4.5-Air": 73.0,
    }
    rng = random.Random(model.model_id)
    baseline = baselines.get(model.display_name, 80.0)
    simulated: list[BenchmarkResult] = []
    for run_number in range(1, runs + 1):
        tokens = rng.randint(110, 170)
        tps = max(1.0, baseline + rng.uniform(-7.5, 7.5))
        elapsed = tokens / tps
        simulated.append(
            BenchmarkResult(
                provider=model.provider,
                model=model.display_name,
                model_id=model.model_id,
                run=run_number,
                output_tokens=tokens,
                elapsed_seconds=elapsed,
                tokens_per_second=tps,
                status="ok",
                response_preview="Dry-run sample response generated without calling an API.",
            )
        )
    return simulated
