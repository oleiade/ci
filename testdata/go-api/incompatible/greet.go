// Package greet is an API compatibility fixture.
package greet

// Options configures a greeting.
type Options struct {
	Name string
}

// Hello returns a greeting. Bye is removed: an incompatible change.
func Hello(opts Options) string {
	return "hello " + opts.Name
}
