"""Generate a checklist report for a local software repository."""
from __future__ import annotations
import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

@dataclass(frozen=True)
class Check:
    key: str
    label: str
    present: bool
    evidence: str
    recommendation: str

@dataclass(frozen=True)
class Report:
    path: str
    checks: tuple[Check, ...]
    @property
    def present_count(self) -> int:
        return sum(check.present for check in self.checks)

def find(root: Path, names: tuple[str, ...]) -> str | None:
    for name in names:
        if (root / name).exists():
            return name
    return None

def file_check(root: Path, key: str, label: str, names: tuple[str, ...], tip: str) -> Check:
    evidence = find(root, names)
    return Check(key, label, evidence is not None, evidence or "Not found", tip)

def build_report(path: Path) -> Report:
    root = path.expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path does not exist: {path}")
    if not root.is_dir():
        raise NotADirectoryError(f"Expected a directory: {path}")
    workflow_dir = root / ".github" / "workflows"
    workflow_files = sorted(p.name for p in workflow_dir.iterdir() if p.is_file()) if workflow_dir.is_dir() else []
    ci_evidence = ", ".join(f".github/workflows/{name}" for name in workflow_files) or "Not found"
    tests = "tests/" if (root / "tests").is_dir() else ("test/" if (root / "test").is_dir() else "Not found")
    checks = (
        file_check(root, "readme", "Project overview", ("README.md", "README.rst", "README"), "Add a README with purpose, setup, and an example."),
        file_check(root, "license", "License", ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"), "Add a license that explains how others may use the project."),
        file_check(root, "contributing", "Contribution guide", ("CONTRIBUTING.md", ".github/CONTRIBUTING.md"), "Explain how to report issues and propose changes."),
        Check("tests", "Test suite", tests != "Not found", tests, "Add a test directory and document how to run it."),
        Check("ci", "Continuous integration", bool(workflow_files), ci_evidence, "Add an automated workflow for project checks."),
        file_check(root, "security", "Security policy", ("SECURITY.md", ".github/SECURITY.md"), "Document how to report vulnerabilities."),
        file_check(root, "codeowners", "Code ownership", ("CODEOWNERS", ".github/CODEOWNERS"), "Optionally identify people responsible for reviews."),
        file_check(root, "conduct", "Community standards", ("CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"), "Set clear expectations for participation."),
    )
    return Report(str(root), checks)

def render_markdown(report: Report) -> str:
    lines = ["# Repository readiness checklist", "", f"Path: {report.path}", f"Present: {report.present_count} of {len(report.checks)} checks", "", "This checks file presence only; it does not rate code quality, project impact, or security.", "", "| Check | Status | Evidence | Suggested next step |", "| --- | --- | --- | --- |"]
    for check in report.checks:
        status = "Present" if check.present else "Missing"
        lines.append(f"| {check.label} | {status} | {check.evidence} | {check.recommendation} |")
    return "\n".join(lines) + "\n"

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=Path.cwd(), help="repository directory")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", type=Path, help="write report to a file")
    args = parser.parse_args(argv)
    try:
        report = build_report(args.path)
        content = render_markdown(report) if args.format == "markdown" else json.dumps(asdict(report), indent=2) + "\n"
        if args.output:
            args.output.expanduser().write_text(content, encoding="utf-8")
        else:
            sys.stdout.write(content)
    except (OSError, ValueError) as exc:
        print(f"repo-compass: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
