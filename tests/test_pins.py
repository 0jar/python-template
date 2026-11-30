from __future__ import annotations

import importlib.metadata
import tomllib
from collections import deque
from pathlib import Path
from typing import Any

from packaging.markers import Marker

REPO_ROOT = Path(__file__).resolve().parent.parent


def _norm_name(name: str) -> str:
  return name.strip().lower().replace("_", "-")


def _marker_matches(marker_expr: str | None) -> bool:
  if not marker_expr:
    return True
  return Marker(marker_expr).evaluate()


def _package_matches_env(pkg: dict[str, Any]) -> bool:
  markers = pkg.get("resolution-markers")
  if not markers:
    return True
  return any(Marker(str(expr)).evaluate() for expr in markers)


def _resolve_expected_packages(lock_data: dict[str, Any], root_name: str) -> dict[str, str]:
  by_name: dict[str, list[dict[str, Any]]] = {}
  for pkg in lock_data.get("package", []):
    name = _norm_name(str(pkg.get("name", "")))
    if name:
      by_name.setdefault(name, []).append(pkg)

  root_candidates = by_name.get(_norm_name(root_name), [])
  assert root_candidates, f"Root package {root_name!r} not found in uv.lock."
  root_pkg = root_candidates[0]

  expected: dict[str, str] = {}
  queue: deque[tuple[str, str | None]] = deque()

  for dep in root_pkg.get("dependencies", []):
    if _marker_matches(dep.get("marker")):
      queue.append((_norm_name(dep["name"]), dep.get("version")))
  for dep in root_pkg.get("dev-dependencies", {}).get("dev", []):
    if _marker_matches(dep.get("marker")):
      queue.append((_norm_name(dep["name"]), dep.get("version")))

  while queue:
    dep_name, dep_ver = queue.popleft()
    if dep_name in expected:
      continue
    candidates = [
      p
      for p in by_name.get(dep_name, [])
      if _package_matches_env(p) and (dep_ver is None or str(p.get("version")) == str(dep_ver))
    ]
    assert candidates, f"No uv.lock entry for {dep_name!r} matches the current environment."
    chosen = candidates[0]
    expected[dep_name] = str(chosen["version"])
    for child in chosen.get("dependencies", []):
      if _marker_matches(child.get("marker")):
        queue.append((_norm_name(child["name"]), child.get("version")))

  return expected


def test_installed_python_packages_match_uv_lock() -> None:
  pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
  root_name = str(pyproject["project"]["name"])

  lock_path = REPO_ROOT / "uv.lock"
  assert lock_path.is_file(), "uv.lock must exist at the repository root."
  lock_data = tomllib.loads(lock_path.read_text(encoding="utf-8"))

  expected = _resolve_expected_packages(lock_data, root_name)
  assert len(expected) >= 3, "Resolved dependency set from uv.lock appears empty."

  missing: list[str] = []
  mismatches: list[str] = []
  for norm_name, expected_ver in sorted(expected.items()):
    try:
      installed_ver = importlib.metadata.version(norm_name)
    except importlib.metadata.PackageNotFoundError:
      missing.append(f"{norm_name}=={expected_ver}")
      continue
    if installed_ver != expected_ver:
      mismatches.append(f"{norm_name}: installed={installed_ver} != uv.lock={expected_ver}")

  assert not missing, "Applicable locked packages are not installed:\n" + "\n".join(missing)
  assert not mismatches, "Installed Python packages differ from uv.lock:\n" + "\n".join(mismatches)
