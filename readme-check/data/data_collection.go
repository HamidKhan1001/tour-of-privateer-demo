package data

import (
	"fmt"
	"os"

	"github.com/privateerproj/privateer-sdk/config"
)

// Payload is what every step receives: the folder being checked.
type Payload struct {
	Config *config.Config
	Dir    string
}

// Loader reads the optional `path` var (default: the current folder) and
// makes sure it is a folder, so steps never have to handle a missing one.
func Loader(cfg *config.Config) (payload any, err error) {
	dir := "."
	if v, ok := cfg.Vars["path"].(string); ok && v != "" {
		dir = v
	}
	info, err := os.Stat(dir)
	if err != nil {
		return nil, fmt.Errorf("path %q: %w", dir, err)
	}
	if !info.IsDir() {
		return nil, fmt.Errorf("path %q is not a folder", dir)
	}
	return Payload{Config: cfg, Dir: dir}, nil
}
