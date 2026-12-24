# Windows PowerShell 5.1+. Keep ASCII for Windows' legacy script encoding.
param([switch]$Resume)
$ErrorActionPreference = 'Stop'

function Find-Ubuntu2([string[]]$Rows) {
    foreach ($name in 'Ubuntu-24.04','Ubuntu','Ubuntu-22.04') {
        foreach ($row in $Rows) {
            if ($row.Replace([string][char]0,'') -match ('^\s*\*?\s*' + [regex]::Escape($name) + '\s+.+\s+2\s*$')) {
                return $name
            }
        }
    }
}

function Register-Continuation {
    if ($Resume) { throw 'WSL still requires a restart. Check Windows Update and virtualization.' }
    $folder = Join-Path $env:LOCALAPPDATA 'SDLC-Setup'
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
    $copy = Join-Path $folder 'install-wsl.ps1'
    Copy-Item -LiteralPath $PSCommandPath -Destination $copy -Force
    $key = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce'
    if (!(Test-Path $key)) { New-Item -Path $key | Out-Null }
    $command = '"{0}\System32\WindowsPowerShell\v1.0\powershell.exe" -NoExit -NoProfile -ExecutionPolicy Bypass -File "{1}" -Resume' -f $env:SystemRoot,$copy
    if ($command.Length -gt 260) { throw 'RunOnce path too long. Restart and rerun the original command.' }
    New-ItemProperty -Path $key -Name SDLCSetup39 -Value $command -PropertyType String -Force | Out-Null
    Write-Host 'Hay Restart Windows va dang nhap lai cung tai khoan de tiep tuc tu dong.'
}

Write-Host '[1/7] WSL2 + Ubuntu'
if (!$Resume) {
    $me = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
    if (!$me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'Mo Windows PowerShell bang Run as administrator.'
    }
    $restart = $false
    foreach ($feature in 'Microsoft-Windows-Subsystem-Linux','VirtualMachinePlatform') {
        $state = (Get-WindowsOptionalFeature -Online -FeatureName $feature).State
        if ($state -eq 'EnablePending') { $restart = $true }
        elseif ($state -ne 'Enabled') {
            Enable-WindowsOptionalFeature -Online -FeatureName $feature -All -NoRestart | Out-Null
            $restart = $true
        }
    }
    if ($restart) { Register-Continuation; return }
}
$wsl = Join-Path $env:SystemRoot 'System32\wsl.exe'
& $wsl --update
if ($LASTEXITCODE -ne 0) {
    & $wsl --update --web-download
    if ($LASTEXITCODE -ne 0) { throw 'Update WSL using Windows PowerShell as administrator, then retry.' }
}
$rows = @(& $wsl --list --verbose)
$distro = Find-Ubuntu2 $rows
if (!$distro) {
    if (($rows -join ' ').Replace([string][char]0,'') -match 'Ubuntu-24\.04\s+.+?\s+1\b') {
        throw 'Ubuntu-24.04 is WSL1. Back it up and convert it to WSL2 before retrying.'
    }
    & $wsl --set-default-version 2
    if ($LASTEXITCODE -ne 0) { throw 'Cannot enable WSL2. Check hardware virtualization.' }
    & $wsl --install -d Ubuntu-24.04 --no-launch
    if ($LASTEXITCODE -eq 3010) { Register-Continuation; return }
    if ($LASTEXITCODE -ne 0) { throw 'Ubuntu installation failed.' }
    Write-Host 'Tao ten nguoi dung Ubuntu va mat khau khi duoc hoi.'
    & $wsl -d Ubuntu-24.04 --exec /usr/bin/true
    if ($LASTEXITCODE -ne 0) { throw 'Open Ubuntu-24.04 to finish creating your Linux user, then retry.' }
    $distro = Find-Ubuntu2 @(& $wsl --list --verbose)
    if (!$distro) { throw 'Ubuntu WSL2 not detected after installation.' }
}

