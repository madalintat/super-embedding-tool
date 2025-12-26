"""Async subprocess utilities."""

import asyncio
from typing import Callable, Optional, Tuple


async def run_command(
    cmd: list[str],
    progress_callback: Optional[Callable[[str], None]] = None,
    cwd: Optional[str] = None,
) -> Tuple[int, str, str]:
    """Run a command asynchronously and stream output.

    Args:
        cmd: Command and arguments as a list.
        progress_callback: Optional callback for each line of output.
        cwd: Working directory for the command.

    Returns:
        Tuple of (return_code, stdout, stderr).
    """
    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=cwd,
    )

    stdout_lines = []
    stderr_lines = []

    async def read_stream(stream, lines_list, is_stderr=False):
        """Read from a stream and collect lines."""
        while True:
            line = await stream.readline()
            if not line:
                break
            decoded = line.decode("utf-8").rstrip()
            lines_list.append(decoded)
            if progress_callback and not is_stderr:
                progress_callback(decoded)

    # Read stdout and stderr concurrently
    await asyncio.gather(
        read_stream(process.stdout, stdout_lines),
        read_stream(process.stderr, stderr_lines, is_stderr=True),
    )

    await process.wait()

    return process.returncode, "\n".join(stdout_lines), "\n".join(stderr_lines)
