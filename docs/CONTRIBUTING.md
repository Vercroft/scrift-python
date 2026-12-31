# Contributing to `scrift`

The Python SDK for the Scrift API, published to PyPI as `scrift`. How to report a bug, who may open pull requests and
how to report a vulnerability are the same for every Vercroft repository: see the organisation's
[contribution guide](https://github.com/Vercroft/.github/blob/main/CONTRIBUTING.md) and
[security policy](https://github.com/Vercroft/.github/blob/main/SECURITY.md). This page holds only what is specific
here.

## Commands

Install [uv](https://docs.astral.sh/uv/) 0.13.7, the version CI uses; it installs the Python that `.python-version`
names. Each row is what CI runs, in the job named in the last column.

| To | Run | CI job |
|---|---|---|
| Install, with the git hook | `uv sync --locked && pre-commit install` | every job that uses uv (`uv sync --locked`) |
| Check formatting | `uv run --locked ruff format --check` | Format, lint and types |
| Lint | `uv run --locked ruff check` | Format, lint and types |
| Check types | `uv run --locked mypy` | Format, lint and types |
| Run the full tests with the coverage floor of `pyproject.toml` (85 %) | `uv run --locked pytest --cov` | Python 3.14.10 |
| Run them on Python 3.15, in an environment of its own | `UV_PROJECT_ENVIRONMENT=.venv-3.15 uv run --locked --python 3.15 pytest --cov` | Python 3.15 |
| Run one test file | `uv run --locked pytest tests/test_catalog.py` | none |
| Run the tests with the lowest httpx and pydantic the package promises | the block below | Lowest versions |
| Check every locked package is at least 7 days old | `uv lock --check --refresh` | dependency-age |
| Run every small check, the hooks of `.pre-commit-config.yaml`: no em or en dashes, suppressions listed in `.suppressions` ([allowed forms](https://github.com/Vercroft/engineering-practices/blob/main/docs/suppressions.md)), zizmor (set up once: `VENV="${TMPDIR:-/tmp}/scrift-python-ci-venv"; python3 -m venv "$VENV"; "$VENV/bin/pip" install --require-hashes --only-binary :all: -r .github/requirements/pre-commit.txt -r .github/requirements/zizmor.txt`) | `PATH="$VENV/bin:$PATH" pre-commit run --all-files --hook-stage manual` | Repository checks |
| Check the links between the repository's own files | `lychee --offline --no-progress './**/*.md'` | Local links |
| Scan the staged changes for secrets with `.gitleaks.toml` (CI scans the full history) | `pre-commit run gitleaks` | Secret scan / Full history |
| Build the wheel and the source archive into `dist/` | `uv build` | Test and build (a release) |

The lowest versions go into an environment of their own, so `uv.lock` stays as it is:

```sh
export VIRTUAL_ENV="$PWD/.venv-lowest"
uv venv --clear --python 3.14.10 "$VIRTUAL_ENV"
uv pip install --resolution lowest-direct -r pyproject.toml --group dev
uv pip install --no-config --no-deps -e .
uv run --active --no-sync python scripts/check-lowest-versions.py
uv run --active --no-sync pytest
unset VIRTUAL_ENV
```

`Gate summary` passes only when every CI job passed or was skipped.

## Map

| Path | Holds |
|---|---|
| `scrift/` | The SDK; [ARCHITECTURE.md](ARCHITECTURE.md) explains its layers and how to add an endpoint |
| `scrift/__init__.py` | The public names, and the version: `__version__` is its only place |
| `tests/` | One file per resource; `conftest.py` holds the client and the example answers |
| `docs/` | The architecture and the changelog; `decisions/` holds why |
| `.github/workflows/` | CI with its Gate summary, the PyPI release, the secret scan, files and credits, CodeQL, Scorecard, the link checks, and the package age check with its daily re-run |
| `.github/requirements/` | The hash-pinned pre-commit and zizmor that CI installs |
| `.gitleaks.toml`, `.gitleaksignore`, `.pre-commit-config.yaml` | The secret and personal-data rules, the history findings that are not secrets, and the hooks |
| `scripts/check-lowest-versions.py` | Checks that the lowest-versions environment holds exactly what `pyproject.toml` promises |
| `scripts/check-suppressions.sh`, `.suppressions` | The suppression check and the listing it compares against |

## Boundaries

- Never edit `uv.lock` by hand: run `uv lock`.
- Never raise the lowest httpx or pydantic without a need: every customer of the package has to follow. A new lowest
  version is a line in the changelog.
- Never call the real API in a test: use the `respx_mock` fixture.
- Never put a real API key in a test: use `scrf_testkey123456`, the one placeholder `.gitleaks.toml` allows.
- Never import a type only under `TYPE_CHECKING` in `scrift/`: `inspect.signature` on a public method would fail
  (`tests/test_signatures.py`).
- Never put logic of a resource in `_http.py`: it only carries requests.
- Never add a dependency without the maintainers.
- Never edit `scripts/check-suppressions.sh`: it is the organisation's script from
  [suppressions](https://github.com/Vercroft/engineering-practices/blob/main/docs/suppressions.md), replaced whole.
- Never break a public name, signature or error in a patch release.

## Done means

- Every command in the table passes, as CI runs it.
- New behaviour has a test that failed before the change.
- Every document the change makes wrong is updated or deleted in the same pull request, the method table in `README.md`
  included; a change users notice adds a line to [CHANGELOG.md](CHANGELOG.md).

## Commits and pull requests

Follow the standard's [section 6](https://github.com/Vercroft/engineering-practices/blob/main/STANDARD.md#6-git-pull-requests-and-merging).

## Release

```mermaid
flowchart LR
  PR[Pull request] --> CI[CI and Gate summary]
  CI --> Approval[Maintainer approval]
  Approval --> Main[Merge to main]
  Main --> Tag[Signed release tag]
  Tag --> Build[Build job: tag check, tests, wheel alone]
  Build --> Yes[Approval in the pypi environment]
  Yes --> PyPI[PyPI, with attestations and SBOM]
```

Only a maintainer releases, and nothing is pushed to `main`:

1. In a pull request, set `__version__` in `scrift/__init__.py` and give the version its date in `CHANGELOG.md`.
2. After the merge, on an up-to-date `main`, tag it: `git tag -s vX.Y.Z -m vX.Y.Z`, then `git push origin vX.Y.Z`.
3. Approve the `pypi` environment when the build job is green.
4. Check the new version and its attestations on [PyPI](https://pypi.org/project/scrift/).

PyPI never replaces a published file. When the upload itself failed, re-run the failed job: it uploads the same files.
When a published version is wrong, release the next one.
