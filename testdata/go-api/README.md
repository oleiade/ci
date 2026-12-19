# go-api fixtures

Three versions of one module, used by the `go-api-compat` self-test jobs:

- `base`: the API every comparison starts from.
- `compatible`: `base` plus a new function and a new field. apidiff must
  report no incompatible change.
- `incompatible`: `base` with a function removed and a signature changed.
  apidiff must report incompatible changes.
