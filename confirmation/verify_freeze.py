from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import re
import tempfile
from collections import deque
from pathlib import Path

SPLITS = {"train_dev", "calibration_val", "sealed_heldout"}
USAGE_ROLES = {"unit", "shared_context"}
VALID_AMENDMENT_STATUS = {"confirmatory_deterministic_bugfix", "exploratory_post_hoc"}
MUTABLE_REVISIONS = {"main", "master", "latest", "head"}
GATE_SCRIPT_NAMES = {"verify_freeze.py", "verify_analysis.py", "verify_release.py"}


def sha256(path: Path) -> str:
    if hasattr(hashlib, "file_digest"):
        with path.open("rb") as source:
            return hashlib.file_digest(source, "sha256").hexdigest()
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_text(record: dict, key: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing {key}")
    return value.strip()


def resolve_under(root: Path, rel: str, label: str) -> Path:
    path = (root / rel).resolve()
    if Path(rel).is_absolute() or not path.is_relative_to(root):
        raise ValueError(f"{label} leaves manifest directory: {rel}")
    return path


def _parse_python_ast(path: Path, label: str) -> ast.Module | None:
    source = path.read_text(encoding="utf-8-sig")
    try:
        return ast.parse(source, filename=label)
    except SyntaxError as err:
        stripped = source.strip()
        if "\n" not in stripped and not re.search(
            r"\b(?:import|from|def|class|return|with|for|while|if|try|raise)\b|[=()\[\]{}:]",
            stripped,
        ):
            return None
        raise ValueError(f"invalid Python syntax in {label}: {err.msg} (line {err.lineno})") from err


def _default_python_roots(root: Path, frozen_py_paths: list[Path]) -> list[Path]:
    roots: list[Path] = []
    seen: set[Path] = set()

    def _add(cand: Path) -> None:
        resolved = cand.resolve()
        if resolved not in seen and resolved.is_dir():
            seen.add(resolved)
            roots.append(resolved)

    _add(root)
    for py_path in sorted(frozen_py_paths):
        _add(py_path.parent)

    stop_boundaries = {Path(tempfile.gettempdir()).resolve(), Path.home().resolve()}
    cur = root.resolve()
    for _ in range(4):
        if (cur / ".git").exists():
            break
        parent = cur.parent
        if parent == cur or parent in stop_boundaries:
            break
        _add(parent)
        cur = parent
        if (cur / ".git").exists():
            break
    return roots


def _resolve_dotted_in_base(base: Path, dotted: str) -> list[Path]:
    parts = [p for p in dotted.split(".") if p]
    if not parts:
        return []
    top_pkg = base / parts[0] / "__init__.py"
    top_mod = base / f"{parts[0]}.py"
    if not top_pkg.is_file() and not top_mod.is_file():
        return []
    found: list[Path] = []
    for depth in range(1, len(parts) + 1):
        init_py = base / Path(*parts[:depth]) / "__init__.py"
        if init_py.is_file():
            found.append(init_py.resolve())
    leaf_py = (base / Path(*parts)).with_suffix(".py")
    if leaf_py.is_file():
        found.append(leaf_py.resolve())
    return found


def _extract_subprocess_py_names(call_node: ast.Call) -> list[str]:
    func_name = ""
    if isinstance(call_node.func, ast.Attribute):
        func_name = call_node.func.attr
    elif isinstance(call_node.func, ast.Name):
        func_name = call_node.func.id
    if func_name not in {"run", "Popen", "check_call", "check_output"}:
        return []

    candidates: list[str] = []
    for sub in ast.walk(call_node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            val = sub.value.strip()
            if val.endswith(".py") and Path(val).name not in GATE_SCRIPT_NAMES:
                candidates.append(val)
    return candidates


def _resolve_local_dependencies(tree: ast.Module, importer: Path, search_roots: list[Path]) -> list[Path]:
    ordered_bases = [importer.resolve().parent, *[r for r in search_roots if r != importer.resolve().parent]]
    resolved: list[Path] = []
    seen: set[Path] = set()

    def _record(paths: list[Path]) -> None:
        for item in paths:
            if item != importer.resolve() and item not in seen:
                seen.add(item)
                resolved.append(item)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                for base in ordered_bases:
                    hits = _resolve_dotted_in_base(base, alias.name)
                    if hits:
                        _record(hits)
                        break
        elif isinstance(node, ast.ImportFrom):
            if node.level > 0:
                rel_base = importer.resolve().parent
                for _ in range(node.level - 1):
                    rel_base = rel_base.parent
                if node.module:
                    _record(_resolve_dotted_in_base(rel_base, node.module))
                    for alias in node.names:
                        if alias.name != "*":
                            _record(_resolve_dotted_in_base(rel_base, f"{node.module}.{alias.name}"))
                else:
                    for alias in node.names:
                        if alias.name != "*":
                            _record(_resolve_dotted_in_base(rel_base, alias.name))
            elif node.module:
                for base in ordered_bases:
                    hits = _resolve_dotted_in_base(base, node.module)
                    if hits:
                        _record(hits)
                        for alias in node.names:
                            if alias.name != "*":
                                _record(_resolve_dotted_in_base(base, f"{node.module}.{alias.name}"))
                        break
        elif isinstance(node, ast.Call):
            for rel_py in _extract_subprocess_py_names(node):
                if Path(rel_py).is_absolute():
                    cand = Path(rel_py).resolve()
                    if cand.is_file():
                        _record([cand])
                else:
                    for base in ordered_bases:
                        cand = (base / rel_py).resolve()
                        if cand.is_file():
                            _record([cand])
                            break
    return resolved


def _collect_assignments(tree: ast.Module) -> dict[str, ast.AST]:
    bindings: dict[str, ast.AST] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            bindings[node.targets[0].id] = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            bindings[node.target.id] = node.value
    return bindings


def _unwrap_name(expr: ast.AST | None, bindings: dict[str, ast.AST]) -> ast.AST | None:
    seen: set[str] = set()
    cur = expr
    while isinstance(cur, ast.Name) and cur.id in bindings and cur.id not in seen:
        seen.add(cur.id)
        cur = bindings[cur.id]
    return cur


def _is_local_model_path(expr: ast.AST | None, bindings: dict[str, ast.AST]) -> bool:
    cur = _unwrap_name(expr, bindings)
    if cur is None:
        return False
    if isinstance(cur, ast.BinOp) and isinstance(cur.op, ast.Div):
        return True
    if isinstance(cur, ast.Call):
        func_name = ""
        if isinstance(cur.func, ast.Name):
            func_name = cur.func.id
        elif isinstance(cur.func, ast.Attribute):
            func_name = cur.func.attr
        if func_name in {"Path", "PosixPath", "WindowsPath", "PurePath", "join", "resolve", "expanduser"}:
            if cur.args:
                arg0 = _unwrap_name(cur.args[0], bindings)
                if isinstance(arg0, ast.Constant) and isinstance(arg0.value, str):
                    val = arg0.value.strip()
                    if "/" in val and not val.startswith(("./", "../", "/", "~", "\\")) and not re.match(r"^[A-Za-z]:[\\/]", val):
                        return False
            return True
    if isinstance(cur, ast.Constant) and isinstance(cur.value, str):
        val = cur.value.strip()
        return val.startswith(("./", "../", "/", "~", "\\")) or bool(re.match(r"^[A-Za-z]:[\\/]", val))
    return False


def check_pretrained_revisions(tree: ast.Module, label: str) -> list[str]:
    bindings = _collect_assignments(tree)
    issues: list[str] = []
    for node in sorted(
        (n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "from_pretrained"),
        key=lambda n: (getattr(n, "lineno", 0), getattr(n, "col_offset", 0)),
    ):
        model_arg: ast.AST | None = node.args[0] if node.args else None
        if model_arg is None:
            for kw in node.keywords:
                if kw.arg in {"pretrained_model_name_or_path", "model_name_or_path"}:
                    model_arg = kw.value
                    break
        if _is_local_model_path(model_arg, bindings):
            continue

        rev_kw = next((kw for kw in node.keywords if kw.arg == "revision"), None)
        call_desc = f"{label}:{node.lineno} ({ast.unparse(node.func)})"
        if rev_kw is None:
            issues.append(f"{call_desc} missing explicit revision= pin")
            continue

        rev_val = _unwrap_name(rev_kw.value, bindings)
        if isinstance(rev_val, ast.Constant):
            if rev_val.value is None or not isinstance(rev_val.value, str) or not rev_val.value.strip():
                issues.append(f"{call_desc} has empty or None revision=")
            elif rev_val.value.strip().lower() in MUTABLE_REVISIONS:
                issues.append(f"{call_desc} uses mutable revision={rev_val.value!r}")
    return issues


def verify_python_freeze_integrity(manifest: dict, root: Path, frozen_paths: dict[str, Path]) -> None:
    enforce_imports = bool(manifest.get("enforce_local_imports", True))
    enforce_revision = bool(manifest.get("enforce_pretrained_revision", True))
    if not enforce_imports and not enforce_revision:
        return

    frozen_py = [(name, path.resolve()) for name, path in sorted(frozen_paths.items()) if path.suffix.lower() == ".py"]
    if not frozen_py:
        return

    frozen_resolved = {path.resolve() for path in frozen_paths.values()}
    raw_roots = manifest.get("python_roots")
    if isinstance(raw_roots, list) and raw_roots:
        search_roots = [(root / str(r)).resolve() for r in raw_roots if (root / str(r)).resolve().is_dir()]
    else:
        search_roots = _default_python_roots(root, [p for _, p in frozen_py])

    label_by_path: dict[Path, str] = {p: name for name, p in frozen_py}

    def _display(path: Path) -> str:
        if path in label_by_path:
            return label_by_path[path]
        for base in (root.resolve(), *search_roots):
            if path.is_relative_to(base):
                return path.relative_to(base).as_posix()
        return path.name

    queue: deque[Path] = deque(p for _, p in frozen_py)
    visited: set[Path] = {p for _, p in frozen_py}
    missing_by_dep: dict[Path, str] = {}
    revision_issues: list[str] = []

    while queue:
        cur = queue.popleft()
        cur_label = _display(cur)
        tree = _parse_python_ast(cur, cur_label)
        if tree is None:
            continue
        if enforce_revision:
            revision_issues.extend(check_pretrained_revisions(tree, cur_label))
        deps = _resolve_local_dependencies(tree, cur, search_roots)
        for dep in deps:
            if enforce_imports and dep not in frozen_resolved and dep not in missing_by_dep:
                missing_by_dep[dep] = f"{_display(dep)} (imported by {cur_label})"
            if dep not in visited:
                visited.add(dep)
                queue.append(dep)

    errors: list[str] = []
    if missing_by_dep:
        ordered = [missing_by_dep[p] for p in sorted(missing_by_dep, key=lambda item: _display(item))]
        errors.append(f"local Python dependencies missing from frozen_files: {', '.join(ordered)}")
    if revision_issues:
        errors.append(f"unpinned HuggingFace from_pretrained calls: {'; '.join(revision_issues)}")
    if errors:
        raise ValueError("; ".join(errors))


def verify_lineage(
    path: Path,
    *,
    allow_cross_split_context: bool = False,
    cluster_dependence_mode: str | None = None,
) -> None:
    unit_memberships: dict[str, tuple[str, str]] = {}
    context_memberships: dict[str, set[tuple[str, str]]] = {}
    block_splits: dict[str, str] = {}

    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source, delimiter="\t", strict=True)
        has_role = rows.fieldnames == ["split", "block_id", "source_group_id", "usage_role"]
        if not has_role and rows.fieldnames != ["split", "block_id", "source_group_id"]:
            raise ValueError("lineage TSV must start with split, block_id, source_group_id (optional 4th column: usage_role)")

        for row in rows:
            if None in row:
                raise ValueError(f"invalid lineage row {rows.line_num}")
            split = require_text(row, "split")
            block = require_text(row, "block_id")
            origin = require_text(row, "source_group_id")
            role = require_text(row, "usage_role") if has_role else "unit"
            if split not in SPLITS or role not in USAGE_ROLES:
                raise ValueError(f"invalid lineage row {rows.line_num}")
            if block_splits.setdefault(block, split) != split:
                raise ValueError(f"block {block} crosses splits")
            if role == "unit":
                previous = unit_memberships.setdefault(origin, (split, block))
                if previous != (split, block):
                    raise ValueError(f"source group {origin} reused in {previous} and {(split, block)}")
            else:
                context_memberships.setdefault(origin, set()).add((split, block))

    if set(block_splits.values()) != SPLITS:
        raise ValueError("lineage must cover all three splits")

    for origin, memberships in context_memberships.items():
        if origin in unit_memberships:
            raise ValueError(f"source group {origin} appears as both unit and shared_context")
        splits = {s for s, _ in memberships}
        if len(splits) > 1 and not allow_cross_split_context:
            raise ValueError(f"shared_context {origin} crosses splits without allow_cross_split_context=true")
        if len(memberships) > 1 and not (cluster_dependence_mode and cluster_dependence_mode.strip()):
            raise ValueError(f"shared_context {origin} reused across blocks without cluster_dependence_mode")


def verify_pilot_receipts(
    receipts_path: Path,
    run_id: str,
    expected_ids: list[str],
    frozen_paths: dict[str, Path],
    *,
    require_pilot_controls: bool = False,
) -> None:
    seen: set[str] = set()
    outcome_classes: set[str] = set()
    with receipts_path.open(encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("each pilot receipt must be a JSON object")
            attempt = require_text(row, "attempt_id")
            if attempt in seen or row.get("run_id") != run_id:
                raise ValueError(f"duplicate pilot receipt or wrong run_id: {attempt}")
            if row.get("status") != "completed":
                raise ValueError(f"pilot attempt did not complete: {attempt}")
            if row.get("source_kind") not in ("model", "measurement"):
                raise ValueError(f"fixture or unknown execution source: {attempt}")
            require_text(row, "backend")
            require_text(row, "backend_version")
            if any(require_text(row, key) not in frozen_paths for key in ("input", "output")):
                raise ValueError(f"pilot input/output missing from frozen_files: {attempt}")
            if isinstance(row.get("outcome_class"), str) and row["outcome_class"].strip():
                outcome_classes.add(row["outcome_class"].strip())
            seen.add(attempt)
    if seen != set(expected_ids):
        raise ValueError("pilot receipts do not match expected attempt IDs")
    if require_pilot_controls:
        for required_cls in ("positive_control", "negative_control"):
            if required_cls not in outcome_classes:
                raise ValueError(f"require_pilot_controls=true requires a completed {required_cls} receipt")


def verify_amendments(manifest: dict, root: Path, frozen: dict[str, str], frozen_paths: dict[str, Path]) -> None:
    amendments = manifest.get("amendments")
    if amendments is None:
        return
    if not isinstance(amendments, list) or not amendments:
        raise ValueError("amendments must be a non-empty list when declared")
    orig_frozen = manifest.get("original_frozen_files")
    if not isinstance(orig_frozen, dict) or set(orig_frozen.keys()) != set(frozen.keys()):
        raise ValueError("original_frozen_files must match frozen_files keys when amendments are present")
    snap_rel = require_text(manifest, "pre_freeze_snapshots_dir")
    snap_root = resolve_under(root, snap_rel, "pre_freeze_snapshots_dir")
    if not snap_root.is_dir():
        raise ValueError(f"missing pre_freeze_snapshots_dir: {snap_rel}")

    raw_outputs = manifest.get("raw_output_files")
    if raw_outputs is not None:
        if not isinstance(raw_outputs, list) or not raw_outputs:
            raise ValueError("raw_output_files must be a non-empty list")
        for rel in raw_outputs:
            if rel not in frozen_paths:
                raise ValueError(f"raw_output_file missing from frozen_files: {rel}")
            if frozen[rel] != orig_frozen[rel]:
                raise ValueError(f"raw_output_file changed after pre-freeze lock: {rel}")

    for entry in amendments:
        if not isinstance(entry, dict):
            raise ValueError("each amendment entry must be an object")
        rel = require_text(entry, "file")
        status = require_text(entry, "inference_status")
        if status not in VALID_AMENDMENT_STATUS:
            raise ValueError(f"invalid amendment inference_status for {rel}: {status}")
        if rel not in frozen:
            raise ValueError(f"amended file missing from frozen_files: {rel}")
        candidate_a = snap_root / rel
        candidate_b = snap_root / Path(rel).name
        snap_file = candidate_a if candidate_a.is_file() else candidate_b
        if not snap_file.is_file():
            raise ValueError(f"missing pre-freeze snapshot for amended file: {rel}")
        if sha256(snap_file) != orig_frozen[rel]:
            raise ValueError(f"pre-freeze snapshot hash mismatch for {rel}")


def verify_freeze(manifest_path: Path, review_path: Path) -> tuple[str, str]:
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    if not isinstance(manifest, dict):
        raise ValueError("freeze manifest must be a JSON object")
    run_id = require_text(manifest, "run_id")
    executor = require_text(manifest, "executor_session")
    frozen = manifest.get("frozen_files")
    if not isinstance(frozen, dict) or not frozen:
        raise ValueError("expected a nonempty frozen_files object of relative paths and SHA-256 digests")

    root = manifest_path.resolve().parent
    paths: dict[str, Path] = {}
    for name, expected in frozen.items():
        path = resolve_under(root, name, "frozen path")
        if sha256(path) != expected:
            raise ValueError(f"frozen file digest mismatch: {name}")
        paths[name] = path

    required_paths: dict[str, Path] = {}
    for field in ("protocol", "analysis", "rubric", "lineage", "pilot_receipts"):
        name = require_text(manifest, field)
        if name not in paths:
            raise ValueError(f"{field} must refer to a frozen file: {name}")
        required_paths[field] = paths[name]

    verify_lineage(
        required_paths["lineage"],
        allow_cross_split_context=bool(manifest.get("allow_cross_split_context", False)),
        cluster_dependence_mode=manifest.get("cluster_dependence_mode"),
    )

    expected_ids = manifest.get("expected_attempt_ids")
    if (
        not isinstance(expected_ids, list)
        or not expected_ids
        or any(not isinstance(k, str) or not k.strip() for k in expected_ids)
        or len(set(expected_ids)) != len(expected_ids)
    ):
        raise ValueError("expected_attempt_ids must contain unique, nonempty pilot attempt IDs")
    verify_pilot_receipts(
        required_paths["pilot_receipts"],
        run_id,
        expected_ids,
        paths,
        require_pilot_controls=bool(manifest.get("require_pilot_controls", False)),
    )
    verify_amendments(manifest, root, frozen, paths)
    verify_python_freeze_integrity(manifest, root, paths)

    review = json.loads(review_path.read_bytes())
    digest = hashlib.sha256(manifest_bytes).hexdigest()
    if not isinstance(review, dict) or review.get("run_id") != run_id or review.get("manifest_sha256") != digest:
        raise ValueError("review is for a different run or snapshot")
    if review.get("verdict") != "pass" or require_text(review, "reviewer_session") == executor:
        raise ValueError("freeze requires a passing review from a separate session")
    return run_id, digest


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify three-split research lineage, pilot controls, and freeze integrity.")
    parser.add_argument("--lineage-only", type=Path, help="Check a standalone lineage TSV before freezing.")
    parser.add_argument("--python-only", type=Path, help="Check HuggingFace from_pretrained revision pins in a Python file.")
    parser.add_argument("--allow-cross-split-context", action="store_true")
    parser.add_argument("--cluster-dependence-mode", type=str, default=None)
    parser.add_argument("manifest", nargs="?", type=Path)
    parser.add_argument("review", nargs="?", type=Path)
    args = parser.parse_args()
    try:
        if args.lineage_only is not None:
            verify_lineage(
                args.lineage_only,
                allow_cross_split_context=args.allow_cross_split_context,
                cluster_dependence_mode=args.cluster_dependence_mode,
            )
            print(f"PASS lineage {args.lineage_only}")
            return
        if args.python_only is not None:
            target = args.python_only.resolve()
            tree = _parse_python_ast(target, target.name)
            issues = check_pretrained_revisions(tree, target.name) if tree is not None else []
            if issues:
                raise ValueError(f"unpinned HuggingFace from_pretrained calls: {'; '.join(issues)}")
            print(f"PASS python {args.python_only}")
            return
        if args.manifest is None or args.review is None:
            parser.error("manifest and review paths are required unless --lineage-only or --python-only is set")
        run_id, digest = verify_freeze(args.manifest, args.review)
    except (OSError, ValueError, csv.Error, RuntimeError, json.JSONDecodeError) as error:
        parser.exit(1, f"BLOCKED: {error}\n")
    print(f"PASS freeze {run_id} sha256:{digest}")


if __name__ == "__main__":
    main()
