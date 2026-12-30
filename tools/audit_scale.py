from __future__ import annotations

import argparse
import ast
import json
import sys
import tokenize
from collections.abc import Iterable
from pathlib import Path

SOURCE_SUFFIXES = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".css"}
EXCLUDED_PARTS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    "build",
    "target",
    "coverage",
    "vendor",
    "generated",
    "var",
}
MINIMUM_FILES = 1001
MINIMUM_EFFECTIVE_LINES = 101


def python_docstring_lines(source: str, file_path: Path) -> set[int]:
    """Find only real module, class, and function docstrings via Python's AST."""
    try:
        tree = ast.parse(source, filename=str(file_path))
    except SyntaxError:
        return set()
    ignored: set[int] = set()
    candidates: list[ast.AST] = [tree]
    candidates.extend(
        node for node in ast.walk(tree) if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
    )
    for node in candidates:
        body = getattr(node, "body", None)
        if not body:
            continue
        first = body[0]
        if not isinstance(first, ast.Expr) or not isinstance(first.value, ast.Constant):
            continue
        if not isinstance(getattr(first.value, "value", None), str):
            continue
        start = first.lineno
        end = getattr(first, "end_lineno", start)
        ignored.update(range(start, end + 1))
    return ignored


def python_effective_lines(source: str, file_path: Path) -> int:
    """Count Python source lines while excluding blank, comment, and docstring lines."""
    ignored_docstrings = python_docstring_lines(source, file_path)
    line_tokens: dict[int, bool] = {}
    try:
        stream = tokenize.generate_tokens(iter(source.splitlines(keepends=True)).__next__)
        for token in stream:
            if token.type in {
                tokenize.COMMENT,
                tokenize.NL,
                tokenize.NEWLINE,
                tokenize.INDENT,
                tokenize.DEDENT,
                tokenize.ENDMARKER,
                tokenize.ENCODING,
            }:
                continue
            if token.type == tokenize.STRING and token.start[0] in ignored_docstrings:
                continue
            for number in range(token.start[0], token.end[0] + 1):
                if number not in ignored_docstrings:
                    line_tokens[number] = True
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return 0
    return len(line_tokens)


def c_style_effective_lines(source: str) -> int:
    """Count code-bearing JS or CSS lines with a comment and quote state machine."""
    executable_lines: set[int] = set()
    state = "normal"
    escaped = False
    line_number = 1
    index = 0
    while index < len(source):
        current = source[index]
        following = source[index + 1] if index + 1 < len(source) else ""
        if current == "\n":
            if state == "line-comment":
                state = "normal"
            if state not in {"block-comment", "line-comment"}:
                state = "normal" if state in {"single-quote", "double-quote"} else state
            line_number += 1
            escaped = False
            index += 1
            continue
        if state == "line-comment":
            index += 1
            continue
        if state == "block-comment":
            if current == "*" and following == "/":
                state = "normal"
                index += 2
                continue
            index += 1
            continue
        if state in {"single-quote", "double-quote", "template"}:
            executable_lines.add(line_number)
            delimiter = {"single-quote": "'", "double-quote": '"', "template": "`"}[state]
            if escaped:
                escaped = False
            elif current == "\\":
                escaped = True
            elif current == delimiter:
                state = "normal"
            index += 1
            continue
        if current == "/" and following == "/":
            state = "line-comment"
            index += 2
            continue
        if current == "/" and following == "*":
            state = "block-comment"
            index += 2
            continue
        if current == "'":
            state = "single-quote"
            executable_lines.add(line_number)
            index += 1
            continue
        if current == '"':
            state = "double-quote"
            executable_lines.add(line_number)
            index += 1
            continue
        if current == "`":
            state = "template"
            executable_lines.add(line_number)
            index += 1
            continue
        if not current.isspace():
            executable_lines.add(line_number)
        index += 1
    return len(executable_lines)


