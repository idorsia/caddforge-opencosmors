# Releasing caddforge-opencosmors

Initial maintained version: `0.0.1`. The repository contains a source snapshot
and its release workflow; publication happens separately from the initial commit.

See `VALIDATION.md` for the preparation checks and known upstream limitations.

## Build and inspect

From this directory, use a dedicated environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip build twine tomli
python -m build
python -m twine check --strict dist/*
python scripts/verify_release.py .
```

`python -m build` creates an sdist and builds the wheel from that sdist, verifying
that the published sources can rebuild the wheel. The verification script
checks runtime file hashes against `UPSTREAM.json`, names, versions, licence
files, dependencies, and wheel platform metadata. Runtime files must remain
byte-for-byte identical to the pinned source for this repackaging release.
Build outputs belong in `dist/` and are ignored by Git.

Install into a disposable environment to check imports and any supported CLI.
Do not install both upstream and renamed distributions into one environment;
they own the same import package.

## Publish manually when approved

The GitHub workflow below supports tag-triggered publishing. Manual upload is
an alternative; do not publish the same version through both routes. Verify the
exact files
and candidate version, retain original authors/notices, and publish both the
wheel and its matching source distribution. Once publication is approved:

```bash
python -m twine upload dist/*
```

Use a scoped PyPI token through Twine's prompt or your approved credential
store; do not save credentials in this source directory. For subsequent
maintained releases, increment the normal patch version.
Reserve `.postN` for corrections that do not affect distributed software.
For new upstream revisions, update `UPSTREAM.json` from the actual
source, preserve licences, review dependency/data changes, and choose the next
version explicitly. Commit/tag only when requested.

After these distributions exist on PyPI, replace the Git URL requirements in
CADDForge QM and docking with tested named requirements and update the bundle's
component releases/pins and documentation together. Those requirements are
intentionally unchanged during this preparation.

## LGPL source availability

Distribute the source archive alongside the wheel. It contains the complete
Python implementation, the packaging changes, upstream tests and examples,
provenance, and GPLv3/LGPLv3 texts. The original import namespace remains open
to replacement by an API-compatible modified library; this package does not
add checks that prevent replacing the implementation.

## GitHub CI and Trusted Publishing

`.github/workflows/release.yml` builds and verifies both distributions on every
branch push, pull request, and manual workflow run. It tests the built wheel,
then publishes the same tested artifacts only for a pushed `v*` tag whose version
matches `pyproject.toml`, `UPSTREAM.json`, and the wheel metadata. Branch pushes,
pull requests, and manual validation runs never publish.

Before pushing the first release tag:

1. Create the GitHub `pypi` environment. Restrict it to release tags and configure
   required reviewers if you want approval before an upload.
2. In PyPI's Trusted Publisher settings, register this pending project with:
   - PyPI project: `caddforge-opencosmors`
   - GitHub owner: `idorsia`
   - Repository: `caddforge-opencosmors`
   - Workflow filename: `release.yml`
   - Environment: `pypi`

3. Commit the reviewed sources, run the checks below, then create an annotated
   `v0.0.1` tag on the validated commit. Pushing that tag starts publication.
   Do not push a release tag until you intend to upload that version.

The publisher uses short-lived OIDC credentials and needs no `PYPI_API_TOKEN`.
Only the publishing job has `id-token: write`; it downloads the verified
artifacts without checking out or building repository code. The workflow itself
is included in the source archive. `.gitattributes` disables newline conversion
so the pinned source and fixture hashes survive checkout on every platform. Both wheel and source archive are uploaded.

```bash
python scripts/check_release.py . --tag v0.0.1
```

CI tests Python 3.10 and 3.12 on Linux, Windows, and macOS. The upstream tests
and fixtures remain unchanged. `tests/conftest.py` supplies an opt-in
`--upstream-baseline` profile for exactly 11 documented upstream defects.
These are strict expected failures, restricted to their known exception types:
a new failure or an unexpected pass blocks release. Ordinary pytest runs still
expose the upstream failures. Added numerical tests validate the water/ethanol
mixture and pure-water reference state used by CADDForge's COSMO-RS path.

```bash
python -m pytest --import-mode=importlib tests --upstream-baseline -q
```

When running outside the checkout, first copy the tests directory into the
working directory so the preserved upstream relative fixture paths resolve.
The imported scientific package must come from the installed wheel.
