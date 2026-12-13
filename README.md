# Shared CI

Reusable GitHub Actions workflows and the Renovate preset for oleiade repositories.

## Releases and consumers

Releases use immutable semantic version tags (`vMAJOR.MINOR.PATCH`). A major
release changes or removes an input, output, secret, or default behavior. Minor
releases add compatible features, including optional inputs; patch releases fix
bugs without changing the interface. Publish releases only after self-test passes.

Consumers should pin an exact release tag instead of `main`. For example, after
`v1.0.0` is published, select the jobs that apply to your project:

```yaml
name: CI
on: [push, pull_request]
permissions:
  contents: read
jobs:
  go:
    uses: oleiade/ci/.github/workflows/go.yml@v1.0.0
  go-security:
    uses: oleiade/ci/.github/workflows/go-security.yml@v1.0.0
  rust:
    uses: oleiade/ci/.github/workflows/rust.yml@v1.0.0
  zizmor:
    uses: oleiade/ci/.github/workflows/zizmor.yml@v1.0.0
```

When zizmor requires SHA pins, replace the tag with that release's full commit
SHA and retain `# v1.0.0` on the same line so Renovate can track the version.
The examples do not imply that this release already exists.

Go and Go Security accept optional `go-version` (default `stable`) and
`submodules` (default `"false"`) inputs. Go, Go Security, and Rust accept
`working-directory` (default `"."`) for projects below the repository root.
Rust uses the stable toolchain. None declares secrets or outputs; zizmor uses
the automatically supplied `GITHUB_TOKEN`.

Consumers should extend the shared preset in `renovate.json`:

```json
{"extends": ["github>oleiade/ci"]}
```

The GitHub Actions manager tracks reusable workflow references. The preset
merges minor and patch CI updates after the existing 14-day release age and
passing consumer checks. Major CI updates require manual review and merge.

## Self-test

Every pull request, push to `main`, and weekly scheduled run calls all four
reusable workflows locally, using the workflow definitions from that commit.
Go and Rust run against tiny dependency-free projects under `testdata/`;
zizmor scans this repository's actual workflows with the auditor persona.
The Go fixture declares its minimum language version while CI selects `stable`,
so the weekly run exercises upstream toolchain updates.

The final `self-test` job requires every called workflow to succeed, including
when a dependency fails, is cancelled, or is skipped. Configure this single job
as a required check on `main`. Add a local call and an entry in its `needs` list
whenever a reusable workflow is added. No secrets need to be configured.

## Repository inventory

`repos.yml` lists every repository that uses this shared CI: whether it is a
library or an application, its language, what its releases ship, and which
reusable workflows it calls or should call. It is data only; no workflow reads
it yet.
