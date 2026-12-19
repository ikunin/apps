"""Registry of surface formats: `adapter:` in lingo.yml names one of these."""
from .base import Adapter, Unit  # noqa: F401
from .store import CaptionsJsonAdapter, FastlaneMetadataAdapter, IapJsonAdapter
from .jsmodule import JsModuleAdapter
from .folderjson import FolderJsonAdapter
from .keyedjson import KeyedJsonAdapter
from .mdfolder import MarkdownFolderAdapter
from .play import PlayMetadataAdapter
from .pydict import PythonDictAdapter
from .strings import StringsAdapter
from .xcstrings import XcstringsAdapter

ADAPTERS = {cls.kind: cls for cls in (XcstringsAdapter, FastlaneMetadataAdapter, IapJsonAdapter,
                                      CaptionsJsonAdapter, StringsAdapter,
                                      PythonDictAdapter, JsModuleAdapter, KeyedJsonAdapter,
                                      FolderJsonAdapter, MarkdownFolderAdapter, PlayMetadataAdapter)}