$linuxSetup = @'
set -Eeuo pipefail
trap 'echo "Failed at step $step (line $LINENO)." >&2' ERR
fail() { echo "$*" >&2; exit 1; }
step=2
cd "$HOME"
echo '[2/7] Ubuntu dependencies'
(( EUID != 0 )) || fail 'Set a non-root default Ubuntu user with sudo first.'
sudo apt-get update
sudo apt-get install -y git curl wget unzip jq python3 python3-pip python3-venv build-essential ca-certificates
python3 -c 'import sys; sys.exit(sys.version_info < (3,10))' || fail 'Use Ubuntu with Python >= 3.10.'
mkdir -p ~/tools ~/projects ~/.venvs ~/.local/bin
install -d -m 700 ~/.config/sdlc-local ~/.local/state/sdlc-ai
export PATH="$HOME/.local/bin:$PATH"
step=3
echo '[3/7] Codex CLI'
if ! command -v codex >/dev/null || [[ $(command -v codex) == /mnt/* ]]; then
    tmp=$(mktemp)
    trap 'rm -f "$tmp"' EXIT
    curl -fsSL https://chatgpt.com/codex/install.sh -o "$tmp"
    CODEX_INSTALL_DIR="$HOME/.local/bin" sh "$tmp"
    hash -r
fi
codex --version
if ! codex login status; then
    codex login || codex login --device-auth
fi
auth=$(codex login status 2>&1) || fail 'Codex login required.'
[[ $auth == *ChatGPT* ]] || echo 'Existing login preserved. ChatGPT usage limits may be unavailable.'
step=4
echo '[4/7] SDLC v44.47.0'
repo="$HOME/tools/Software_Development_Life_Cycle1"
url=https://github.com/vinhle2112v-jpg/Software_Development_Life_Cycle1.git
rev=1c0397d7e7a4f34e46a02f545946d79ad9f44252
if [[ ! -e $repo ]]; then
    git clone --no-checkout "$url" "$repo"
    git -C "$repo" checkout --detach "$rev"
fi
cd "$repo"
[[ $(git rev-parse --show-toplevel) == "$PWD" && $(git remote get-url origin) == "$url" ]] || fail 'Existing folder has a different origin.'
# Only advance the clean, detached checkout created by the previous installer.
if ! git cat-file -e "$rev^{commit}" 2>/dev/null; then
    git fetch --no-tags origin "$rev"
fi
if [[ $(git rev-parse HEAD) == db87a02b1537e1fc8e27cfd5b55c4275b5afe610 || $(git rev-parse HEAD) == 12020a92305e08da9a70a47c48a5160c0f14bd6a || $(git rev-parse HEAD) == 654169afdf4159f3e62b31b288e06e0bab73b835 ]] && ! git symbolic-ref -q HEAD >/dev/null; then
    [[ -z $(git status --porcelain) ]] || fail 'Local changes in prior version. Back up before upgrading.'
    git checkout --detach --no-overwrite-ignore "$rev"
fi
paths=(dist reports/SHA256SUMS .agents/plugins plugins/codex examples/supervisor)
git diff --quiet "$rev" -- "${paths[@]}" || fail 'Existing SDLC files differ from v44. No reset performed.'
[[ -z $(git ls-files --others --exclude-standard -- "${paths[@]}") ]] || fail 'Unexpected extra SDLC files. Inspect the checkout before retrying.'
sha256sum -c reports/SHA256SUMS
step=5
echo '[5/7] CLI + doctor'
venv="$HOME/.venvs/sdlc44"
if [[ ! -e $venv ]]; then python3 -m venv "$venv"; fi
[[ -f $venv/pyvenv.cfg ]] || fail 'Invalid sdlc44 virtual environment.'
"$venv/bin/python" -m pip install --no-index --no-deps dist/sdlc_framework_local-44.47.0-py3-none-any.whl
"$venv/bin/python" -m pip install PyYAML jsonschema
export PATH="$venv/bin:$PATH"
[[ $(sdlc version) == 44.47.0 ]] || fail 'Unexpected CLI version.'
sdlc doctor | jq -e '{health,skills,modules,conversation_bindings,advisory_bindings,context_maps,skill_contract} | select(.health=="OK" and .skills==121 and .modules==30 and .conversation_bindings==121 and .advisory_bindings==121 and .context_maps==121 and .skill_contract=="2.0")'
line='export PATH="$HOME/.venvs/sdlc44/bin:$HOME/.local/bin:$PATH"'
grep -Fxq "$line" ~/.bashrc 2>/dev/null || printf '\n%s\n' "$line" >> ~/.bashrc
step=6
echo '[6/7] Codex plugin'
markets=$(codex plugin marketplace list)
source_path=$(awk '$1=="sdlc-local" {sub(/^sdlc-local[[:space:]]+/,""); print}' <<< "$markets")
if [[ -z $source_path ]]; then
    codex plugin marketplace add "$repo"
elif [[ $source_path != "$repo" ]]; then
    fail 'sdlc-local already points to a different folder.'
fi
plugin=sdlc-framework@sdlc-local
ready() { codex plugin list -m sdlc-local | grep -E '^sdlc-framework@sdlc-local[[:space:]]+installed, enabled[[:space:]]+44\.47\.0([[:space:]]|$)'; }
if ! ready; then
    codex plugin add "$plugin"
    ready || fail 'Check Codex plugin version and enablement.'
fi
step=7
echo '[7/7] Quota (read only)'
quota=$(timeout 45s python3 -B examples/supervisor/codex_adapter.py --quota) || quota='{"status":"UNKNOWN"}'
echo "$quota"
case $(jq -r .status <<< "$quota") in
    AVAILABLE) ;;
    LIMITED) echo 'Usage limit reached. Wait for reset.' ;;
    *) echo 'Quota unknown. Check /status in Codex.' ;;
esac
# Install the worker independently of the pinned v44 working tree.
worker="$rev"
if ! git cat-file -e "$worker^{commit}" 2>/dev/null; then
    git fetch --no-tags origin "$worker"
fi
(
    stage=$(mktemp -d)
    trap 'rm -rf "$stage"' EXIT
    git archive "$worker" automation examples/supervisor/codex_adapter.py | tar -x -C "$stage"
    bash "$stage/automation/install.sh"
)
echo 'Optional memory: run sdlc memory enable inside an onboarded project and review /hooks in Codex.'
echo 'Ubuntu setup complete. No project selected.'
'@
# Preserve the terminal for sudo and login. Avoid CRLF and Windows path mapping.
$payload = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($linuxSetup.Replace([string][char]13,'')))
Write-Host "Ubuntu WSL2: $distro"
& $wsl -d $distro --exec /bin/bash -c "exec /bin/bash <(echo $payload | base64 -d)"
if ($LASTEXITCODE -ne 0) { throw "Ubuntu setup failed ($LASTEXITCODE). Correct the error and rerun." }

# Each tick exits immediately unless the owner approved a due job.
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$name = "SDLC-Codex-$($identity.User.Value)-$distro"
$principal = New-ScheduledTaskPrincipal -UserId $identity.Name -LogonType Interactive -RunLevel Limited
$arguments = '-d ' + $distro + ' --cd ~ --exec /bin/bash -c "exec ~/.local/bin/sdlc-code tick"'
$action = New-ScheduledTaskAction -Execute $wsl -Argument $arguments
$login = New-ScheduledTaskTrigger -AtLogOn -User $identity.Name
$timer = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(5) -RepetitionInterval (New-TimeSpan -Minutes 5)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 45)
Register-ScheduledTask -TaskName $name -Action $action -Trigger @($login,$timer) -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $name
Write-Host "Setup complete. Scheduled task: $name. Open Ubuntu and run sdlc-code status."
