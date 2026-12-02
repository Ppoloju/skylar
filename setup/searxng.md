# Can SearXNG run on this laptop without Docker?

**Yes.** Tested on this machine on 2 December 2026: SearXNG started natively on
Windows with Python 3.12.13 and no Docker, no WSL, no administrator rights, and
answered `GET /search?q=searxng&format=json` with **HTTP 200 and 22,680 bytes of
real results**. It costs about 106 MB of disk (26 MB source, 80 MB virtualenv)
and roughly ten minutes to set up once.

The catch is that Windows is **not a supported platform** for SearXNG. The
project says so directly: *"we do not really support MS Windows natively … our
main focus is on Linux/Unix"*. What follows is the three things that break, why,
and the patches that make it work. Every one of them was reproduced here.

## The three Windows blockers

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | `git clone` fails with `error: invalid path 'utils/templates/etc/nginx/default.apps-available/searxng.conf:socket'` and leaves an empty folder | Four deployment templates have a `:` in the filename. Windows cannot create a file with `:` in its name, and Git refuses the whole checkout | Do not clone. Download the source ZIP and extract it while skipping names containing `:` |
| 2 | `ModuleNotFoundError: No module named 'pwd'` at startup | `searx/valkeydb.py` imports `pwd` at the top of the module. `pwd` is Unix-only and is used only inside the "cannot connect to Valkey" error path | Put a six-line `pwd.py` stub on `PYTHONPATH`. The real function is never called when Valkey is disabled |
| 3 | The JSON API answers `403` | `search.formats` lists only `html` by default | Add `json` to `search.formats` in `settings.yml` |

Two smaller things that show up in the log but do not stop it: the
`openstreetmap` engine refuses to register without `general.contact_url`, the
`torch` engine fails to load, and bot detection warns about a missing
`X-Forwarded-For` header. All three are harmless for a loopback-only instance.

Also worth knowing: **`pip install searxng` is not the upstream application.**
It installs an unrelated package that has no `searx` module in it. SearXNG is
installed from source.

## The recipe that worked

Run from a folder outside the repository, for example `%TEMP%\searxng`.

```bash
# 1. Source, extracted without the four colon-named templates
curl -fsSL -o searxng.zip https://codeload.github.com/searxng/searxng/zip/refs/heads/master

python - <<'PY'
import zipfile
with zipfile.ZipFile("searxng.zip") as z:
    for info in z.infolist():
        if ":" not in info.filename and not info.filename.endswith("/"):
            z.extract(info, "pkg")
PY

# 2. A virtualenv with the pinned dependencies. No uWSGI, no setproctitle,
#    no compiler: every requirement has a Windows wheel.
uv venv --python 3.12 .venv
VIRTUAL_ENV="$PWD/.venv" uv pip install -r pkg/searxng-master/requirements.txt

# 3. The pwd stub
mkdir -p stub
cat > stub/pwd.py <<'PY'
class _Pw:
    pw_name = "skylar"
    pw_uid = 1000

def getpwuid(uid):
    return _Pw()
PY
```

Then write `settings-local.yml` from the shipped `searx/settings.yml`, changing
exactly these values:

```yaml
server:
  bind_address: "127.0.0.1"
  port: 8888
  secret_key: "any long random string"   # not the shipped ultrasecretkey
search:
  formats:
    - html
    - json
valkey:
  url: false                              # no Valkey or Redis needed
```

Start it:

```bash
cd pkg/searxng-master
PYTHONPATH="C:/path/to/stub;C:/path/to/pkg/searxng-master" \
SEARXNG_SETTINGS_PATH="C:/path/to/pkg/searxng-master/settings-local.yml" \
  ../.venv/Scripts/python.exe searx/webapp.py
```

and query it:

```bash
curl "http://127.0.0.1:8888/search?q=searxng&format=json"
```

The response is the shape Phase 8 needs: `{"query": …, "results": [{"title",
"url", "content", "engine", "publishedDate", …}], "number_of_results": …}`.
`content` is the snippet, which is what gets fenced as `UntrustedText` before it
can reach a prompt.

## What this means for Phase 8

- **8.1 is realistic as written.** SearXNG stays the default `SearchProvider` on
  this laptop, and no Docker is required. The recipe above is now
  `backend/scripts/searxng.py start|stop|status`, which installs into
  `backend/data/searxng/` (git-ignored) and applies all three fixes itself, so
  none of the commands above have to be typed by hand again.
- **Treat the patches as project code, not a workflow.** They are three small
  compatibility shims. Put them in a script with a comment naming the upstream
  files they work around, and re-check them after every SearXNG upgrade, because
  an upstream change can break any of them.
- **Keep it loopback-only.** `bind_address: 127.0.0.1` and no limiter is fine for
  one user on one machine. Never expose this instance to a network.
- **Licence.** SearXNG is AGPL-3.0-or-later. Calling it over HTTP from SKYLAR's
  MIT code does not combine the two, but distributing a bundle that contains
  SearXNG source does carry the AGPL. The same rule already applies to Piper
  (ADR-013).
- **Fallback still matters.** A self-hosted metasearch instance gets rate-limited
  or CAPTCHA'd by upstream engines. DuckDuckGo stays the documented fallback, and
  every search result must survive a provider returning nothing.

The alternative, WSL 2 Ubuntu, is already installed on this machine and would run
SearXNG unpatched. It is not needed: the native route above works, and it keeps
one fewer runtime in the daily loop.