def effective_lines(file_path: Path) -> int:
    """Dispatch to a language-aware line counter for a supported source file."""
    try:
        source = file_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return 0
    if file_path.suffix.lower() == ".py":
        return python_effective_lines(source, file_path)
    return c_style_effective_lines(source)


def source_files(root: Path) -> Iterable[Path]:
    """Yield first-party source files while excluding caches and generated output."""
    for file_path in sorted(root.rglob("*")):
        if not file_path.is_file() or file_path.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        relative_parts = set(file_path.relative_to(root).parts)
        if relative_parts & EXCLUDED_PARTS:
            continue
        if file_path.name.endswith(".min.js") or file_path.name.endswith(".min.css"):
            continue
        yield file_path


def build_report(root: Path, minimum_files: int, minimum_lines: int) -> dict[str, object]:
    """Compute exact per-file and aggregate counts from the current project tree."""
    entries = []
    for file_path in source_files(root):
        count = effective_lines(file_path)
        entries.append(
            {
                "path": file_path.relative_to(root).as_posix(),
                "effective_lines": count,
                "meets_per_file_limit": count >= minimum_lines,
            }
        )
    qualified = [entry for entry in entries if entry["meets_per_file_limit"]]
    below = [entry for entry in entries if not entry["meets_per_file_limit"]]
    scale_passed = len(qualified) >= minimum_files and not below
    return {
        "root": str(root),
        "source_candidates": len(entries),
        "qualified_files": len(qualified),
        "files_below_line_limit": len(below),
        "minimum_files": minimum_files,
        "minimum_effective_lines_per_file": minimum_lines,
        "total_effective_lines": sum(int(entry["effective_lines"]) for entry in entries),
        "scale_requirement_passed": scale_passed,
        "qualified": qualified,
        "below_limit": below,
    }


def render_text(report: dict[str, object]) -> str:
    """Format a reproducible audit with each passing and short file named."""
    lines = [
        f"Project root: {report['root']}",
        f"Source candidates: {report['source_candidates']}",
        f"Files meeting per-file limit: {report['qualified_files']}",
        f"Files below per-file limit: {report['files_below_line_limit']}",
        f"Total effective source lines: {report['total_effective_lines']}",
        f"Required files: {report['minimum_files']}; effective lines per file: {report['minimum_effective_lines_per_file']}",
        f"Scale requirement: {'PASS' if report['scale_requirement_passed'] else 'NOT MET'}",
        "",
        "FILES MEETING THE PER-FILE LIMIT",
    ]
    qualified = report["qualified"]
    below = report["below_limit"]
    for entry in qualified:
        lines.append(f"  PASS {entry['effective_lines']:>5}  {entry['path']}")
    lines.extend(["", "FILES BELOW THE PER-FILE LIMIT"])
    for entry in below:
        lines.append(f"  FAIL {entry['effective_lines']:>5}  {entry['path']}")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    """Read audit thresholds and output mode without external dependencies."""
    default_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Audit first-party source and test file scale")
    parser.add_argument(
        "--root", type=Path, default=default_root, help="project root to audit; defaults to this tool's project"
    )
    parser.add_argument("--minimum-files", type=int, default=MINIMUM_FILES)
    parser.add_argument("--minimum-lines", type=int, default=MINIMUM_EFFECTIVE_LINES)
    parser.add_argument("--json", action="store_true", help="print the exact report as JSON")
    parser.add_argument("--strict", action="store_true", help="return status 2 unless both scale thresholds are met")
    args = parser.parse_args()
    args.root = args.root.resolve()
    if args.minimum_files < 1 or args.minimum_lines < 1:
        parser.error("thresholds must be positive integers")
    return args


def main() -> int:
    """Run and print the complete scale report; strict mode is CI-friendly."""
    args = parse_args()
    if not args.root.is_dir():
        print(f"Project root does not exist: {args.root}", file=sys.stderr)
        return 2
    report = build_report(args.root, args.minimum_files, args.minimum_lines)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_text(report), end="")
    if args.strict and not report["scale_requirement_passed"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
