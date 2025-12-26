"""Raspberry Pi cross-compilation and deployment backend."""

import re
import shutil
import time
from pathlib import Path
from typing import Callable, Optional

from ..config.schema import RaspberryPiConfig
from ..models.build import CompileResult, UploadResult, ProgressUpdate
from ..utils.process import run_command


class RaspberryPiError(Exception):
    """Raspberry Pi operation error."""

    pass


class RaspberryPiBackend:
    """Backend for cross-compiling and deploying to Raspberry Pi."""

    def __init__(self, config: RaspberryPiConfig):
        """Initialize Raspberry Pi backend.

        Args:
            config: Raspberry Pi configuration.
        """
        self.config = config
        self._validate_toolchain()

    def _validate_toolchain(self) -> None:
        """Validate that required cross-compilation tools are installed."""
        required_tools = [
            self.config.compiler.executable,
            "rsync",
            "ssh",
        ]

        missing = []
        for tool in required_tools:
            # Extract just the binary name (remove path if present)
            tool_name = tool.split("/")[-1]
            if not shutil.which(tool_name):
                missing.append(tool)

        if missing:
            raise RaspberryPiError(
                f"Required tools not found: {', '.join(missing)}\n\n"
                f"Installation instructions:\n"
                f"  macOS: brew install arm-linux-gnueabihf-binutils\n"
                f"  Linux: sudo apt-get install gcc-arm-linux-gnueabihf "
                f"g++-arm-linux-gnueabihf"
            )

    async def cross_compile(
        self,
        source_files: list[Path],
        output_binary: Path,
        progress_callback: Optional[Callable[[ProgressUpdate], None]] = None,
    ) -> CompileResult:
        """Cross-compile C/C++ source files for Raspberry Pi.

        Args:
            source_files: List of source files to compile.
            output_binary: Output binary path.
            progress_callback: Optional callback for progress updates.

        Returns:
            CompileResult with compilation status.
        """
        start_time = time.time()

        # Build compiler command
        cmd = [self.config.compiler.executable]

        # Add source files
        cmd.extend([str(f) for f in source_files])

        # Add output flag
        cmd.extend(["-o", str(output_binary)])

        # Add compiler flags
        if self.config.compiler.flags:
            cmd.extend(self.config.compiler.flags.split())

        # Add include directories
        for inc_dir in self.config.compiler.include_dirs:
            cmd.append(f"-I{inc_dir}")

        # Add library directories
        for lib_dir in self.config.compiler.lib_dirs:
            cmd.append(f"-L{lib_dir}")

        # Add libraries
        for lib in self.config.compiler.libs:
            cmd.append(f"-l{lib}")

        if progress_callback:
            progress_callback(
                ProgressUpdate(
                    stage="compiling",
                    percent=10.0,
                    message="Cross-compiling for Raspberry Pi...",
                    details=" ".join(cmd),
                )
            )

        try:
            returncode, stdout, stderr = await run_command(cmd)

            duration = time.time() - start_time
            success = returncode == 0

            if progress_callback:
                if success:
                    progress_callback(
                        ProgressUpdate(
                            stage="complete",
                            percent=100.0,
                            message="Compilation complete",
                            details=f"Binary: {output_binary}",
                        )
                    )

            return CompileResult(
                success=success,
                stdout=stdout,
                stderr=stderr,
                binary_path=output_binary if success else None,
                duration=duration,
                error_message=stderr if not success else None,
            )

        except Exception as e:
            return CompileResult(
                success=False,
                error_message=str(e),
                duration=time.time() - start_time,
            )

    async def deploy(
        self,
        local_binary: Path,
        progress_callback: Optional[Callable[[ProgressUpdate], None]] = None,
    ) -> UploadResult:
        """Deploy binary to Raspberry Pi via rsync.

        Args:
            local_binary: Path to local binary file.
            progress_callback: Optional callback for progress updates.

        Returns:
            UploadResult with deployment status.
        """
        start_time = time.time()

        # Validate SSH connection first
        if not await self._validate_ssh():
            return UploadResult(
                success=False,
                error_message=(
                    f"Cannot connect to {self.config.ssh.user}@{self.config.ssh.host}\n"
                    f"Please ensure:\n"
                    f"1. Raspberry Pi is powered on and connected\n"
                    f"2. SSH is enabled\n"
                    f"3. SSH keys are set up: ssh-copy-id "
                    f"{self.config.ssh.user}@{self.config.ssh.host}"
                ),
                duration=time.time() - start_time,
            )

        # Create remote directory
        mkdir_cmd = [
            "ssh",
            f"{self.config.ssh.user}@{self.config.ssh.host}",
            f"mkdir -p {self.config.remote.project_path}",
        ]

        if progress_callback:
            progress_callback(
                ProgressUpdate(
                    stage="preparing",
                    percent=10.0,
                    message="Creating remote directory...",
                    details=self.config.remote.project_path,
                )
            )

        returncode, stdout, stderr = await run_command(mkdir_cmd)
        if returncode != 0:
            return UploadResult(
                success=False,
                stderr=stderr,
                error_message=f"Failed to create remote directory: {stderr}",
                duration=time.time() - start_time,
            )

        # Transfer binary with rsync
        remote_dest = (
            f"{self.config.ssh.user}@{self.config.ssh.host}:"
            f"{self.config.remote.project_path}/"
        )

        rsync_cmd = ["rsync", "-avz", "--progress", str(local_binary), remote_dest]

        if progress_callback:
            progress_callback(
                ProgressUpdate(
                    stage="uploading",
                    percent=30.0,
                    message="Transferring binary...",
                    details=f"{local_binary.name} -> {remote_dest}",
                )
            )

        def rsync_callback(line: str):
            """Parse rsync progress."""
            if progress_callback:
                percent_match = re.search(r"(\d+)%", line)
                if percent_match:
                    percent = int(percent_match.group(1))
                    # Scale rsync progress (0-100) to our range (30-80)
                    scaled_percent = 30 + (percent * 0.5)
                    progress_callback(
                        ProgressUpdate(
                            stage="uploading",
                            percent=scaled_percent,
                            message="Transferring binary...",
                            details=line,
                        )
                    )

        returncode, stdout, stderr = await run_command(rsync_cmd, progress_callback=rsync_callback)

        if returncode != 0:
            return UploadResult(
                success=False,
                stdout=stdout,
                stderr=stderr,
                error_message=f"Failed to transfer binary: {stderr}",
                duration=time.time() - start_time,
            )

        # Set executable permissions
        chmod_cmd = [
            "ssh",
            f"{self.config.ssh.user}@{self.config.ssh.host}",
            f"chmod +x {self.config.remote.project_path}/{local_binary.name}",
        ]

        if progress_callback:
            progress_callback(
                ProgressUpdate(
                    stage="finalizing",
                    percent=90.0,
                    message="Setting permissions...",
                    details="chmod +x",
                )
            )

        returncode, stdout, stderr = await run_command(chmod_cmd)

        success = returncode == 0
        duration = time.time() - start_time

        if progress_callback and success:
            progress_callback(
                ProgressUpdate(
                    stage="complete",
                    percent=100.0,
                    message="Deployment complete",
                    details=f"{local_binary.name} deployed to {remote_dest}",
                )
            )

        return UploadResult(
            success=success,
            stdout=stdout,
            stderr=stderr,
            duration=duration,
            error_message=stderr if not success else None,
        )

    async def execute_remote(
        self,
        binary_name: str,
        args: list[str] = None,
    ) -> tuple[int, str, str]:
        """Execute binary on Raspberry Pi.

        Args:
            binary_name: Name of the binary to execute.
            args: Optional command-line arguments.

        Returns:
            Tuple of (return_code, stdout, stderr).
        """
        if args is None:
            args = []

        cmd = [
            "ssh",
            f"{self.config.ssh.user}@{self.config.ssh.host}",
            f"{self.config.remote.project_path}/{binary_name}",
            *args,
        ]

        return await run_command(cmd)

    async def _validate_ssh(self) -> bool:
        """Validate SSH connection to Raspberry Pi.

        Returns:
            True if connection successful, False otherwise.
        """
        cmd = [
            "ssh",
            "-o",
            "BatchMode=yes",
            "-o",
            "ConnectTimeout=5",
            f"{self.config.ssh.user}@{self.config.ssh.host}",
            "echo test",
        ]

        try:
            returncode, stdout, stderr = await run_command(cmd)
            return returncode == 0
        except Exception:
            return False
