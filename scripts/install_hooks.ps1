# Point Git at the repository hooks in .githooks/ and check the identity is set.
# Run once after cloning:  powershell -File scripts/install_hooks.ps1

git config core.hooksPath .githooks
if (-not (git config user.name)) { Write-Error "git user.name is not set"; exit 1 }
if (-not (git config user.email)) { Write-Error "git user.email is not set"; exit 1 }
Write-Output "hooks path set to .githooks"
