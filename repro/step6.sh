#!/usr/bin/env bash
# Follow the "Build a plugin" how-to from the Privateer site, steps 1 to 6, exactly as written,
# and show what a beginner sees at step 6.
#
# usage: repro/step6.sh <pvtr-binary> <path-to-catalog.yaml>
#   catalog example: <pvtr clone>/test/data/OSPS_Baseline_2026_02.yaml
# needs: Go, network (go mod tidy). The first run takes a minute or two.
set -u
PVTR=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); CATALOG=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
W=$(mktemp -d); cd "$W"
B=$'\033[1m'; R=$'\033[31m'; G=$'\033[32m'; X=$'\033[0m'

echo "${B}Step 1:${X} pvtr generate-plugin --service-name MyService ..."
"$PVTR" generate-plugin --source-path "$CATALOG" --service-name MyService --organization my-github-org --output-dir my-plugin/ >/dev/null 2>&1 || { echo "generate-plugin failed"; exit 1; }
cd my-plugin
echo "${B}How-to says:${X} \"A generated plugin ships no go.sum\"   ${B}Reality:${X} $( [ -f go.sum ] && echo "${R}go.sum is there${X}" || echo "go.sum missing")"
echo "${B}Build:${X} go mod tidy && go build ./... && go vet ./..."
(go mod tidy && go build ./... && go vet ./...) >/dev/null 2>&1 && echo "  ${G}ok${X}" || { echo "  ${R}failed${X}"; exit 1; }
cp example-config.yml config.yml && go build -o my-plugin . >/dev/null 2>&1

echo; echo "${B}Step 6, exactly as written:${X}  ./my-plugin debug --target my-target -c config.yml -l debug"
./my-plugin debug --target my-target -c config.yml -l debug > out.txt 2>&1; code=$?
sed 's/^/  /' out.txt | cut -c1-220
echo "  ${B}exit code: ${R}$code${X}   (a failed run that exits 0 passes a CI check)"
echo; echo "${B}Same step with the target name the config really defines:${X}  --target myService1"
./my-plugin debug --target myService1 -c config.yml -l debug > out2.txt 2>&1; code2=$?
sed 's/^/  /' out2.txt | cut -c1-220
echo "  ${B}exit code: ${G}$code2${X}   results: $(ls evaluation_results | tr '\n' ' ')"
rm -rf "$W"
