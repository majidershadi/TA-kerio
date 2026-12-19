#!/usr/bin/env bash
# Requires the Splunk AppInspect CLI on PATH. No API credentials are used.
set -euo pipefail
cd "$(dirname "$0")/.."
py="${PYTHON:-python3}"
bash scripts/package.sh
version=$("$py" -c 'import configparser; c = configparser.ConfigParser(); c.read("TA-kerio/default/app.conf"); print(c["launcher"]["version"])')
base="dist/TA-kerio-$version"
for scope in precert cloud; do
  extra=()
  if [[ "$scope" == cloud ]]; then
    extra=(--included-tags cloud)
  fi
  report="$base-$scope.json"
  splunk-appinspect inspect "$base.tar.gz" --mode precert "${extra[@]}" --data-format json --output-file "$report"
  "$py" - "$report" <<'PY'
import json
from pathlib import Path
import sys

summary = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["summary"]
print(summary)
if summary["failure"] or summary["error"] or not summary["success"]:
    sys.exit("AppInspect did not pass. Review " + sys.argv[1])
PY
done
