"""Build result data models."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class CompileResult:
    """Result of a compilation operation."""

    success: bool
    stdout: str = ""
    stderr: str = ""
    binary_path: Optional[Path] = None
    memory_usage: Optional[dict[str, int]] = None
    duration: float = 0.0
    error_message: Optional[str] = None


@dataclass
class UploadResult:
    """Result of an upload operation."""

    success: bool
    stdout: str = ""
    stderr: str = ""
    duration: float = 0.0
    error_message: Optional[str] = None


@dataclass
class CompilerError:
    """Parsed compiler error information."""

    file: str
    line: int
    column: int
    message: str
    type: str = "error"  # "error", "warning", "note"


@dataclass
class ProgressUpdate:
    """Progress update during build/upload."""

    stage: str  # "compiling", "linking", "uploading", etc.
    percent: float  # 0-100
    message: str
    details: str = ""
