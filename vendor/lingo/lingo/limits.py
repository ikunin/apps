"""App Store field limits, read from the appstore-audit skill's `shared.py` (LIMITS, LISTING_FIELDS): one table,
never copied. The file is imported by path at runtime; `LINGO_LIMITS_FILE` points elsewhere. A copy of lingo in an
app (`lingo vendor`) carries a snapshot of the table taken from that file, because CI has no appstore-pilot."""
import functools
import importlib.util
import json
import os
import types

DEFAULT = "~/Projects/appstore-pilot/skills/appstore-audit/shared.py"
SNAPSHOT = "limits.json"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class LimitsUnavailable(Exception):
    pass


@functools.lru_cache(maxsize=None)
def _shared(path):
    if not os.path.exists(path):
        raise LimitsUnavailable(f"App Store field limits live in {path}, which is absent: check out appstore-pilot "
                                f"there or set LINGO_LIMITS_FILE to its skills/appstore-audit/shared.py")
    spec = importlib.util.spec_from_file_location("lingo_appstore_shared", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as error:  # a broken shared.py must say where it broke, not crash the gate
        raise LimitsUnavailable(f"{path} failed to import: {error}") from error
    if not hasattr(module, "LIMITS") or not hasattr(module, "LISTING_FIELDS"):
        raise LimitsUnavailable(f"{path} defines no LIMITS / LISTING_FIELDS")
    return module


def load(root, path):
    """The snapshot in `root` when lingo runs as an app's copy, else the pilot's shared.py at `path`."""
    snapshot = os.path.join(root, SNAPSHOT)
    if os.path.exists(snapshot):
        with open(snapshot, encoding="utf-8") as handle:
            return types.SimpleNamespace(**json.load(handle))
    return _shared(os.path.expanduser(path))


def shared():
    if "LINGO_LIMITS_FILE" in os.environ:
        return _shared(os.path.expanduser(os.environ["LINGO_LIMITS_FILE"]))
    return load(ROOT, DEFAULT)


def listing_fields():
    return tuple(shared().LISTING_FIELDS)


def limits(overrides=None):
    """{field: max characters}: the App Store's, then the project's `limits:` from lingo.yml on top."""
    table = dict(shared().LIMITS)
    table.update(overrides or {})
    return table
