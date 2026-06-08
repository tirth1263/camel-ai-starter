import unittest

from camel_ai_starter.benchmark import count_tokens, run_benchmark, summarize_results
from camel_ai_starter.config import DEFAULT_MODELS


class BenchmarkTests(unittest.TestCase):
    def test_count_tokens_returns_zero_for_empty_text(self):
        self.assertEqual(count_tokens(""), 0)

    def test_dry_run_creates_successful_results(self):
        results = run_benchmark(
            models=DEFAULT_MODELS[:2],
            prompt="Test prompt",
            runs=2,
            max_tokens=120,
            temperature=0.2,
            dry_run=True,
        )

        self.assertEqual(len(results), 4)
        self.assertTrue(all(result.status == "ok" for result in results))

    def test_summarize_results_orders_by_speed(self):
        results = run_benchmark(
            models=DEFAULT_MODELS[:2],
            prompt="Test prompt",
            runs=1,
            max_tokens=120,
            temperature=0.2,
            dry_run=True,
        )
        summary = summarize_results(results)

        self.assertEqual(len(summary), 2)
        self.assertGreaterEqual(
            summary[0].tokens_per_second,
            summary[1].tokens_per_second,
        )


if __name__ == "__main__":
    unittest.main()
