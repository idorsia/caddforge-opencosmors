# Preparation validation

Validated locally with Python 3.13.12, setuptools 82.0.1, build 1.4.2, and
Twine 7.0.0. This is technical validation of a repackaging candidate, not a
claim that every upstream scientific feature or supported Python version was tested.

- Source archive and wheel build successfully; the wheel was built from the sdist.
- Both artifacts pass `twine check --strict`.
- `scripts/verify_release.py` verifies source and artifact runtime bytes against
  the exact pinned upstream snapshot, all original source inputs in the sdist,
  dependency metadata, and licence/notice texts.
- The installed wheel preserves the `opencosmorspy` import namespace.
- Water/ethanol mixture and pure-water calculations give exactly the same
  results as the pinned upstream source, with finite mixture activity
  coefficients and a zero pure-component log activity coefficient.
- CADDForge QM's five lightweight tests pass using the installed renamed wheel.

The complete unmodified upstream test suite has **11 passed / 11 failed** in
this environment. Running the same suite against the untouched pinned source
produces the same failures: seven references to missing/renamed test-fixture
paths, one undefined `info` variable, and three assertions using parser fields
that are empty or unset for the provided fixture. These tests and fixtures
are intentionally retained unchanged. No regression caused by repackaging was
identified by the source-byte comparison or numerical smoke check.

No release has been uploaded or tagged. The initial commit contains the
maintained metadata, release guards, package-specific CI checks, and workflow. The candidate version is
`0.0.1`; current CADDForge dependencies still refer to the original Git source.

## Release automation validation

The maintained source and issue URLs are declared in project metadata and
verified in the wheel. The GitHub workflow separates building, installed-wheel
testing, and OIDC publication. Release guards reject mismatched, developmental,
and local-version tags; only matching pushed public release tags may publish.
Local validation exercises these guards, the package-specific CI test commands,
source/archive provenance checks, and strict distribution metadata checks.
GitHub runner matrix executions and actual PyPI publishing require the initial
push and the account-side Trusted Publisher configuration; they cannot be
validated by the local checks alone.

The installed-wheel CI profile passes locally: **21 passed / 11 strict expected
upstream failures**. This includes the 11 working original parser tests, three
installed-package/numerical regressions, and seven release-version guard tests.
The guarded upstream failures remain visible as ordinary failures without
`--upstream-baseline`; no upstream scientific files or fixtures were changed.

Both workflow files pass actionlint 1.7.12. Both rebuilt artifacts pass strict
Twine checks, runtime/source provenance verification, maintained-URL metadata
checks, and the matching initial release-tag check.
