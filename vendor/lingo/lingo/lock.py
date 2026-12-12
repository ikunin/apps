"""Staleness: `l10n/lingo.lock.json` keeps, per surface/key/language, the hash of the source text a translation was
accepted against. A source that changed since is a translation that is stale."""
import hashlib
import json
import os


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def unit_id(key, form=None):
    return key if form is None else f"{key}#{form}"


def load(path):
    if not path or not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as handle:
        return json.load(handle).get("units", {})


def save(path, lock):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"version": 1, "units": lock}, handle, ensure_ascii=False, indent=1, sort_keys=True)
        handle.write("\n")


def accepted_hash(lock, surface, key, language, form=None):
    return lock.get(surface, {}).get(unit_id(key, form), {}).get(language)


def stale(lock, surface, key, language, source, form=None):
    """True when the translation was accepted against a different source; None when the lock has no record."""
    recorded = accepted_hash(lock, surface, key, language, form)
    return None if recorded is None else recorded != digest(source)


def accept(lock, surface, key, language, source, form=None):
    """Record that the translation now matches `source` (returns the lock, changed in place)."""
    lock.setdefault(surface, {}).setdefault(unit_id(key, form), {})[language] = digest(source)
    return lock
