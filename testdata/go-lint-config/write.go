// Package write is a CI fixture for a repository with its own golangci-lint
// configuration.
package write

import "io"

// Hello writes a greeting to w, ignoring the error on purpose: see
// .golangci.yml in this directory.
func Hello(w io.Writer) {
	w.Write([]byte("hello"))
}
