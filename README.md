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

### Go workflow inputs

Every input is optional; the defaults reproduce the workflow's original
behavior, so existing callers need no changes.

| Input | Default | Effect |
| --- | --- | --- |
| `working-directory` | `"."` | Project directory relative to the repository root. |
| `go-version` | `stable` | Go version for setup-go. |
| `go-version-file` | `""` | Version file such as `go.mod`, relative to `working-directory`. When set, it replaces `go-version`. |
| `submodules` | `"false"` | Checkout submodules: `true`, `false`, or `recursive`. |
| `os` | `'["ubuntu-latest"]'` | JSON array of runners for the build and test jobs. |
| `go-versions` | `""` | JSON array of Go versions for the build and test jobs. Empty uses `go-version` or `go-version-file`. |
| `lint` | `false` | Adds a `Lint Go Code` job running golangci-lint v2. |
| `golangci-lint-version` | pinned release | golangci-lint version for the lint job. Renovate keeps the default current. |

`go-version-file`, `os`, `go-versions`, `lint`, and `golangci-lint-version`
are newer than v1.1.0; the example assumes they ship in v1.2.0.

```yaml
jobs:
  go:
    uses: oleiade/ci/.github/workflows/go.yml@v1.2.0
    with:
      go-version-file: go.mod
      lint: true
      os: '["ubuntu-latest", "macos-latest", "windows-latest"]'
      go-versions: '["oldstable", "stable"]'
```

Check names: with the default `os` and `go-versions`, the build and test
jobs keep their names (`Build Go Code`, `Test Go Code`), so required checks
such as `go / Test Go Code` still match. Setting either input to anything
else runs one job per runner and Go version and names each
`Build Go Code (<runner>, <version>)` or `Test Go Code (<runner>, <version>)`;
update required checks accordingly. The vet, format, and lint jobs always run
once on `ubuntu-latest`.

The lint job uses the repository's own golangci-lint configuration
(`.golangci.yml`, `.yaml`, `.toml`, or `.json`) when one exists in
`working-directory` or a parent directory. Otherwise it uses the shared,
conservative [`configs/golangci.yml`](configs/golangci.yml) from the same
oleiade/ci commit as the workflow. When `lint` is false the job is skipped.

### Docker workflow inputs

`docker.yml` builds an image with Buildx and never pushes it: no registry
login, no secrets, `contents: read` only. Use it on pull requests to exercise
Dockerfile changes before a release builds the image. Every input is optional.

| Input | Default | Effect |
| --- | --- | --- |
| `context` | `"."` | Build context relative to the repository root. |
| `file` | `""` | Dockerfile path relative to the repository root. Empty uses `<context>/Dockerfile`. |
| `targets` | `'[""]'` | JSON array of Dockerfile stages, one job each. `""` builds the last stage. |
| `platforms` | `linux/amd64` | Comma-separated platforms; QEMU is set up for the others. |
| `build-args` | `""` | Newline-separated `KEY=value` build arguments. |
| `submodules` | `"false"` | Checkout submodules: `true`, `false`, or `recursive`. |

`docker.yml` is newer than v1.1.0; it ships in the next minor release.

```yaml
jobs:
  docker:
    uses: oleiade/ci/.github/workflows/docker.yml@v1.2.0
    with:
      targets: '["api", "mcp"]'
      platforms: linux/amd64,linux/arm64
      submodules: recursive
```

### Release dry run workflow inputs

`release-dry-run.yml` runs `goreleaser release --snapshot --clean`, which
builds, archives and packages everything the release configuration describes
but publishes nothing: no secrets, `contents: read` only. Use it on pull
requests so that changes to the GoReleaser configuration, the toolchain or the
release tools are exercised before a tag is pushed. Every input is optional.

| Input | Default | Effect |
| --- | --- | --- |
| `working-directory` | `"."` | GoReleaser's working directory, relative to the repository root. |
| `config` | `.goreleaser.yaml` | Configuration file, relative to `working-directory`. |
| `runs-on` | `ubuntu-latest` | Runner. Use the one your release workflow uses. |
| `goreleaser-version` | `latest` | GoReleaser version to install. |
| `rust-targets` | `""` | Comma-separated Rust targets to install on the stable toolchain. Empty skips Rust setup. |
| `zig` | `false` | Installs Zig and cargo-zigbuild, for builds that use `command: zigbuild`. |

`release-dry-run.yml` is newer than v1.1.0; it ships in the next minor release.

```yaml
jobs:
  release-dry-run:
    uses: oleiade/ci/.github/workflows/release-dry-run.yml@v1.2.0
    with:
      runs-on: macos-latest
      rust-targets: aarch64-apple-darwin,x86_64-unknown-linux-gnu,aarch64-unknown-linux-gnu
      zig: true
```

### Go API compatibility workflow inputs

`go-api-compat.yml` compares a Go module's exported API with the same module
at a base Git ref, using `golang.org/x/exp/cmd/apidiff`, and writes the list of
changes to the job summary. Incompatible changes (a removed identifier, a
changed signature, ...) fail the job, so a library cannot break the code built
against it without a decision. Internal packages are not compared. When the
module does not exist at the base ref, or there is no base, the job passes
without comparing. Every input is optional.

