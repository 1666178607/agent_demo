from __future__ import annotations

import argparse
import dataclasses
import pathlib
import re
from typing import Iterable


SOURCE_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".vue",
    ".java",
    ".go",
    ".rs",
    ".cs",
    ".php",
    ".rb",
}

IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
}

SECRET_PATTERNS = [
    re.compile(r"api[_-]?key\s*=\s*['\"][^'\"]{12,}['\"]", re.IGNORECASE),
    re.compile(r"secret\s*=\s*['\"][^'\"]{12,}['\"]", re.IGNORECASE),
    re.compile(r"token\s*=\s*['\"][^'\"]{12,}['\"]", re.IGNORECASE),
]


@dataclasses.dataclass
class Finding:
    file: pathlib.Path
    line: int
    severity: str
    title: str
    detail: str
    suggestion: str


class PlannerAgent:
    def create_plan(self, root: pathlib.Path) -> list[str]:
        return [
            f"Scan source files under {root}",
            "Detect maintainability, safety, and test coverage signals",
            "Prioritize findings by severity",
            "Generate a Markdown report for review or application proof",
        ]


class ScannerAgent:
    def iter_source_files(self, root: pathlib.Path) -> Iterable[pathlib.Path]:
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if any(part in IGNORE_DIRS for part in path.parts):
                continue
            if path.suffix.lower() in SOURCE_EXTENSIONS:
                yield path

    def read_text(self, path: pathlib.Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return path.read_text(encoding="utf-8", errors="ignore")


class ReviewerAgent:
    def review_file(self, path: pathlib.Path, text: str, root: pathlib.Path) -> list[Finding]:
        findings: list[Finding] = []
        lines = text.splitlines()
        relative = path.relative_to(root)

        for index, line in enumerate(lines, start=1):
            stripped = line.strip()
            is_comment = stripped.startswith(("#", "//", "/*", "*"))

            if is_comment and ("TODO" in stripped or "FIXME" in stripped):
                findings.append(
                    Finding(
                        file=relative,
                        line=index,
                        severity="medium",
                        title="Unresolved work marker",
                        detail="The file contains TODO or FIXME comments that may hide unfinished behavior.",
                        suggestion="Turn the comment into a tracked issue or complete the implementation before release.",
                    )
                )

            if any(pattern.search(line) for pattern in SECRET_PATTERNS):
                findings.append(
                    Finding(
                        file=relative,
                        line=index,
                        severity="high",
                        title="Possible secret in source code",
                        detail="A line looks like it may contain an API key, token, or secret.",
                        suggestion="Move secrets into environment variables or a managed secret store.",
                    )
                )

            if re.match(r"^\s*except\s*:", line):
                findings.append(
                    Finding(
                        file=relative,
                        line=index,
                        severity="medium",
                        title="Broad exception handling",
                        detail="A bare except can hide unexpected failures and make debugging harder.",
                        suggestion="Catch a specific exception type and preserve useful error context.",
                    )
                )

        if len(lines) > 400:
            findings.append(
                Finding(
                    file=relative,
                    line=1,
                    severity="low",
                    title="Large source file",
                    detail=f"The file has {len(lines)} lines, which can make review and maintenance harder.",
                    suggestion="Consider splitting unrelated responsibilities into smaller modules.",
                )
            )

        return findings


class ReporterAgent:
    def build_report(self, plan: list[str], findings: list[Finding]) -> str:
        severity_order = {"high": 0, "medium": 1, "low": 2}
        sorted_findings = sorted(findings, key=lambda item: (severity_order[item.severity], str(item.file), item.line))

        lines = [
            "# Agent Code Review Report",
            "",
            "## Workflow Plan",
            "",
        ]

        for step in plan:
            lines.append(f"- {step}")

        lines.extend(
            [
                "",
                "## Summary",
                "",
                f"- Total findings: {len(sorted_findings)}",
                f"- High: {sum(item.severity == 'high' for item in sorted_findings)}",
                f"- Medium: {sum(item.severity == 'medium' for item in sorted_findings)}",
                f"- Low: {sum(item.severity == 'low' for item in sorted_findings)}",
                "",
                "## Findings",
                "",
            ]
        )

        if not sorted_findings:
            lines.append("No obvious risks were detected by the current rule set.")
            return "\n".join(lines) + "\n"

        for finding in sorted_findings:
            lines.extend(
                [
                    f"### [{finding.severity.upper()}] {finding.title}",
                    "",
                    f"- Location: `{finding.file}:{finding.line}`",
                    f"- Detail: {finding.detail}",
                    f"- Suggestion: {finding.suggestion}",
                    "",
                ]
            )

        return "\n".join(lines)


def run_review(root: pathlib.Path) -> str:
    planner = PlannerAgent()
    scanner = ScannerAgent()
    reviewer = ReviewerAgent()
    reporter = ReporterAgent()

    plan = planner.create_plan(root)
    findings: list[Finding] = []

    for path in scanner.iter_source_files(root):
        text = scanner.read_text(path)
        findings.extend(reviewer.review_file(path, text, root))

    return reporter.build_report(plan, findings)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a lightweight agentic code review.")
    parser.add_argument("path", type=pathlib.Path, help="Project directory to review")
    parser.add_argument("--output", type=pathlib.Path, help="Optional Markdown report output path")
    args = parser.parse_args()

    root = args.path.resolve()
    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Path is not a directory: {root}")

    report = run_review(root)

    if args.output:
        args.output.write_text(report, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()
