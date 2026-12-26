import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_harmony_pc.py"


class CheckHarmonyPcTests(unittest.TestCase):
    def make_project(self, root, module=None, pages=None):
        module_dir = root / "entry/src/main"
        module_dir.mkdir(parents=True)
        if module is None:
            module = """
            {
              "module": {
                "deviceTypes": ["phone", "tablet", "2in1"],
                "supportWindowMode": ["fullscreen", "split", "floating"]
              }
            }
            """
        (module_dir / "module.json5").write_text(module, encoding="utf-8")

        profile_dir = module_dir / "resources/base/profile"
        profile_dir.mkdir(parents=True)
        routes = list(pages or ["pages/Index"])
        (profile_dir / "main_pages.json").write_text(
            '{"src": [' + ", ".join(f'"{route}"' for route in routes) + "]}",
            encoding="utf-8",
        )

        pages_dir = module_dir / "ets/pages"
        pages_dir.mkdir(parents=True)
        (pages_dir / "Index.ets").write_text(
            "@Entry\n@Component\nstruct Index {\n  build() {}\n}\n",
            encoding="utf-8",
        )
        return pages_dir

    def run_checker(self, project):
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(project)],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_valid_project_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_project(root)
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("0 error(s), 0 warning(s)", result.stdout)

    def test_missing_2in1_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_project(
                root,
                module='{"module": {"deviceTypes": ["phone"], '
                '"supportWindowMode": ["floating"]}}',
            )
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn('"2in1"', result.stdout)

    def test_missing_registered_page_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_project(root, pages=["pages/Index", "pages/Missing"])
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Registered page is missing", result.stdout)

    def test_arbitrary_throw_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pages_dir = self.make_project(root)
            (pages_dir / "Index.ets").write_text("throw err;\n", encoding="utf-8")
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("arkts-limited-throw", result.stdout)

    def test_typed_throw_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pages_dir = self.make_project(root)
            (pages_dir / "Index.ets").write_text(
                "throw err as Error;\n", encoding="utf-8"
            )
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_restore_warns_without_failing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pages_dir = self.make_project(root)
            (pages_dir / "Index.ets").write_text("win.restore();\n", encoding="utf-8")
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("recover()", result.stdout)
            self.assertIn("1 warning(s)", result.stdout)

    def test_commented_problematic_code_is_ignored(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pages_dir = self.make_project(root)
            (pages_dir / "Index.ets").write_text(
                "/* setWindowLayoutFullScreen and setWindowDecorVisible */\n"
                "// throw err;\n"
                "struct Index {}\n",
                encoding="utf-8",
            )
            result = self.run_checker(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("0 error(s), 0 warning(s)", result.stdout)


if __name__ == "__main__":
    unittest.main()