| Input | Default | Effect |
| --- | --- | --- |
| `working-directory` | `"."` | Module directory, relative to the repository root. |
| `base-ref` | `""` | Ref to compare against. Empty: the pull request's base commit on pull requests, otherwise the latest `v*` tag reachable from `HEAD`. |
| `base-working-directory` | `""` | Module directory at `base-ref`. Empty: `working-directory`. |
| `go-version` | `stable` | Go version for setup-go. |
| `submodules` | `"false"` | Checkout submodules: `true`, `false`, or `recursive`. |
| `fail-on-incompatible` | `true` | Fail the job when incompatible changes are found. |
| `apidiff-version` | pinned revision | Version of `golang.org/x/exp/cmd/apidiff` to install. |

Outputs: `compared` (`"true"` when a base was compared) and `incompatible`
(`"true"` when incompatible changes were found).

`go-api-compat.yml` is newer than v1.1.0; it ships in the next minor release.

```yaml
jobs:
  api-compat:
    uses: oleiade/ci/.github/workflows/go-api-compat.yml@v1.2.0
```

Consumers should extend the shared preset in `renovate.json`:

```json
{"extends": ["github>oleiade/ci"]}
```

Two typed presets build on it, one per `type` in `repos.yml`:

| Preset | File | Adds to `default.json` |
| --- | --- | --- |
| `github>oleiade/ci:application` | `application.json` | Updates indirect Go dependencies. |
| `github>oleiade/ci:library` | `library.json` | Nothing yet; indirect Go dependencies stay untouched. |

```json
{"extends": ["github>oleiade/ci:application"]}
```

Rules that differ by repository type belong in these files. `default.json`
keeps the behaviour every repository has today, so a repository that still
extends `github>oleiade/ci` sees no change.

The GitHub Actions manager tracks reusable workflow references. The preset
merges minor and patch CI updates after the existing 14-day release age and
passing consumer checks. Major CI updates require manual review and merge.

Security fixes skip the release age. Renovate raises them from GitHub's
Dependabot alerts (where the repository enables them) and from the OSV
database (`osvVulnerabilityAlerts`, direct dependencies only), and opens the
fix PR as soon as a patched version exists.

Lock files are refreshed weekly (`lockFileMaintenance`, before 4am UTC on
Mondays) under the same 14-day release age. Of the managers these repositories
use, only Cargo supports it. Renovate passes the age to cargo
(`minimumReleaseAgePackageManagerSync`), which needs Rust 1.100.0 or later to
enforce it, so the preset makes Renovate run cargo with Rust `1.100` (the
latest 1.100.x; Renovate in this repository moves it to newer minors after the
same release age). This only sets the toolchain Renovate uses; it doesn't
change any crate's `rust-version`. Cargo then also skips crates younger than 14 days when it
resolves the lock file for ordinary Cargo updates.

Indirect Go dependencies (`// indirect` in `go.mod`) are updated only in Go
applications: by `application.json`, and, until goagain extends it, by a rule
in `default.json` that names `oleiade/goagain` (`matchRepositories`). Libraries
keep Renovate's default of leaving them alone, because every bump in a library
raises the minimum version for everyone who builds against it. A new Go
application extends `github>oleiade/ci:application` instead of being added to
that list.

## Self-test

Every pull request, push to `main`, and weekly scheduled run calls every
reusable workflow locally, using the workflow definitions from that commit.
Go and Rust run against tiny dependency-free projects under `testdata/`;
additional Go calls cover linting with the shared configuration and with a
fixture's own configuration (`testdata/go-lint-config`, which only passes when
its configuration takes precedence), `go-version-file`, and the `os` and
`go-versions` matrix inputs;
Docker builds the two stages of `testdata/docker` for `linux/amd64` and
`linux/arm64` with a build argument;
Release dry run builds, archives and packages `testdata/rust-release` with
GoReleaser in snapshot mode on `macos-latest`, like the mymy and motus releases;
Go API compatibility compares the `testdata/go-api` fixtures (a compatible
and an incompatible change against the same base, and a module missing from
the base) and checks the `compared` and `incompatible` outputs, plus
`testdata/go` against the pull request base or the latest tag;
zizmor scans this repository's actual workflows with the auditor persona;
`Check caller templates` checks `templates/` and `repos.yml` statically (see
[templates/README.md](templates/README.md)).
The Go fixture declares its minimum language version while CI selects `stable`,
so the weekly run exercises upstream toolchain updates.

The final `self-test` job requires every called workflow to succeed, including
when a dependency fails, is cancelled, or is skipped. Configure this single job
as a required check on `main`. Add a local call and an entry in its `needs` list
whenever a reusable workflow is added. No secrets need to be configured.

## Repository inventory

`repos.yml` lists every repository that uses this shared CI: whether it is a
library or an application, its language, what its releases ship, and which
reusable workflows it calls or should call, and the caller template its
workflow files follow. Self-test reads it to check that each repository's
`workflows` plus `planned` match its template.

## Caller templates

[`templates/`](templates) holds one set of caller workflow files per
repository type (`go-library`, `go-application`, `rust-application`). Copy a
template's files into a repository's `.github/workflows/` and adjust the
inputs its comments point at. See [templates/README.md](templates/README.md).
