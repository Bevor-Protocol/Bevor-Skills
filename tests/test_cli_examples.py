"""Checks the skill's finding examples are valid YAML with the fields `bevor findings add` reads."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"type", "level", "name", "explanation", "node"}


def _yaml_examples(path: Path) -> list[str]:
    text = path.read_text()
    fenced = re.findall(r"```yaml\n(.*?)```", text, re.DOTALL)
    heredocs = re.findall(r"<<'EOF'\n(.*?)\nEOF", text, re.DOTALL)
    return fenced + heredocs


class CliExamples(unittest.TestCase):
    def test_finding_yaml_examples_parse(self) -> None:
        examples = _yaml_examples(ROOT / "skills/bevor/SKILL.md") + _yaml_examples(
            ROOT / "skills/bevor/references/findings.md"
        )
        self.assertEqual(len(examples), 1)
        findings = [doc for example in examples for doc in yaml.safe_load_all(example) if doc]
        self.assertEqual(len(findings), 1)
        for finding in findings:
            self.assertLessEqual(REQUIRED, set(finding), finding)
            self.assertIsInstance(finding["node"], str)
        self.assertEqual(findings[0]["level"], "high")


if __name__ == "__main__":
    unittest.main()
