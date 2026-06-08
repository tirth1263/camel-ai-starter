# CAMEL-AI Starter Agent

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![CAMEL-AI](https://img.shields.io/badge/CAMEL--AI-Benchmarking-14B8A6?style=for-the-badge)](https://www.camel-ai.org/)
[![uv](https://img.shields.io/badge/uv-ready-111827?style=for-the-badge)](https://github.com/astral-sh/uv)

**CAMEL-AI Starter Agent** is a lightweight benchmarking tool that compares how quickly different AI models respond to the same prompt. It uses the CAMEL framework to initialize model-backed agents, sends a consistent benchmark prompt, measures response latency, calculates output tokens per second, and exports clean visualizations for easy comparison.

This project is designed for developers who want a practical starter template for comparing OpenAI and Nebius models before choosing a model for an agent workflow, prototype, or production system.

**Live website:** [https://tirth1263.github.io/camel-ai-starter/](https://tirth1263.github.io/camel-ai-starter/)  
**GitHub repository:** [https://github.com/tirth1263/camel-ai-starter](https://github.com/tirth1263/camel-ai-starter)

## Why This Project Is Useful

Model benchmarks are often hard to read, hard to reproduce, or disconnected from the prompts developers actually care about. This starter keeps the workflow intentionally simple:

- Run the same prompt across multiple providers.
- Measure response time for every model.
- Estimate output tokens per second.
- Save results as JSON and CSV.
- Generate a polished bar chart for quick visual comparison.
- Use `--dry-run` to preview the workflow without spending API credits.

The result is a small but useful benchmark harness that you can extend into a deeper evaluation suite for quality, cost, reasoning, coding ability, or multi-agent performance.

## Current Model Lineup

### OpenAI

- GPT-4O Mini
- GPT-4O

### Nebius

- Kimi-K2-Instruct
- Qwen3-Coder-480B-A35B-Instruct
- GLM-4.5-Air

The Nebius models are configured through Nebius Studio's OpenAI-compatible API endpoint, while the benchmark still uses CAMEL's `ModelFactory` and `ChatAgent` flow.

## Features

- Performance benchmarking for multiple AI models
- Provider comparison between OpenAI and Nebius
- CAMEL-based agent initialization
- Tokens-per-second speed measurement
- JSON and CSV result exports
- Matplotlib chart generation
- Provider/model filtering from the CLI
- `.env` support for API keys
- Static project website ready for GitHub Pages

## Project Structure

```text
camel-ai-starter/
├── agent.py                         # Simple entry point: uv run agent.py
├── src/camel_ai_starter/
│   ├── benchmark.py                 # Timing, token counting, result export
│   ├── cli.py                       # Command-line interface
│   ├── config.py                    # Model lineup and benchmark prompt
│   └── visualization.py             # Speed chart generation
├── docs/                            # Published GitHub Pages website
├── tests/                           # Lightweight unit tests
├── .env.example                     # API key template
├── pyproject.toml                   # uv-ready Python project config
└── README.md
```

## Prerequisites

- Python 3.11+
- [`uv`](https://github.com/astral-sh/uv)
- [OpenAI API key](https://platform.openai.com/api-keys)
- [Nebius API key](https://dub.sh/nebius)

## Installation

1. Clone the repository:

```bash
git clone https://github.com/tirth1263/camel-ai-starter.git
cd camel-ai-starter
```

2. Create a virtual environment and install dependencies using `uv`:

```bash
# Create a virtual environment
uv venv

# Activate the virtual environment
# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Install dependencies
uv sync
```

3. Create a `.env` file and add your API keys:

```env
OPENAI_API_KEY="your-openai-api-key"
NEBIUS_API_KEY="your-nebius-api-key"
```

## Usage

Run the main script:

```bash
uv run agent.py
```

The script will:

- Initialize OpenAI and Nebius model-backed CAMEL agents
- Send the same benchmark prompt to each model
- Measure response latency
- Calculate output tokens per second
- Save JSON and CSV results
- Generate a visual chart comparing model speed

Preview the workflow without calling any API:

```bash
uv run agent.py --dry-run
```

Run only one provider:

```bash
uv run agent.py --provider OpenAI
uv run agent.py --provider Nebius
```

Run multiple passes per model:

```bash
uv run agent.py --runs 3
```

Use a custom benchmark prompt:

```bash
uv run agent.py --prompt "Explain retrieval augmented generation in 120 words."
```

## Outputs

After a successful run, the benchmark writes artifacts to `outputs/`:

```text
outputs/
├── benchmark_results.json
├── benchmark_results.csv
└── benchmark_chart.png
```

The chart gives a fast visual answer to the question: **which model produced the most output tokens per second for this prompt?**

## Notes For Better Benchmarks

- Run each model multiple times with `--runs 3` or higher to reduce noise.
- Use the same prompt, temperature, and max-token settings for every model.
- Treat tokens per second as a speed metric, not a quality metric.
- Run benchmarks from the same region/network when comparing providers.
- Add cost tracking if you want a speed-versus-price comparison.

## Troubleshooting

If a model is skipped, check that the matching environment variable is present in `.env`:

```env
OPENAI_API_KEY="..."
NEBIUS_API_KEY="..."
```

If Nebius changes its endpoint, override it in `.env`:

```env
NEBIUS_BASE_URL="https://api.studio.nebius.com/v1"
```

If you want to confirm the project wiring before using paid APIs, run:

```bash
uv run agent.py --dry-run
```

## Roadmap Ideas

- Add cost-per-1M-token comparison
- Add quality scoring prompts
- Add streaming token throughput measurement
- Add provider adapters for more OpenAI-compatible APIs
- Add a web dashboard that reads exported benchmark JSON

## License

This project is open source under the [MIT License](LICENSE).
