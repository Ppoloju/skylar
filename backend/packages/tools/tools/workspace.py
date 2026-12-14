r"""Phase 9.2: the one folder file tools may touch, and the names they never may.

A tool that can read a file can read `~/.ssh/id_rsa` if the model asks for it, so
the workspace is enforced in one place instead of in each tool. Two rules, both
checked before the permission gate looks at the call:

- A path must stay inside the workspace. Absolute paths, drive letters, `..` and
  symlinks that point out are refused after the path is resolved, so
  `notes/../../secret.txt` and a link to the parent folder both fail. A backslash
  is read as a separator on every host, because Windows treats it as one: on
  Linux, reading `..\secret.txt` as a single filename would let a Windows-style
  spelling through the guard that the same text cannot use on Windows. Three more
  spellings are refused by name, before anything is opened: a network share
  (`\\server\share\file`), a name holding a variable (`%USERPROFILE%\x`), which
  is a different folder on every host and is not one the workspace checked, and
  an 8.3 short name (`PROGRA~1`, `USERDA~1`), which is a second spelling of a
  folder the sensitive-name list would otherwise miss.
- A sensitive name is refused even when a person would approve the call: keys,
  certificates, `.env` files, SSH and GPG folders, browser profiles. ADR-016 took
  the idea from OpenJarvis's `is_sensitive_file()`. A read that could return a
  secret is not a read an approval should be able to unlock, because the model
  then repeats the secret into its answer.

The refusal is `PermissionDenied`, not `ToolError`: nothing ran and nothing
failed, the call was not allowed.
"""

from __future__ import annotations

import contextlib
import re
from pathlib import Path, PurePosixPath, PureWindowsPath

from core.errors import PermissionDenied, ValidationError

__all__ = [
    "DEFAULT_DENY_DIRS",
    "DEFAULT_DENY_NAMES",
    "DEFAULT_DENY_SUFFIXES",
    "Workspace",
    "is_sensitive_path",
]

# Files whose contents are a credential or a private key.
DEFAULT_DENY_SUFFIXES: tuple[str, ...] = (
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".kdbx",
    ".keystore",
    ".jks",
    ".ppk",
)

# Names that are a secret on their own, wherever they sit.
DEFAULT_DENY_NAMES: frozenset[str] = frozenset(
    {
        ".env",
        ".netrc",
        ".pgpass",
        "credentials",
        "credentials.json",
        "id_dsa",
        "id_ecdsa",
        "id_ed25519",
        "id_rsa",
        # Browser profiles: cookies and saved logins are credentials too.
        "cookies",
        "cookies.sqlite",
        "key3.db",
        "key4.db",
        "local state",
        "login data",
        "logins.json",
        "places.sqlite",
        "signons.sqlite",
    }
)

# Folders that hold nothing but credentials or a browser's private store.
DEFAULT_DENY_DIRS: frozenset[str] = frozenset(
    {
        ".aws",
        ".azure",
        ".gnupg",
        ".mozilla",
        ".pki",
        ".ssh",
        "user data",
    }
)


def is_sensitive_path(relative: str) -> str:
    """Why this path may never be read or written, or `""` when it is ordinary.

    Matching is per path part and case-insensitive, because Windows treats
    `.ENV` and `.env` as the same file and a policy that disagreed would be a
    way around the policy. A `.env.example` is refused too: it is the same
    pattern, and an exception there is one more thing to get wrong.
    """
    parts = [
        part
        for part in PurePosixPath(relative.replace("\\", "/")).parts
        if part not in ("", ".", "/")
    ]
    for part in parts:
        name = part.casefold()
        if name in DEFAULT_DENY_DIRS or name in DEFAULT_DENY_NAMES:
            return f"{part!r} is on the sensitive-file list"
        if name.startswith(".env"):
            return f"{part!r} looks like an environment file"
        if name.endswith(DEFAULT_DENY_SUFFIXES):
            return f"{part!r} is a key or certificate file"
    return ""


# A variable the host would expand: `%USERPROFILE%`, `%TEMP%`, `%(name)s`.
_VARIABLE = re.compile(r"%[A-Za-z_][A-Za-z0-9_().-]*%")
# An 8.3 short name: the folder's real name with `~` and a number after it.
_SHORT_NAME = re.compile(r"~[0-9]")


def _is_absolute(value: str) -> bool:
    """A path that names its own root, on either platform's spelling.

    Windows drive-relative paths (`C:notes.txt`) are refused as well: they read
    from wherever that drive's current folder happens to be, which is not the
    workspace.
    """
    return (
        PureWindowsPath(value).drive != ""
        or value.startswith(("/", "\\"))
        or PurePosixPath(value).is_absolute()
    )


class Workspace:
    """A folder tools may read and write, and the rules that keep them inside it."""

    def __init__(self, root: Path | str) -> None:
        if not str(root).strip():
            raise ValidationError("a workspace needs a folder")
        self._root = Path(root).expanduser()

    @property
    def root(self) -> Path:
        return self._root

    def resolve(self, relative: str) -> Path:
        """The path inside the workspace that `relative` names, or a refusal.

        Resolution happens before the comparison, so `..` and a symlink pointing
        out of the folder both end up outside the root and are refused.
        """
        if not isinstance(relative, str) or not relative.strip():
            raise ValidationError("a path is required")
        raw = relative.strip()
        if "\x00" in raw:
            raise ValidationError("a path cannot contain a null byte")
        # One spelling of a path on every host: a backslash separates parts even where
        # the file system would not, so a path cannot mean an escape on Windows and an
        # ordinary file name on Linux. Forward slashes work on both.
        raw = raw.replace("\\", "/")
        if raw.startswith("//"):
            raise PermissionDenied(
                f"file tools stay inside the workspace: {raw!r} is a network share"
            )
        if _is_absolute(raw):
            raise PermissionDenied(f"file tools stay inside the workspace: {raw!r} is absolute")
        for part in raw.split("/"):
            if _VARIABLE.search(part):
                raise PermissionDenied(
                    f"{raw!r} names a variable ({part!r}); a variable is a different "
                    "folder on each host, and not one the workspace checked"
                )
            if _SHORT_NAME.search(part):
                raise PermissionDenied(f"{raw!r} uses the short name {part!r}; write the full name")
        root = self._root.resolve()
        target = (root / raw).resolve()
        if target != root and not target.is_relative_to(root):
            raise PermissionDenied(f"{raw!r} leaves the workspace")
        return target

    def check(self, relative: str) -> Path:
        """A path that is inside the workspace and not sensitive, or a refusal.

        Both the requested name and the resolved one are checked: `./notes/.env`
        is caught by the first, and a link named `notes.txt` that resolves to
        `id_rsa` by the second.
        """
        target = self.resolve(relative)
        root = self._root.resolve()
        resolved = target.relative_to(root).as_posix() if target != root else "."
        reason = is_sensitive_path(relative) or is_sensitive_path(resolved)
        if reason:
            raise PermissionDenied(f"refusing {relative!r}: {reason}")
        return target

    def label(self, path: Path) -> str:
        """How a path is written back to a model: relative to the workspace."""
        with contextlib.suppress(ValueError):
            return path.relative_to(self._root.resolve()).as_posix()
        return path.name
