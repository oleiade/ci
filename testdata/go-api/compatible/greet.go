// Package greet is an API compatibility fixture.
package greet

// Options configures a greeting.
type Options struct {
	Name     string
	Greeting string
}

// Hello returns a greeting.
func Hello(opts Options) string {
	return "hello " + opts.Name
}

// Bye returns a farewell.
func Bye() string {
	return "bye"
}

// Wave returns a wave. Adding it is a compatible change.
func Wave() string {
	return "wave"
}
