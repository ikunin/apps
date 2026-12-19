"""Google Play listing in fastlane supply's layout: `fastlane/metadata/android/<locale>/title.txt`,
`short_description.txt`, `full_description.txt` and `changelogs/<versionCode|default>.txt` (release notes).
Graphics (`images/`) and video are not text and are left alone.

Play names its folders with its own locale codes (de-DE, ja-JP, el-GR, uk). A folder `supply init` downloaded is
read by the language its code stands for; a language with no folder yet is written to Play's code for it. A
folder for a Portuguese, Spanish or English the project does not have (pt-PT, es-419, en-GB) is not read unless
lingo.yml's `files:` maps a language to it.
Key: the file's path in the locale folder without `.txt` (`title`, `changelogs/1001`).
"""
import glob
import os

from .base import Adapter, Unit
from .store import read_text, write_text

#: Play's store-listing code for each language lingo knows (Play Console › Store presence › translations).
PLAY_LOCALES = {
    "en": "en-US", "de": "de-DE", "fr": "fr-FR", "es": "es-ES", "it": "it-IT", "pt-BR": "pt-BR",
    "ja": "ja-JP", "ko": "ko-KR", "el": "el-GR", "ru": "ru-RU", "uk": "uk",
    "fr-CA": "fr-CA", "en-GB": "en-GB", "en-AU": "en-AU", "en-CA": "en-CA",
}

#: File (without .txt) → the limits table's field. Release notes share one field, whatever the version.
FIELDS = {"title": "play_title", "short_description": "play_short_description",
          "full_description": "play_full_description"}
RELEASE_NOTES = "play_release_notes"


class PlayMetadataAdapter(Adapter):
    kind = "play-metadata"

    def _folders(self):
        """{language: its folder name}: `files:` first, then Play's code for each language."""
        return {**PLAY_LOCALES, **self.spec.get("files", {})}

    def units(self):
        found = []
        for language, locale in self._folders().items():
            folder = self.path(os.path.join(self.spec["path"], locale))
            if not os.path.isdir(folder):
                continue
            for name, field in FIELDS.items():
                path = os.path.join(folder, f"{name}.txt")
                if os.path.exists(path):
                    found.append(Unit(self.name, name, language, read_text(path), field=field))
            for path in sorted(glob.glob(os.path.join(folder, "changelogs", "*.txt"))):
                key = "changelogs/" + os.path.splitext(os.path.basename(path))[0]
                found.append(Unit(self.name, key, language, read_text(path), field=RELEASE_NOTES))
        return found

    def write(self, language, updates):
        folder = self.path(os.path.join(self.spec["path"], self._folders().get(language, language)))
        for (key, _form), text in updates.items():
            write_text(os.path.join(folder, f"{key}.txt"), text)
