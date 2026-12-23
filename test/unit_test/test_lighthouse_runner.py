import json
import os
import subprocess  # nosec B404 — only used for mocked CompletedProcess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from je_web_runner.mcp_server._policy import UNSAFE_COMMANDS
from je_web_runner.utils.lighthouse.lighthouse_runner import (
    LighthouseError,
    _launcher,
    assert_scores,
    run_lighthouse,
)


def _fake_report():
    return {
        "categories": {
            "performance": {"score": 0.9},
            "accessibility": {"score": 0.95},
            "best-practices": {"score": 0.8},
            "seo": {"score": 1.0},
            "pwa": {"score": 0.0},
        }
    }


class TestRunLighthouse(unittest.TestCase):

    def test_invalid_url_raises(self):
        with self.assertRaises(LighthouseError):
            run_lighthouse("ftp://example.com")  # NOSONAR — fixture, asserts the validator rejects it

    def test_runs_and_summarises(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            report_path = os.path.join(tmpdir, "lh.json")
            Path(report_path).write_text(json.dumps(_fake_report()), encoding="utf-8")
            completed = subprocess.CompletedProcess([], 0, stdout="", stderr="")
            with patch(
                "je_web_runner.utils.lighthouse.lighthouse_runner.subprocess.run",
                return_value=completed,
            ) as run_mock:
                result = run_lighthouse(
                    "https://example.com", output_path=report_path,
                )
                self.assertEqual(result["scores"]["performance"], 0.9)
                self.assertEqual(result["scores"]["accessibility"], 0.95)
                self.assertEqual(result["report_path"], report_path)
                cmd = run_mock.call_args.args[0]
                self.assertEqual(cmd[0], "lighthouse")
                self.assertIn("https://example.com", cmd)

    def test_non_zero_exit_raises(self):
        completed = subprocess.CompletedProcess([], 1, stdout="", stderr="boom")
        with patch(
            "je_web_runner.utils.lighthouse.lighthouse_runner.subprocess.run",
            return_value=completed,
        ):
            with self.assertRaises(LighthouseError):
                run_lighthouse("https://example.com")

    def test_missing_executable_raises(self):
        with patch(
            "je_web_runner.utils.lighthouse.lighthouse_runner.subprocess.run",
            side_effect=FileNotFoundError(),
        ):
            with self.assertRaises(LighthouseError):
                run_lighthouse("https://example.com")

    def test_timeout_raises(self):
        with patch(
            "je_web_runner.utils.lighthouse.lighthouse_runner.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd="lighthouse", timeout=1),
        ):
            with self.assertRaises(LighthouseError):
                run_lighthouse("https://example.com")

    def test_chrome_flags_appended(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            report_path = os.path.join(tmpdir, "lh.json")
            Path(report_path).write_text(json.dumps(_fake_report()), encoding="utf-8")
            completed = subprocess.CompletedProcess([], 0, stdout="", stderr="")
            with patch(
                "je_web_runner.utils.lighthouse.lighthouse_runner.subprocess.run",
                return_value=completed,
            ) as run_mock:
                run_lighthouse(
                    "https://example.com",
                    output_path=report_path,
                    chrome_flags=["--headless=new", "--no-sandbox"],
                )
                cmd = run_mock.call_args.args[0]
                self.assertTrue(any(arg.startswith("--chrome-flags=") for arg in cmd))


class TestAssertScores(unittest.TestCase):

    def test_pass_when_above_threshold(self):
        result = {"scores": {"performance": 0.9, "accessibility": 0.95}}
        assert_scores(result, {"performance": 0.8, "accessibility": 0.9})

    def test_fail_when_below_threshold(self):
        result = {"scores": {"performance": 0.5}}
        with self.assertRaises(LighthouseError):
            assert_scores(result, {"performance": 0.8})

    def test_missing_score_treated_as_breach(self):
        result = {"scores": {}}
        with self.assertRaises(LighthouseError):
            assert_scores(result, {"performance": 0.8})

    def test_missing_scores_dict_raises(self):
        with self.assertRaises(LighthouseError):
            assert_scores({}, {"performance": 0.8})


class TestWhatMayBeStarted(unittest.TestCase):
    """An action file chooses the arguments, so it must not be able to choose the program."""

    def _refused(self, **kwargs):
        with patch("je_web_runner.utils.lighthouse.lighthouse_runner.subprocess.run") as run_mock:
            with self.assertRaises(LighthouseError):
                run_lighthouse("https://example.com", **kwargs)
        run_mock.assert_not_called()

    def test_another_program_is_refused(self):
        for path in ("calc.exe", "C:\\Windows\\System32\\cmd.exe", "/bin/sh", "/tmp/lighthouse/sh", "", None):
            with self.subTest(path=path):
                self._refused(lighthouse_path=path)

    def test_extra_args_that_load_code_are_refused(self):
        for value in ("--config-path=evil.js", "--plugins", "--cli-flags-path=f.json", "--output-path=x",
                      "--chrome-flags=--gpu-launcher=calc", "https://other.example", 5):
            with self.subTest(value=value):
                self._refused(extra_args=[value])

    def test_chrome_flags_that_start_a_program_are_refused(self):
        for value in ("--renderer-cmd-prefix=calc", "--gpu-launcher=calc", "--browser-subprocess-path=x", "url"):
            with self.subTest(value=value):
                self._refused(chrome_flags=[value])

    def test_mcp_clients_cannot_run_it(self):
        self.assertIn("WR_lighthouse_run", UNSAFE_COMMANDS)


class TestLauncher(unittest.TestCase):
    """On Windows npm installs a batch file; the script behind it is started with node."""

    def _install(self, folder, modules):
        script = Path(folder, *modules, "lighthouse", "cli", "index.js")
        script.parent.mkdir(parents=True)
        script.write_text("", encoding="utf-8")
        return script

    def _launcher(self, batch):
        found = {"lighthouse": str(batch), "node": "node.exe"}
        with patch("je_web_runner.utils.lighthouse.lighthouse_runner.shutil.which", side_effect=found.get):
            return _launcher("lighthouse")

    def test_global_install(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            script = self._install(root, ["node_modules"])
            self.assertEqual(self._launcher(root / "lighthouse.cmd"), ["node.exe", str(script)])

    def test_project_install(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            script = self._install(root, ["node_modules"])
            self.assertEqual(self._launcher(root / "node_modules" / ".bin" / "lighthouse.CMD"),
                             ["node.exe", str(script)])

    def test_a_batch_file_without_its_package_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(LighthouseError):
                self._launcher(Path(folder) / "lighthouse.cmd")


if __name__ == "__main__":
    unittest.main()
