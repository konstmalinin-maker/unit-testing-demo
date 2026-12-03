"""Capture Chromium views of genuine local command output and coverage HTML.

Run from repository root with Playwright available and chromium in PATH.
The output is not presented as GitHub Actions evidence.
"""
from html import escape
from pathlib import Path
import os
import re
import subprocess
import sys


from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence"
PY = sys.executable
PYTEST = [PY, "-m", "pytest"]
MUTMUT = str(Path(PY).parent / "mutmut")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def command(filename, args, expected_status=0):
    env = dict(os.environ, PY_COLORS="0", TERM="dumb")
    result = subprocess.run(
        args, cwd=ROOT, env=env, encoding="utf-8", stderr=subprocess.STDOUT,
        stdout=subprocess.PIPE, check=False,
    )
    output = ANSI.sub("", result.stdout)
    if result.returncode != expected_status:
        raise RuntimeError(f"{args} returned {result.returncode}\n{output}")
    (OUT / filename).write_text(output, encoding="utf-8")
    return output


def box(page, path, title, prompt, output):
    page.set_content(
        """<!doctype html><meta charset="utf-8"><style>
        body{box-sizing:border-box;margin:0;padding:24px;background:#102234;color:#f5f8fe}
        h1{font:600 19px sans-serif;margin:0 0 15px}
        pre{color:#d8f6df;font:16px/1.39 'DejaVu Sans Mono',monospace;white-space:pre-wrap;
        margin:0;padding:16px;border:1px solid #5b7788;border-radius:4px;background:#10171e}
        </style>"""
        + f"<h1>{escape(title)}</h1><pre>$ {escape(prompt)}\n{escape(output)}</pre>"
    )
    page.screenshot(path=str(OUT / path), full_page=True)


def main():
    OUT.mkdir(exist_ok=True)
    tests = command("pytest.txt", [*PYTEST, "tests/", "-v"])
    coverage_settings = ["--cov=app", "--cov-report=term-missing"]
    command(
        "coverage.txt",
        [*PYTEST, *coverage_settings, "--cov-report=html", "--cov-report=json",
         "--cov-fail-under=80", "tests/"],
    )
    command(
        "local-threshold-101.txt",
        [*PYTEST, *coverage_settings, "--cov-fail-under=101", "tests/"], 4,
    )
    failure = command(
        "local-coverage-failure.txt",
        [*PYTEST, *coverage_settings, "--cov-fail-under=100", "tests/", "-k",
         "test_regular_customer_small_order"], 1,
    )
    mutations = command("mutmut-results.txt", [MUTMUT, "results", "--all", "true"])
    counts = {}
    for status in re.findall(r": ([a-z ]+)$", mutations, re.M | re.I):
        counts[status] = counts.get(status, 0) + 1
    if not counts or set(counts) != {"killed"}:
        raise RuntimeError(f"Unexpected mutation results: {counts}")
    # Show the tail of the actual mutmut run (last rendered counter) plus the
    # actual checked result counts and a representative slice of output.
    run_log = ROOT / "mutmut-run.log"
    progress = ""
    if run_log.exists():
        lines = ANSI.sub("", run_log.read_text(encoding="utf-8")).splitlines()
        progress = "\n".join(line for line in lines if "mutations/second" in line)
        last = next((line for line in reversed(lines) if "🎉" in line), "")
        progress = last + "\n" + progress + "\n"
    summary = progress + f"Статусы в полном выводе: {counts}\n\n"
    summary += "\n".join(mutations.splitlines()[:18])
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_BIN"), args=["--no-sandbox"],
        )
        page = browser.new_page(viewport={"width": 1210, "height": 690})
        test_excerpt = "\n".join(tests.splitlines()[:13] + ["[середина вывода опущена]"] + tests.splitlines()[-9:])
        box(page, "01-pytest.png", "Локальный прогон pytest: снимок вывода",
            "python -m pytest tests/ -v", test_excerpt)
        page.goto((ROOT / "htmlcov" / "index.html").as_uri())
        page.screenshot(path=str(OUT / "02-html-coverage.png"), full_page=True)
        box(page, "03-mutmut.png", "Локальный прогон mutmut: снимок вывода",
            "mutmut results --all true", summary)
        box(page, "04-local-red-gate.png", "Локальная проверка порога покрытия",
            "python -m pytest --cov=app --cov-report=term-missing --cov-fail-under=100 tests/ -k test_regular_customer_small_order", failure)
        browser.close()


if __name__ == "__main__":
    main()
