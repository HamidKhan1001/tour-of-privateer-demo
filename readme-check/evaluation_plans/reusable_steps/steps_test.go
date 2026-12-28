package reusable_steps

import (
	"os"
	"path/filepath"
	"runtime"
	"testing"

	"github.com/gemaraproj/go-gemara"

	"github.com/HamidKhan1001/ReadmeCheck/data"
)

func TestReadmeExists(t *testing.T) {
	present := t.TempDir()
	if err := os.WriteFile(filepath.Join(present, "README.md"), []byte("# hi\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	empty := t.TempDir()
	asDir := t.TempDir()
	if err := os.Mkdir(filepath.Join(asDir, "README.md"), 0o755); err != nil {
		t.Fatal(err)
	}

	cases := []struct {
		name string
		dir  string
		want gemara.Result
	}{
		{"README present", present, gemara.Passed},
		{"README missing", empty, gemara.Failed},
		{"README.md is a folder", asDir, gemara.Failed},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			got, _, _ := ReadmeExists(data.Payload{Dir: c.dir})
			if got != c.want {
				t.Errorf("got %v, want %v", got, c.want)
			}
		})
	}
}

// A folder that cannot be searched is missing evidence, not a missing README.
func TestReadmeExistsUnreadableFolderIsUnknown(t *testing.T) {
	if runtime.GOOS == "windows" || os.Geteuid() == 0 {
		t.Skip("permission bits are not enforced here")
	}
	locked := t.TempDir()
	if err := os.WriteFile(filepath.Join(locked, "README.md"), []byte("# hi\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.Chmod(locked, 0o000); err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { _ = os.Chmod(locked, 0o755) })

	got, msg, _ := ReadmeExists(data.Payload{Dir: locked})
	if got != gemara.Unknown {
		t.Errorf("got %v (%q), want Unknown", got, msg)
	}
}
