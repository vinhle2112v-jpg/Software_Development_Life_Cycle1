#!/bin/bash
set -euo pipefail
umask 077
src=$(dirname "$(realpath "$0")")
dest="$HOME/.local/share/sdlc-code"
bin="$HOME/.local/bin/sdlc-code"
if [[ -e "$bin" ]] && ! grep -qxF '# SDLC managed launcher' "$bin"; then
    echo "Unmanaged sdlc-code already exists" >&2
    exit 1
fi
mkdir -p "$dest" "$HOME/.local/bin"
install -m 600 "$src/sdlc_code.py" "$dest/sdlc_code.py"
install -m 600 "$src/../examples/supervisor/codex_adapter.py" "$dest/codex_adapter.py"
codex_bin=$(type -P codex)
{
    echo '#!/bin/bash'
    echo '# SDLC managed launcher'
    printf 'export PATH=%q:/usr/local/bin:/usr/bin:/bin\n' "$(dirname "$codex_bin")"
    cat <<'WRAPPER'
unset CODEX_HOME OPENAI_API_KEY CODEX_API_KEY PYTHONPATH
exec /usr/bin/python3 -I -B "$HOME/.local/share/sdlc-code/sdlc_code.py" "$@"
WRAPPER
} > "$dest/launcher"
install -m 700 "$dest/launcher" "$bin"
"$bin" status
