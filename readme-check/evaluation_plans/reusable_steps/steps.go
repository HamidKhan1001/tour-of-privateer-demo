package reusable_steps

import (
	"fmt"
	"os"
	"path/filepath"

	"github.com/gemaraproj/go-gemara"

	"github.com/HamidKhan1001/ReadmeCheck/data"
)

// NotImplemented is a placeholder step. It reports NotRun so a requirement that
// has not been implemented yet is visible in the results without counting as a
// pass or a failure. Replace it with real steps.
func NotImplemented(payload data.Payload) (result gemara.Result, message string, confidence gemara.ConfidenceLevel) {
	return gemara.NotRun, "Not implemented", confidence
}

// ReadmeExists passes when the target folder contains a regular file named
// README.md, and fails with a message that says how to fix it.
func ReadmeExists(payload data.Payload) (result gemara.Result, message string, confidence gemara.ConfidenceLevel) {
	path := filepath.Join(payload.Dir, "README.md")
	info, err := os.Stat(path)
	if err != nil || !info.Mode().IsRegular() {
		return gemara.Failed, fmt.Sprintf("no README.md in %s. Create one, then run again.", payload.Dir), gemara.High
	}
	return gemara.Passed, fmt.Sprintf("found %s", path), gemara.High
}
