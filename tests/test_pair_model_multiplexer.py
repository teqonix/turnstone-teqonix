import importlib.util
import json
import os
import sys
import unittest
from unittest.mock import patch, MagicMock

# Dynamically import pair_model_multiplexer from .github/issues/...
mux_path = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "../.github/issues/bare_metal_migration/nvidia_personal_ai_router/pair_model_multiplexer.py"
    )
)
spec = importlib.util.spec_from_file_location("pair_model_multiplexer", mux_path)
mux = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mux)


class TestPairModelMultiplexer(unittest.TestCase):
    def test_model_family_classification(self):
        self.assertEqual(mux.get_model_family("gemma-4-31b"), "gemma")
        self.assertEqual(mux.get_model_family("google/gemma-4-31B-it-QAT-GGUF"), "gemma")
        self.assertEqual(mux.get_model_family("qwen3.8-27b"), "qwen")
        self.assertEqual(mux.get_model_family("Qwen-3.8-27B-ROCmFP4-FAST"), "qwen")
        self.assertEqual(mux.get_model_family("NVIDIA-Nemotron-3-Nano-4B-GGUF"), "nemotron")
        self.assertEqual(mux.get_model_family("nemotron-nano-4b"), "nemotron")
        self.assertEqual(mux.get_model_family("Ministral-3-3B-Instruct-2512-GGUF"), "ministral")

    def test_alias_generation(self):
        gemma_aliases = mux.generate_aliases_for_model("gemma-4-31B-it-QAT-GGUF")
        self.assertIn("gemma-4-31b", gemma_aliases)
        self.assertIn("google/gemma-4-31b", gemma_aliases)

        qwen_aliases = mux.generate_aliases_for_model("Qwen3.8-27B-GGUF")
        self.assertIn("qwen-3.8-27b", qwen_aliases)
        self.assertIn("qwen3.8-27b", qwen_aliases)

        nemo_aliases = mux.generate_aliases_for_model("NVIDIA-Nemotron-3-Nano-4B-GGUF")
        self.assertIn("nemotron-nano-4b", nemo_aliases)
        self.assertIn("nemotron-3-nano-4b", nemo_aliases)
        self.assertIn("nvidia/nemotron-nano-4b", nemo_aliases)

    def test_get_lmstudio_native_models(self):
        fake_catalog = {
            "object": "list",
            "data": [
                {"id": "gemma-4-31b", "object": "model"},
                {"id": "qwen3.8-27b", "object": "model"},
                {"id": "nemotron-nano-4b", "object": "model"},
            ]
        }
        with patch.object(mux, "get_merged_models", return_value=fake_catalog):
            native = mux.get_lmstudio_native_models()
            self.assertIn("models", native)
            models = native["models"]
            self.assertEqual(len(models), 3)
            keys = [m["key"] for m in models]
            self.assertIn("gemma-4-31b", keys)
            self.assertIn("qwen3.8-27b", keys)
            self.assertIn("nemotron-nano-4b", keys)
            for m in models:
                self.assertIn("loaded_instances", m)
                self.assertTrue(len(m["loaded_instances"]) > 0)


if __name__ == "__main__":
    unittest.main()

