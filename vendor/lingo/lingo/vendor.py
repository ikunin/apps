"""lingo as a pinned copy inside an app (`vendor/lingo/`), so the app's CI runs the checks without reaching the private
lingo repo. The copy holds committed files only, the App Store limits snapshot, VERSION and a manifest of digests; a copy
whose files no longer match the manifest refuses to run (a fix goes into lingo, then out again with `lingo vendor`)."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import yaml

from . import limits

ROOT = limits.ROOT
MANIFEST, LIMITS, VERSION = "MANIFEST.sha256", limits.SNAPSHOT, "VERSION"
PAYLOAD = ("bin/lingo", "lingo", "termbase", "apple", "styleguides")
SKIP = {".git", ".build", "DerivedData", "node_modules", "__pycache__"}
OLD_PATH = re.compile(r"""expanduser\(["']~/Projects/lingo|HOME/Projects/lingo""")
MAKE_CALL = "$${LINGO:-vendor/lingo/bin/lingo}"
SITE_TEXT = re.compile(r"site_text_\w+\.py$")
LANGUAGE_TABLE = re.compile(r"""^[A-Z][A-Z0-9_]* = \{\s*["']en["']\s*:""", re.M)
SITE_TEXT_WHY = "site text lingo does not check: add it to l10n/lingo.yml as a python-dict surface (see morsehero's)"
HOME = os.environ.get("LINGO_HOME", os.path.expanduser("~/Projects/lingo"))


class VendorError(Exception):
    pass


def _digest(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def write_manifest(root, files):
    with open(os.path.join(root, MANIFEST), "w", encoding="utf-8") as handle:
        handle.writelines(f"{_digest(os.path.join(root, name))}  {name}\n" for name in sorted(files))


def tampered(root):
    """Files of the copy in `root` that differ from its manifest; None when `root` is not a copy (lingo's checkout)."""
    path = os.path.join(root, MANIFEST)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as handle:
        entries = [line.rstrip("\n").split("  ", 1) for line in handle if line.strip()]
    return [name for digest, name in entries
            if not os.path.isfile(os.path.join(root, name)) or _digest(os.path.join(root, name)) != digest]


def _git(*args, cwd=ROOT):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def head(repo=ROOT):
    """The last commit that changed what a copy holds: a docs-only commit leaves every copy current."""
    return _git("log", "-1", "--format=%h", "--", *PAYLOAD, cwd=repo)


def copy(app):
    """Write lingo's committed files into `app`/vendor/lingo, replacing an earlier copy. Returns the commit."""
    if _git("status", "--porcelain", "--", *PAYLOAD):
        raise VendorError("lingo has uncommitted changes: commit them, an app copies only what lingo committed")
    target = os.path.join(os.path.abspath(app), "vendor", "lingo")
    if os.path.exists(target):
        if not os.path.exists(os.path.join(target, MANIFEST)):
            raise VendorError(f"{target} exists and is not a lingo copy: not replacing it")
        shutil.rmtree(target)
    files = [name for name in _git("ls-files", "--", *PAYLOAD).splitlines() if name.endswith((".py", ".yaml", ".md"))
             or name == "bin/lingo"]
    for name in files:
        os.makedirs(os.path.dirname(os.path.join(target, name)), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, name), os.path.join(target, name))
    table = limits.shared()
    with open(os.path.join(target, LIMITS), "w", encoding="utf-8") as handle:
        json.dump({"LIMITS": table.LIMITS, "LISTING_FIELDS": list(table.LISTING_FIELDS)}, handle, indent=1)
    commit = head()
    with open(os.path.join(target, VERSION), "w", encoding="utf-8") as handle:
        handle.write(f"{commit}\n")
    write_manifest(target, files + [LIMITS, VERSION])
    stray = deviations(app)
    if stray:
        raise VendorError(f"copied lingo {commit}, but {app} reaches lingo another way than every app does:\n" +
                          "\n".join(f"  {path}: {why}" for path, why in stray))
    return commit


def guard(root=ROOT):
    """None when lingo may run from `root`; else why not. A copy behind ~/Projects/lingo only warns (stderr)."""
    changed = tampered(root)
    if changed is None:
        return None
    if changed:
        return (f"{root} was edited ({', '.join(changed[:5])}): fix it in lingo, then `lingo vendor` the app again")
    try:
        with open(os.path.join(root, VERSION), encoding="utf-8") as handle:
            pinned = handle.read().strip()
        latest = head(HOME)
    except (OSError, subprocess.CalledProcessError):
        return None  # CI has no lingo checkout: the pin is the point
    if latest != pinned:
        print(f"lingo: this app's copy is at {pinned}, lingo is at {latest}: bump it (lingo-bump)", file=sys.stderr)
    return None


def lookup(text):
    """The `def lingo():` block of a shim's text, or None."""
    lines = text.splitlines()
    if "def lingo():" not in lines:
        return None
    start = lines.index("def lingo():")
    end = next((i for i in range(start + 1, len(lines)) if lines[i] and not lines[i][0].isspace()), len(lines))
    return "\n".join(lines[start:end]).rstrip()


def canonical():
    """The one lookup every app's shim carries (examples/shim.py)."""
    with open(os.path.join(ROOT, "examples", "shim.py"), encoding="utf-8") as handle:
        return lookup(handle.read())


def pinned_copy(folder):
    """Is `folder` a pinned copy of lingo (a vendor/lingo with its manifest), such as the one a kit pins for itself."""
    return (os.path.basename(folder) == "lingo" and os.path.basename(os.path.dirname(folder)) == "vendor"
            and os.path.exists(os.path.join(folder, MANIFEST)))


def deviations(app):
    """[(path, why)]: every place in `app` that reaches lingo other than the one way (canonical lookup, MAKE_CALL)."""
    found, wanted, copy_dir = [], canonical(), os.path.join(app, "vendor", "lingo")
    for folder, dirs, files in os.walk(app):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and os.path.join(folder, d) != copy_dir
                         and not pinned_copy(os.path.join(folder, d)))
        for name in sorted(files):
            if not (name.endswith(".py") or name == "Makefile"):
                continue
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
            where = os.path.relpath(path, app)
            if OLD_PATH.search(text):
                found.append((where, "reaches ~/Projects/lingo: use the app's vendor/lingo"))
            elif name == "Makefile" and any("bin/lingo" in line and MAKE_CALL not in line for line in text.splitlines()):
                found.append((where, f"calls lingo another way than {MAKE_CALL}"))
            elif name.endswith(".py") and ('"LINGO"' in text or lookup(text)) and lookup(text) != wanted:
                found.append((where, "reaches lingo without lingo()'s one lookup (examples/shim.py)"))
    return found + [(path, SITE_TEXT_WHY) for path in unchecked_site_text(app)]


def unchecked_site_text(app):
    """The appsite kit's text modules (appstore/make_site_translations.py, appstore/site_text_*.py) that the app's
    lingo.yml names in no surface: a site lingo never reads drifts from the terms."""
    config = os.path.join(app, "l10n", "lingo.yml")
    if not os.path.exists(config):
        return []
    with open(config, encoding="utf-8") as handle:
        surfaces = (yaml.safe_load(handle) or {}).get("surfaces") or {}
    declared = {os.path.normpath(spec.get("path", "")) for spec in surfaces.values() if isinstance(spec, dict)}
    folder = os.path.join(app, "appstore")
    names = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
    texts = [f"appstore/{n}" for n in names if n == "make_site_translations.py" or SITE_TEXT.match(n)]
    return [path for path in texts if os.path.normpath(path) not in declared and _holds_text(os.path.join(app, path))]


def _holds_text(path):
    """Whether a module defines a table keyed by language (`T = {"en": …`): a loader or a builder holds none."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        return LANGUAGE_TABLE.search(handle.read()) is not None
