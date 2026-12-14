package write

import (
	"bytes"
	"testing"
)

func TestHello(t *testing.T) {
	var buf bytes.Buffer
	Hello(&buf)
	if got := buf.String(); got != "hello" {
		t.Fatalf("Hello() wrote %q, want hello", got)
	}
}
