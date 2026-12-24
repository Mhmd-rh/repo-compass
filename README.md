# Repo Compass
Repo Compass creates a small, explainable readiness report for a local software repository. It checks for common project signals such as a README, license, contribution guide, tests, and CI workflow, then prints a Markdown or JSON report.
It runs entirely on your machine, uses only the Python standard library, and never uploads repository contents.
## Quick start
Requires Python 3.10 or newer.
```sh
python -m src.repo_compass .
python -m src.repo_compass . --format json --output repo-report.json
```
The report is a checklist, not a quality score or security audit. It does not read source files or inspect Git history. It looks only for a documented set of files and directories at the repository root.
## Checks
- Project overview: `README.md`, `README.rst`, or `README`
- License: common `LICENSE` file names
- Contribution guide: `CONTRIBUTING.md` or `.github/CONTRIBUTING.md`
- Tests: a `tests/` or `test/` directory
- Continuous integration: a workflow in `.github/workflows/`
- Security contact/process: `SECURITY.md` or `.github/SECURITY.md`
- Code ownership: `CODEOWNERS` at the root or under `.github/`
- Community standards: `CODE_OF_CONDUCT.md` at the root or under `.github/`
## Options
```text
python -m src.repo_compass PATH [--format markdown|json] [--output FILE]
```
Without `--output`, the report is printed to the terminal. The command exits with status 0 after a report is generated, including when some checklist items are missing. Invalid paths or write errors produce a non-zero status.
## Development
```sh
python -m src.repo_compass .
```
No install step or third-party dependency is required.
## Contributing
Open an issue or pull request with a clear example of how a check would help maintainers. Keep the report criteria explicit and easy to understand.
## License
MIT. See [LICENSE](LICENSE).
