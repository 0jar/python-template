from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
_IGNORE_COPY = shutil.ignore_patterns(
  ".git",
  ".venv",
  "__pycache__",
  ".mypy_cache",
  ".pytest_cache",
  ".ruff_cache",
  "dist",
  "build",
)


def _copy_template(tmp_path: Path) -> Path:
  dest = tmp_path / "repo"
  shutil.copytree(REPO_ROOT, dest, ignore=_IGNORE_COPY)
  return dest


def _run_init(repo_dir: Path, *args: str) -> subprocess.CompletedProcess[str]:
  return subprocess.run(  # noqa: S603
    [sys.executable, str(repo_dir / "init_project.py"), *args],
    cwd=repo_dir,
    capture_output=True,
    text=True,
    check=False,
  )


def test_init_project_default_bootstrap_no_sync(tmp_path: Path) -> None:
  repo = _copy_template(tmp_path)
  res = _run_init(repo, "sample-tool", "-d", "Converts widgets cleanly.", "--no-sync")
  assert res.returncode == 0, res.stderr

  assert not (repo / "src" / "my_package").exists()
  assert (repo / "src" / "sample_tool" / "__init__.py").is_file()
  assert (repo / "src" / "sample_tool" / "cli.py").is_file()
  assert not (repo / "init_project.py").exists()
  assert not (repo / "tests" / "test_init_project.py").exists()

  pyproject = (repo / "pyproject.toml").read_text(encoding="utf-8")
  assert 'name = "sample-tool"' in pyproject
  assert 'description = "Converts widgets cleanly."' in pyproject
  assert 'sample-tool = "sample_tool.cli:main"' in pyproject
  assert 'packages = ["src/sample_tool"]' in pyproject
  assert "https://codeberg.org/0jar/sample-tool" in pyproject

  readme = (repo / "README.md").read_text(encoding="utf-8")
  assert readme.startswith("# sample-tool\n\nConverts widgets cleanly.\n")
  assert "python-template" not in readme

  publish_yml = (repo / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
  assert "https://pypi.org/p/sample-tool" in publish_yml
  assert "https://codeberg.org/0jar/sample-tool/releases" in publish_yml
  assert "my-package" not in publish_yml

  security = (repo / "SECURITY.md").read_text(encoding="utf-8")
  assert "# Security policy for sample-tool" in security
  assert "src/sample_tool/" in security


def test_init_project_custom_identity_package_name_and_keep_script(tmp_path: Path) -> None:
  repo = _copy_template(tmp_path)
  res = _run_init(
    repo,
    "cool-cli",
    "--package-name",
    "cool_lib",
    "-d",
    "Custom library.",
    "--owner",
    "alice-dev",
    "--author",
    "Alice Example",
    "--email",
    "alice@example.com",
    "--no-sync",
    "--keep-script",
  )
  assert res.returncode == 0, res.stderr

  assert (repo / "src" / "cool_lib" / "__init__.py").is_file()
  assert (repo / "init_project.py").is_file()
  assert (repo / "tests" / "test_init_project.py").is_file()

  pyproject = (repo / "pyproject.toml").read_text(encoding="utf-8")
  assert 'name = "cool-cli"' in pyproject
  assert 'cool-cli = "cool_lib.cli:main"' in pyproject
  assert 'name = "Alice Example", email = "alice@example.com"' in pyproject
  assert "https://codeberg.org/alice-dev/cool-cli" in pyproject
  assert "https://github.com/alice-dev/cool-cli" in pyproject

  license_text = (repo / "LICENSE").read_text(encoding="utf-8")
  assert "Copyright (c) 2026 Alice Example" in license_text

  publish_yml = (repo / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
  assert "UV_PUBLISH_USERNAME: alice-dev" in publish_yml
  assert "https://codeberg.org/api/v1/repos/alice-dev/cool-cli" in publish_yml


@pytest.mark.parametrize(
  "args",
  [
    ("123bad", "--no-sync"),
    ("BadCase", "--no-sync"),
    ("has space", "--no-sync"),
    ("tést-pkg", "--no-sync"),
    ("class", "--no-sync"),
    ("import", "--no-sync"),
    ("match", "--no-sync"),
    ("good-name", "--package-name", "class", "--no-sync"),
    ("good-name", "--package-name", "tést_pkg", "--no-sync"),
    ("good-name", "--package-name", "BadPkg", "--no-sync"),
    ("good-name", "--owner", "bad/owner", "--no-sync"),
  ],
)
def test_init_project_rejects_invalid_inputs_without_modifying_tree(
  tmp_path: Path,
  args: tuple[str, ...],
) -> None:
  repo = _copy_template(tmp_path)
  before_pyproject = (repo / "pyproject.toml").read_text(encoding="utf-8")

  res = _run_init(repo, *args)
  assert res.returncode == 2
  assert "Error:" in res.stderr
  assert (repo / "src" / "my_package").is_dir()
  assert (repo / "pyproject.toml").read_text(encoding="utf-8") == before_pyproject


def test_init_project_fails_when_target_package_dir_already_exists(tmp_path: Path) -> None:
  repo = _copy_template(tmp_path)
  existing = repo / "src" / "existing_pkg"
  existing.mkdir()
  sentinel = existing / "keep.txt"
  sentinel.write_text("do not overwrite", encoding="utf-8")

  res = _run_init(repo, "existing-pkg", "--no-sync")
  assert res.returncode == 2
  assert "already exists" in res.stderr
  assert (repo / "src" / "my_package").is_dir()
  assert sentinel.read_text(encoding="utf-8") == "do not overwrite"
