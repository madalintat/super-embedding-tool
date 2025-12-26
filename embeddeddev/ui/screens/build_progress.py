"""Build progress screen showing compilation progress."""

from pathlib import Path

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Label, ProgressBar, RichLog, Static
from textual.worker import Worker, WorkerState

from ...config.schema import Config
from ...models.build import ProgressUpdate


class BuildProgressScreen(Screen):
    """Screen showing build/compilation progress."""

    CSS = """
    BuildProgressScreen {
        overflow: hidden;
    }

    #main-container {
        width: 100%;
        height: 100%;
        layout: horizontal;
    }

    /* ═══ Left Panel - Build Status ═══ */
    #progress-panel {
        width: 30%;
        height: 100%;
        padding: 1 2 1 1;
    }

    #build-header {
        height: auto;
        background: #1A1D2E;
        border: tall #00D9FF;
        padding: 2;
        margin-bottom: 1;
    }

    #build-header Label {
        color: #00D9FF;
        text-style: bold;
    }

    #progress-section {
        height: auto;
        background: #1A1D2E;
        border: tall #00D9FF 80%;
        padding: 2;
        margin-bottom: 1;
    }

    #progress-section Label {
        color: #00D9FF;
    }

    ProgressBar {
        height: 2;
        margin: 1 0;
    }

    #status-label {
        color: #00D9FF;
        text-style: bold;
        text-align: center;
        padding: 1;
    }

    #stats-section {
        height: 1fr;
        background: #0A0E27;
        border: tall #00D9FF 60%;
        padding: 2;
    }

    #stats-section Label {
        padding: 0 0 1 0;
        color: #00D9FF;
    }

    /* ═══ Right Panel - Terminal Output ═══ */
    #console-panel {
        width: 70%;
        height: 100%;
        padding: 1 1 1 2;
    }

    #console-output {
        height: 100%;
        background: #0A0E27;
        border: tall #00D9FF;
        padding: 1;
    }

    .success-message {
        color: #00D9FF;
        text-style: bold;
    }

    .error-message {
        color: #FF2E63;
        text-style: bold;
    }

    .warning-message {
        color: #B967FF;
    }
    """

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(self, config: Config):
        """Initialize build progress screen.

        Args:
            config: Project configuration.
        """
        super().__init__()
        self.config = config
        self._worker: Worker = None

    def compose(self) -> ComposeResult:
        """Compose the build progress layout."""
        with Horizontal(id="main-container"):
            # Left Panel - Build Control
            with Vertical(id="progress-panel"):
                # Build Header
                with Container(id="build-header"):
                    yield Label(f"╔═══ BUILD ═══╗")
                    yield Label(f"TARGET :: {self.config.project.name}")
                    if self.config.project.type in ["arduino", "esp32"]:
                        yield Label(f"BOARD  :: {self.config.target.fqbn}")

                # Progress Monitor
                with Container(id="progress-section"):
                    yield Label("╔═══ PROGRESS ═══╗")
                    yield ProgressBar(id="build-progress", total=100, show_eta=False)
                    yield Static(">> Initializing...", id="status-label")

                # Statistics
                with Container(id="stats-section"):
                    yield Label("╔═══ STATS ═══╗")
                    yield Label("TIME   :: 0.0s", id="build-duration")
                    yield Label("MEMORY :: N/A", id="memory-usage")
                    yield Label(" ")
                    yield Label("ESC :: ABORT")

            # Right Panel - Build Terminal
            with Vertical(id="console-panel"):
                yield RichLog(id="console-output", highlight=True, markup=True)

    async def on_mount(self) -> None:
        """Start the build process when screen is mounted."""
        # Start compilation in background
        self._worker = self.run_worker(self._compile(), exclusive=True)

    async def _compile(self) -> None:
        """Run the compilation process."""
        console = self.query_one("#console-output", RichLog)
        progress_bar = self.query_one("#build-progress", ProgressBar)
        status_label = self.query_one("#status-label", Static)

        console.write("Build started...\n")

        def progress_callback(update: ProgressUpdate):
            """Handle progress updates."""
            # Update progress bar
            progress_bar.update(progress=update.percent)

            # Update status label
            status_label.update(update.message)

            # Write to console
            if update.details:
                console.write(update.details)

        try:
            if self.config.project.type in ["arduino", "esp32"]:
                # Compile with Arduino CLI
                result = await self.app.arduino_backend.compile(
                    sketch_path=self.config.project.path,
                    fqbn=self.config.target.fqbn,
                    verbose=self.config.build.verbose,
                    warnings=self.config.build.warnings,
                    progress_callback=progress_callback,
                )

                if result.success:
                    progress_bar.update(progress=100)
                    status_label.update("Compilation complete!")
                    console.write(Text("\nCompilation successful!", style="bold green"))

                    # Show memory usage if available
                    if result.memory_usage:
                        console.write(f"\nMemory usage:")
                        if "program_bytes" in result.memory_usage:
                            console.write(
                                f"  Program: {result.memory_usage['program_bytes']} bytes "
                                f"({result.memory_usage['program_percent']}%)"
                            )
                        if "dynamic_bytes" in result.memory_usage:
                            console.write(
                                f"  Dynamic: {result.memory_usage['dynamic_bytes']} bytes "
                                f"({result.memory_usage['dynamic_percent']}%)"
                            )

                    console.write(f"\nBuild time: {result.duration:.2f}s")

                    self.app.notify("Compilation successful!", severity="information")

                else:
                    status_label.update("Compilation failed")
                    console.write(Text("\nCompilation failed!", style="bold red"))
                    if result.error_message:
                        console.write(f"\nError:\n{result.error_message}")

                    self.app.notify("Compilation failed", severity="error")

            elif self.config.project.type == "raspberry_pi":
                if not self.app.rpi_backend:
                    console.write(Text("Raspberry Pi backend not configured", style="bold red"))
                    status_label.update("Configuration error")
                    return

                # Find source files
                source_files = list(Path(self.config.project.path).glob("*.cpp"))
                source_files.extend(list(Path(self.config.project.path).glob("*.c")))

                if not source_files:
                    console.write(Text("No source files found", style="bold red"))
                    status_label.update("No source files")
                    return

                output_binary = Path(self.config.project.path) / "build" / self.config.project.name

                # Ensure build directory exists
                output_binary.parent.mkdir(parents=True, exist_ok=True)

                result = await self.app.rpi_backend.cross_compile(
                    source_files=source_files,
                    output_binary=output_binary,
                    progress_callback=progress_callback,
                )

                if result.success:
                    progress_bar.update(progress=100)
                    status_label.update("Cross-compilation complete!")
                    console.write(Text("\nCross-compilation successful!", style="bold green"))
                    console.write(f"\nBinary: {result.binary_path}")
                    console.write(f"\nBuild time: {result.duration:.2f}s")

                    self.app.notify("Cross-compilation successful!", severity="information")

                else:
                    status_label.update("Cross-compilation failed")
                    console.write(Text("\nCross-compilation failed!", style="bold red"))
                    if result.error_message:
                        console.write(f"\nError:\n{result.error_message}")

                    self.app.notify("Cross-compilation failed", severity="error")

        except Exception as e:
            console.write(Text(f"\nUnexpected error: {e}", style="bold red"))
            status_label.update("Error")
            self.app.notify(f"Build error: {e}", severity="error")

    def action_cancel(self) -> None:
        """Cancel the build process."""
        if self._worker and self._worker.state == WorkerState.RUNNING:
            self._worker.cancel()
            self.app.notify("Build cancelled", severity="warning")

        self.app.pop_screen()
