import unittest

from camel_ai_starter.config import DEFAULT_MODELS, filter_models


class ConfigTests(unittest.TestCase):
    def test_default_model_lineup_matches_project_description(self):
        names = {model.display_name for model in DEFAULT_MODELS}

        self.assertIn("GPT-4O Mini", names)
        self.assertIn("GPT-4O", names)
        self.assertIn("Kimi-K2-Instruct", names)
        self.assertIn("Qwen3-Coder-480B-A35B-Instruct", names)
        self.assertIn("GLM-4.5-Air", names)

    def test_filter_models_by_provider(self):
        nebius_models = filter_models(DEFAULT_MODELS, providers={"Nebius"})

        self.assertGreaterEqual(len(nebius_models), 3)
        self.assertTrue(all(model.provider == "Nebius" for model in nebius_models))

    def test_filter_models_by_selector(self):
        selected = filter_models(DEFAULT_MODELS, selectors={"openai:gpt-4o"})

        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0].model_id, "gpt-4o")


if __name__ == "__main__":
    unittest.main()
