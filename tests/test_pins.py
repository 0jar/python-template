from __future__ import annotations

import importlib.metadata
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_installed_python_packages_match_uv_lock() -> None:
  lock_path = REPO_ROOT / "uv.lock"
  assert lock_path.is_file(), "uv.lock must exist at the repository root."
  lock_data = tomllib.loads(lock_path.read_text(encoding="utf-8"))

  locked_versions: dict[str, set[str]] = {}
  for pkg in lock_data.get("package", []):
    name = str(pkg.get("name", "")).strip()
    version = pkg.get("version")
    if not name or not version or name.lower() == "my-package":
      continue
    locked_versions.setdefault(name.lower().replace("_", "-"), set()).add(str(version))

  assert len(locked_versions) >= 3, "uv.lock appears empty or incomplete."

  mismatches: list[str] = []
  checked = 0
  for norm_name, expected_versions in sorted(locked_versions.items()):
    try:
      installed_ver = importlib.metadata.version(norm_name)
    except importlib.metadata.PackageNotFoundError:
      continue
    checked += 1
    if installed_ver not in expected_versions:
      exp_str = " | ".join(sorted(expected_versions))
      mismatches.append(f"{norm_name}: installed={installed_ver} != uv.lock={exp_str}")

  assert checked >= 3
  assert not mismatches, "Installed Python packages differ from uv.lock:\n" + "\n".join(mismatches)
