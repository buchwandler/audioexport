"""Standalone verified audio export and workspace adapters."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

from .audiobook import AudiobookResult, AudiobookTrack, build_audiobook
from .audiobook_profile import AudiobookAudioOptions, AudiobookProfile, load_audiobook_profile
from .book import (
    BookExportContext,
    BookExportResult,
    ComposedChapter,
    export_book,
    resolve_book_export,
)
from .bundle import BundleExportBatchResult, BundleExportResult, export_bundle, export_bundle_all
from .bundle_inspection import BundleExportInspection, inspect_bundle_export
from .chapters import Chapter, load_chapters
from .document import (
    ComposedDocument,
    DocumentExportContext,
    DocumentExportResult,
    export_document,
    resolve_document_export,
)
from .errors import (
    AudioExportError,
    EncodingError,
    InvalidExportError,
    ToolNotFoundError,
    VerificationError,
)
from .fftools import doctor, probe
from .formats import FORMATS, normalize_bitrate
from .metadata import AudiobookMetadata
from .pipeline import ExportResult, encode, exclusive_export_lock, run_profile
from .preflight import preflight_profile
from .profile import ExportProfile, OutputSpec, ResolvedOutput, load_profile, resolve_output
from .variants import BundleVariantInfo, BundleVariantsResult, list_bundle_variants

try:
    __version__ = version("audioexport")
except PackageNotFoundError:
    __version__ = "0+uninstalled"

__all__ = [
    "FORMATS",
    "AudioExportError",
    "AudiobookAudioOptions",
    "AudiobookMetadata",
    "AudiobookProfile",
    "AudiobookResult",
    "AudiobookTrack",
    "BookExportContext",
    "BookExportResult",
    "BundleExportBatchResult",
    "BundleExportInspection",
    "BundleExportResult",
    "BundleVariantInfo",
    "BundleVariantsResult",
    "Chapter",
    "ComposedChapter",
    "ComposedDocument",
    "DocumentExportContext",
    "DocumentExportResult",
    "EncodingError",
    "ExportProfile",
    "ExportResult",
    "InvalidExportError",
    "OutputSpec",
    "ResolvedOutput",
    "ToolNotFoundError",
    "VerificationError",
    "__version__",
    "build_audiobook",
    "doctor",
    "encode",
    "exclusive_export_lock",
    "export_book",
    "export_bundle",
    "export_bundle_all",
    "export_document",
    "inspect_bundle_export",
    "list_bundle_variants",
    "load_audiobook_profile",
    "load_chapters",
    "load_profile",
    "normalize_bitrate",
    "preflight_profile",
    "probe",
    "resolve_book_export",
    "resolve_document_export",
    "resolve_output",
    "run_profile",
]
