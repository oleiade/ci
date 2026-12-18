# ci-release-fixture

Fixture for the `release-dry-run` self-test job. Its `.goreleaser.yaml` mirrors
the shape of the mymy and motus release configurations: a native macOS build,
Linux builds through cargo-zigbuild, archives, Linux packages and a Homebrew
formula. Snapshot mode never publishes any of them.
