#!/usr/bin/env bash
# Check what the kit needs. Usage: bash doctor.sh [workspace]
KIT="$(cd "$(dirname "$0")/.." && pwd)"; WS="${1:-.}"
ok(){ echo "  ok   $1"; }; no(){ echo "  MISSING  $1"; }
echo "job-apply-kit doctor (kit: $KIT)"
python3 -c 'import sys; assert sys.version_info >= (3, 11)' 2>/dev/null && ok "python 3.11+" || no "python 3.11+ (needed for tomllib)"
PY="${JOBKIT_PYTHON:-$HOME/.jobkit-venv/bin/python}"
"$PY" -c 'import reportlab' 2>/dev/null && ok "reportlab ($PY)" \
  || no "reportlab: python3 -m venv ~/.jobkit-venv && ~/.jobkit-venv/bin/pip install reportlab"
command -v node >/dev/null && ok "node $(node --version)" || no "node (only for filling forms, tier 2+)"
[ -d "$KIT/scripts/browser/node_modules/playwright-core" ] && ok "playwright-core" \
  || no "playwright-core (tier 2+): cd \"$KIT/scripts/browser\" && npm install"
for c in google-chrome google-chrome-stable chromium chromium-browser; do command -v $c >/dev/null && { ok "chrome ($c)"; break; }; done
command -v pdftotext >/dev/null && ok "pdftotext" || echo "  optional pdftotext (poppler): lets Claude re-read built PDFs"
if [ -f "$WS/jobkit.toml" ]; then ok "workspace config $WS/jobkit.toml"; python3 "$KIT/scripts/check_config.py" "$WS/jobkit.toml"
else no "workspace config: run /job-apply-kit:setup in your job-search folder"; fi
