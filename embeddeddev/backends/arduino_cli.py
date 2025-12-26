"""Arduino CLI backend for compiling and uploading to Arduino and ESP32 devices."""

import asyncio
import json
import re
import shutil
import time
from pathlib import Path
from typing import Callable, Optional

from ..models.build import CompileResult, UploadResult, ProgressUpdate
from ..models.device import BoardInfo
from ..utils.process import run_command


class ArduinoCLIError(Exception):
    """Arduino CLI operation error."""

    pass


class ArduinoCLIBackend:
    """Wrapper for Arduino CLI operations."""

    def __init__(self):
        """Initialize Arduino CLI backend."""
        self._validate_arduino_cli()

    def _validate_arduino_cli(self) -> None:
        """Check if arduino-cli is installed and accessible."""
        if not shutil.which("arduino-cli"):
            raise ArduinoCLIError(
                "arduino-cli not found. Please install it:\n"
                "  macOS: brew install arduino-cli\n"
                "  Linux: curl -fsSL https://raw.githubusercontent.com/arduino/"
                "arduino-cli/master/install.sh | sh"
            )

    async def detect_boards(self) -> list[BoardInfo]:
        """Detect connected Arduino/ESP32 boards.

        Returns:
            List of detected BoardInfo objects.
        """
        cmd = ["arduino-cli", "board", "list", "--format", "json"]

        try:
            returncode, stdout, stderr = await run_command(cmd)

            if returncode != 0:
                raise ArduinoCLIError(f"Failed to detect boards: {stderr}")

            data = json.loads(stdout)
            boards = []

            # Parse detected boards
            for item in data.get("detected_ports", []):
                port = item.get("port", {})
                matching_boards = item.get("matching_boards", [])

                board_name = None
                fqbn = None
                core = None

                if matching_boards:
                    board_info = matching_boards[0]
                    board_name = board_info.get("name")
                    fqbn = board_info.get("fqbn")

                boards.append(
                    BoardInfo(
                        port=port.get("address", ""),
                        protocol=port.get("protocol", "serial"),
                        board_name=board_name,
                        fqbn=fqbn,
                        core=core,
                    )
                )

            return boards

        except json.JSONDecodeError as e:
            raise ArduinoCLIError(f"Failed to parse board list JSON: {e}") from e

    async def compile(
        self,
        sketch_path: str | Path,
        fqbn: str,
        verbose: bool = False,
        warnings: str = "default",
        progress_callback: Optional[Callable[[ProgressUpdate], None]] = None,
    ) -> CompileResult:
        """Compile an Arduino sketch.

        Args:
            sketch_path: Path to sketch directory or .ino file.
            fqbn: Fully Qualified Board Name.
            verbose: Enable verbose compilation output.
            warnings: Warning level (none, default, more, all).
            progress_callback: Optional callback for progress updates.

        Returns:
            CompileResult with compilation status and details.
        """
        sketch_path = Path(sketch_path)
        start_time = time.time()

        cmd = ["arduino-cli", "compile", "--fqbn", fqbn]

        if verbose:
            cmd.append("-v")

        if warnings != "default":
            cmd.extend(["--warnings", warnings])

        cmd.append(str(sketch_path))

        stdout_lines = []

        def line_callback(line: str):
            """Process output lines for progress tracking."""
            stdout_lines.append(line)
            if progress_callback:
                progress = self._parse_compile_progress(line, len(stdout_lines))
                if progress:
                    progress_callback(progress)

        try:
            returncode, stdout, stderr = await run_command(
                cmd, progress_callback=line_callback
            )

            duration = time.time() - start_time
            success = returncode == 0

            # Parse memory usage from output
            memory_usage = self._parse_memory_usage(stdout + stderr)

            # Find binary path
            binary_path = None
            if success:
                binary_path = self._find_binary(sketch_path)

            return CompileResult(
                success=success,
                stdout=stdout,
                stderr=stderr,
                binary_path=binary_path,
                memory_usage=memory_usage,
                duration=duration,
                error_message=stderr if not success else None,
            )

        except Exception as e:
            return CompileResult(
                success=False,
                error_message=str(e),
                duration=time.time() - start_time,
            )

    async def upload(
        self,
        sketch_path: str | Path,
        fqbn: str,
        port: str,
        verify: bool = True,
        verbose: bool = False,
        progress_callback: Optional[Callable[[ProgressUpdate], None]] = None,
    ) -> UploadResult:
        """Upload compiled sketch to device.

        Args:
            sketch_path: Path to sketch directory or .ino file.
            fqbn: Fully Qualified Board Name.
            port: Serial port (e.g., /dev/ttyACM0).
            verify: Verify upload after writing.
            verbose: Enable verbose upload output.
            progress_callback: Optional callback for progress updates.

        Returns:
            UploadResult with upload status and details.
        """
        start_time = time.time()

        cmd = [
            "arduino-cli",
            "upload",
            "-p",
            port,
            "--fqbn",
            fqbn,
        ]

        if verify:
            cmd.append("-t")

        if verbose:
            cmd.append("-v")

        cmd.append(str(sketch_path))

        def line_callback(line: str):
            """Process output lines for progress tracking."""
            if progress_callback:
                progress = self._parse_upload_progress(line)
                if progress:
                    progress_callback(progress)

        try:
            returncode, stdout, stderr = await run_command(
                cmd, progress_callback=line_callback
            )

            duration = time.time() - start_time
            success = returncode == 0

            return UploadResult(
                success=success,
                stdout=stdout,
                stderr=stderr,
                duration=duration,
                error_message=stderr if not success else None,
            )

        except Exception as e:
            return UploadResult(
                success=False,
                error_message=str(e),
                duration=time.time() - start_time,
            )

    def _parse_compile_progress(self, line: str, line_count: int) -> Optional[ProgressUpdate]:
        """Parse compilation output line for progress information.

        Args:
            line: Output line to parse.
            line_count: Current line number.

        Returns:
            ProgressUpdate if progress can be determined, None otherwise.
        """
        # Simple heuristic-based progress tracking
        if "Compiling sketch" in line or "sketch.ino" in line:
            return ProgressUpdate(
                stage="compiling",
                percent=25.0,
                message="Compiling sketch...",
                details=line,
            )
        elif "Compiling libraries" in line or "libraries" in line.lower():
            return ProgressUpdate(
                stage="compiling",
                percent=50.0,
                message="Compiling libraries...",
                details=line,
            )
        elif "Compiling core" in line or "core.a" in line:
            return ProgressUpdate(
                stage="compiling",
                percent=75.0,
                message="Compiling core...",
                details=line,
            )
        elif "Linking" in line or "linking" in line.lower():
            return ProgressUpdate(
                stage="linking",
                percent=90.0,
                message="Linking...",
                details=line,
            )
        elif "Sketch uses" in line or "Global variables" in line:
            return ProgressUpdate(
                stage="complete",
                percent=100.0,
                message="Compilation complete",
                details=line,
            )

        return None

    def _parse_upload_progress(self, line: str) -> Optional[ProgressUpdate]:
        """Parse upload output line for progress information.

        Args:
            line: Output line to parse.

        Returns:
            ProgressUpdate if progress can be determined, None otherwise.
        """
        if "Writing" in line or "writing" in line.lower():
            return ProgressUpdate(
                stage="uploading",
                percent=50.0,
                message="Writing to device...",
                details=line,
            )
        elif "Reading" in line or "Verifying" in line:
            return ProgressUpdate(
                stage="verifying",
                percent=80.0,
                message="Verifying upload...",
                details=line,
            )
        elif "done" in line.lower() or "success" in line.lower():
            return ProgressUpdate(
                stage="complete",
                percent=100.0,
                message="Upload complete",
                details=line,
            )

        return None

    def _parse_memory_usage(self, output: str) -> Optional[dict[str, int]]:
        """Parse memory usage from compilation output.

        Args:
            output: Compilation output to parse.

        Returns:
            Dictionary with memory usage information or None.
        """
        memory = {}

        # Example: "Sketch uses 1234 bytes (3%) of program storage space."
        program_match = re.search(
            r"Sketch uses (\d+) bytes \((\d+)%\) of program storage", output
        )
        if program_match:
            memory["program_bytes"] = int(program_match.group(1))
            memory["program_percent"] = int(program_match.group(2))

        # Example: "Global variables use 45 bytes (2%) of dynamic memory"
        dynamic_match = re.search(
            r"Global variables use (\d+) bytes \((\d+)%\) of dynamic memory", output
        )
        if dynamic_match:
            memory["dynamic_bytes"] = int(dynamic_match.group(1))
            memory["dynamic_percent"] = int(dynamic_match.group(2))

        return memory if memory else None

    def _find_binary(self, sketch_path: Path) -> Optional[Path]:
        """Find compiled binary file.

        Args:
            sketch_path: Path to sketch directory.

        Returns:
            Path to binary file or None if not found.
        """
        # Look for .hex or .bin files in build directory
        if sketch_path.is_file():
            sketch_path = sketch_path.parent

        build_dir = sketch_path / "build"
        if build_dir.exists():
            # Look for hex or bin files
            for ext in ["*.hex", "*.bin", "*.elf"]:
                binaries = list(build_dir.rglob(ext))
                if binaries:
                    return binaries[0]

        return None

    async def install_core(self, platform: str) -> bool:
        """Install a core platform.

        Args:
            platform: Platform identifier (e.g., "esp32:esp32").

        Returns:
            True if successful, False otherwise.
        """
        cmd = ["arduino-cli", "core", "install", platform]

        try:
            returncode, stdout, stderr = await run_command(cmd)
            return returncode == 0
        except Exception:
            return False

    async def install_library(self, library: str) -> bool:
        """Install a library.

        Args:
            library: Library name or identifier.

        Returns:
            True if successful, False otherwise.
        """
        cmd = ["arduino-cli", "lib", "install", library]

        try:
            returncode, stdout, stderr = await run_command(cmd)
            return returncode == 0
        except Exception:
            return False
