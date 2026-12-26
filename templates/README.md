# Caller templates

Starting points for a repository's own workflow files, one directory per
repository type. [`repos.yml`](../repos.yml) says which template each
repository follows (`template:`).

| Template | For | Files |
| --- | --- | --- |
| [`go-library`](go-library) | Go modules others build against | `ci.yml` (build, test and lint at the go.mod version, build and test at the latest Go, API compatibility on pull requests), `security.yml` (govulncheck on pushes, pull requests and daily) |
| [`go-application`](go-application) | Go programs that ship binaries or images | `ci.yml` (build, test and lint at the go.mod version), `security.yml`, `docker.yml` (image build without push on pull requests, only with a Dockerfile) |
| [`rust-application`](rust-application) | Rust programs that ship binaries | `ci.yml` (format, lint, build and test; GoReleaser snapshot of the release), `security.yml` (cargo-deny advisories on pushes, pull requests and daily) |

## Using a template

1. Copy the files into `.github/workflows/`.
2. Replace `$default-branch` with the repository's default branch.
3. Adjust the inputs the comments point at (Docker targets and platforms,
   release runner and Rust targets) to match the release workflow.
4. Keep repository-specific jobs (load tests, data syncs, releases) in their
   own files.

The templates call every workflow at the same release tag. When zizmor
requires SHA pins, replace the tag with that release's full commit SHA and
keep `# vX.Y.Z` on the same line so Renovate can track it.

The templates are written for **v1.2.0**: they use inputs and workflows that
are newer than v1.1.0. Don't copy them into a repository before that tag
exists.

## How they are checked

Nothing runs a template, so the `Check caller templates` job of
[self-test](../.github/workflows/self-test.yml) runs
[`check-templates.py`](../.github/scripts/check-templates.py), which fails when:

- a template calls something other than an oleiade/ci reusable workflow, or
  the templates call different refs, or a ref isn't a `vX.Y.Z` tag;
- a called workflow doesn't exist or isn't callable;
- a `with:` key isn't a declared input, has a value of the wrong type, or a
  required input is missing;
- a template passes an undeclared secret or `secrets: inherit`;
- a template sets no top-level `permissions` or doesn't run on pull requests;
- a repository's `workflows` plus `planned` in `repos.yml` differ from the
  workflows its template calls.
