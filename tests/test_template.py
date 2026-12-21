"""Offline generation checks. Run with Python 3.11+ and cookiecutter on PATH."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = self.enterContext(tempfile.TemporaryDirectory())
        self.work = Path(self.temp)
        self.env = dict(os.environ, HOME=self.temp, TMPDIR=self.temp)

    def render(self, *settings, fails=False, directory="out"):
        dest = self.work / directory
        dest.mkdir(exist_ok=True)
        result = subprocess.run(
            ["cookiecutter", "--no-input", "--default-config", str(ROOT), *settings],
            env=self.env, cwd=dest, capture_output=True, text=True,
        )
        if fails:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertEqual(list(dest.iterdir()), [])
            return
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (project,) = dest.iterdir()
        return project

    def check_project(self, project, name, version):
        self.assertEqual(project.name, name)
        app = project / "examples/consumer"
        for folder in (project, app):
            manifest = tomllib.loads((folder / "rattle.toml").read_text())
            lock = json.loads((folder / "rattle.lock").read_text())
            self.assertEqual(manifest["package"], lock["package"])
            self.assertEqual(manifest["toolchain"]["path"], lock["toolchain"]["path"])
            self.assertEqual((folder / ".bazelversion").read_text().strip(), "9.3.1")
            self.assertIn("lockFileVersion", json.loads((folder / "MODULE.bazel.lock").read_text()))
        module = (project / "MODULE.bazel").read_bytes()
        self.assertIn(f'module(name = "{name}", version = "{version}")', module.decode())
        dependency = lock["packages"][name]
        self.assertEqual(dependency["module_sha256"], hashlib.sha256(module).hexdigest())
        self.assertEqual(dependency["source"], {"path": "../.."})
        self.assertEqual(dependency["version"], version)
        self.assertIn(f"@{name}//:{name}", (app / "BUILD.bazel").read_text())
        self.assertIn(f"use {name}::smaller;", (app / "src/main.rt").read_text())
        self.assertIn(f"Rattlex.{name}.crate.needs", (project / "proofs/Lib.antt").read_text())
        workflow = (project / ".github/workflows/package.yml").read_text()
        self.assertIn("${{ github.token }}", workflow)
        for script in (project / "scripts").glob("*.sh"):
            subprocess.run(["bash", "-n", str(script)], check=True)
        for source in project.rglob("*"):
            if source.is_file():
                self.assertNotIn("{{ cookiecutter.", source.read_text(), source)

    def test_defaults_and_reproducibility(self):
        project = self.render()
        self.check_project(project, "example_math", "0.1.0")
        self.assertIn("MIT License", (project / "LICENSE").read_text())
        other = self.render(directory="repeat")

        def files(folder):
            return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}

        self.assertEqual(files(project), files(other))

    def test_custom_project(self):
        project = self.render("project_slug=bytes_2", "github_owner=sample-owner",
                              "version=1.2.3", "license=Apache-2.0")
        self.check_project(project, "bytes_2", "1.2.3")
        self.assertIn("Apache License", (project / "LICENSE").read_text())
        self.assertIn("sample-owner/bytes_2.git", (project / "README.md").read_text())

    def test_bad_input(self):
        for setting in ("project_slug=../escape", "project_slug=bad-name", "project_slug=core",
                        "project_slug=fn", "project_slug=consumer", "version=01.0.0",
                        "github_owner=foo/bar", "project_slug=x'; raise Exception() #"):
            with self.subTest(setting=setting):
                self.render(setting, fails=True)
                self.assertFalse((self.work / "escape").exists())


if __name__ == "__main__":
    unittest.main()
