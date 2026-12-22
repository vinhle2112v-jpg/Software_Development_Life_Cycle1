#!/bin/bash
# Local protocol simulation. No network calls or real account.
set -euo pipefail
base=$(mktemp -d)
trap 'rm -rf "$base"' EXIT
export HOME="$base" PATH="$base:$PATH"
cat > "$base/codex" <<'PY'
#!/usr/bin/python3
import json, os, sys
from pathlib import Path
home=Path.home()
thread='12345678-1234-1234-1234-123456789abc'
if sys.argv[1]=='app-server':
    for line in sys.stdin:
        command=json.loads(line)
        if command.get('id')==1:
            print('{"id":1,"result":{}}',flush=True)
        if command.get('id')==2:
            used=100 if (home/'limited').exists() else 5
            print(json.dumps(dict(id=2,result=dict(rateLimits=dict(primary=dict(usedPercent=used))))),flush=True)
elif sys.argv[1]=='exec':
    print(json.dumps({'type':'thread.started','thread_id':thread}))
    if 'resume' in sys.argv:
        assert sys.argv[-2]==thread
        assert Path('work').read_text()=='partial'
        Path('work').write_text('complete')
        print('{"type":"turn.completed"}')
    else:
        Path('work').write_text('partial')
        (home/'limited').touch()
        print('{"type":"turn.failed","error":{"message":"Usage limit reached"}}')
        sys.exit(1)
else:
    sys.exit(2)
PY
chmod +x "$base/codex"
bash "$(dirname "$0")/../automation/install.sh"
bin="$base/.local/bin/sdlc-code"
mkdir "$base/repo"
cd "$base/repo"
git init -q
git -c user.email=test@example.org -c user.name=Test commit --allow-empty -qm demo
"$bin" start --approve "test only" | grep WAITING
"$bin" tick
test "$(cat work)" = partial
rm "$base/limited"
# Advance deadline in this temporary fixture only.
sed -i -E 's/"next": [0-9]+/"next": 0/' "$base/.local/state/sdlc-ai/coding/job.json"
cd "$base"
"$bin" tick
"$bin" status | grep DONE
test "$(cat repo/work)" = complete
echo 'PASS simulated quota interruption and recovery'
