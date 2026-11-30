package greet

import "testing"

func TestHello(t *testing.T) {
	if got := Hello(); got != "deliberate failure" {
		t.Fatalf("Hello() = %q, want deliberate failure", got)
	}
}
