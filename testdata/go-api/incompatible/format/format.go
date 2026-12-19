// Package format is an API compatibility fixture subpackage.
package format

// Upper returns s unchanged. The new parameter is an incompatible change.
func Upper(s string, _ bool) string {
	return s
}
