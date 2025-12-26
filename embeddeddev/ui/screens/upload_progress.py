"""Upload progress screen showing upload/deployment progress."""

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


class UploadProgressScreen(Screen):
    """Screen showing upload/deployment progress."""

    CSS = """
    UploadProgressScreen {
        overflow: hidden;
    }

    #main-container {
        width: 100%;
        height: 100%;
        layout: horizontal;
    }

    /* ═══ Left Panel - Upload Status ═══ */
    #progress-panel {
        width: 30%;
        height: 100%;
        padding: 1 2 1 1;
    }

    #upload-header {
        height: auto;
        background: #1A1D2E;
        border: tall #00D9FF;
        padding: 2;
        margin-bottom: 1;
    }

    #upload-header Label {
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
    """

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(self, config: Config):
        """Initialize upload progress screen.

        Args:
            config: Project configuration.
        """
        super().__init__()
        self.config = config
        self._worker: Worker = None

    def compose(self) -> ComposeResult:
        """Compose the upload progress layout."""
        with Horizontal(id="main-container"):
            # Left Panel - Upload Control
            with Vertical(id="progress-panel"):
                # Upload Header
                with Container(id="upload-header"):
                    if self.config.project.type in ["arduino", "esp32"]:
                        yield Label(f"╔═══ UPLOAD ═══╗")
                        yield Label(f"PORT  :: {self.config.target.port}")
                        yield Label(f"BOARD :: {self.config.target.board}")
                    elif self.config.project.type == "raspberry_pi" and self.config.raspberry_pi:
                        yield Label(f"╔═══ DEPLOY ═══╗")
                        yield Label(
                            f"TARGET :: {self.config.raspberry_pi.ssh.user}@"
                            f"{self.config.raspberry_pi.ssh.host}"
                        )

                # Progress Monitor
                with Container(id="progress-section"):
                    yield Label("╔═══ PROGRESS ═══╗")
                    yield ProgressBar(id="upload-progress", total=100, show_eta=False)
                    yield Static(">> Initializing transfer...", id="status-label")

                # Statistics
                with Container(id="stats-section"):
                    yield Label("╔═══ STATS ═══╗")
                    yield Label("TIME   :: 0.0s", id="upload-duration")
                    yield Label("STATUS :: ACTIVE", id="upload-status")
                    yield Label(" ")
                    yield Label("ESC :: ABORT")

            # Right Panel - Upload Terminal
            with Vertical(id="console-panel"):
                yield RichLog(id="console-output", highlight=True, markup=True)

    async def on_mount(self) -> None:
        """Start the upload process when screen is mounted."""
        self._worker = self.run_worker(self._upload(), exclusive=True)

    async def _upload(self) -> None:
        """Run the upload/deployment process."""
        console = self.query_one("#console-output", RichLog)
        progress_bar = self.query_one("#upload-progress", ProgressBar)
        status_label = self.query_one("#status-label", Static)

        console.write("Upload started...\n")

        def progress_callback(update: ProgressUpdate):
            """Handle progress updates."""
            progress_bar.update(progress=update.percent)
            status_label.update(update.message)
            if update.details:
                console.write(update.details)

        try:
            if self.config.project.type in ["arduino", "esp32"]:
                # Upload with Arduino CLI
                result = await self.app.arduino_backend.upload(
                    sketch_path=self.config.project.path,
                    fqbn=self.config.target.fqbn,
                    port=self.config.target.port,
                    verify=self.config.upload.verify,
                    verbose=self.config.upload.verbose,
                    progress_callback=progress_callback,
                )

                if result.success:
                    progress_bar.update(progress=100)
                    status_label.update("Upload complete!")
                    console.write(Text("\nUpload successful!", style="bold green"))
                    console.write(f"\nUpload time: {result.duration:.2f}s")

                    self.app.notify("Upload successful!", severity="information")

                else:
                    status_label.update("Upload failed")
                    console.write(Text("\nUpload failed!", style="bold red"))
                    if result.error_message:
                        console.write(f"\nError:\n{result.error_message}")

                    self.app.notify("Upload failed", severity="error")

            elif self.config.project.type == "raspberry_pi":
                if not self.app.rpi_backend:
                    console.write(Text("Raspberry Pi backend not configured", style="bold red"))
                    status_label.update("Configuration error")
                    return

                # Find the binary to deploy
                binary_path = (
                    Path(self.config.project.path) / "build" / self.config.project.name
                )

                if not binary_path.exists():
                    console.write(
                        Text(
                            f"Binary not found: {binary_path}\nPlease compile first.",
                            style="bold red",
                        )
                    )
                    status_label.update("Binary not found")
                    self.app.notify("Please compile the project first", severity="warning")
                    return

                result = await self.app.rpi_backend.deploy(
                    local_binary=binary_path,
                    progress_callback=progress_callback,
                )

                if result.success:
                    progress_bar.update(progress=100)
                    status_label.update("Deployment complete!")
                    console.write(Text("\nDeployment successful!", style="bold green"))
                    console.write(f"\nDeployment time: {result.duration:.2f}s")

                    self.app.notify("Deployment successful!", severity="information")

                    # Optionally execute
                    if self.config.raspberry_pi.auto_execute:
                        console.write("\nExecuting remote binary...")
                        returncode, stdout, stderr = await self.app.rpi_backend.execute_remote(
                            binary_path.name
                        )

                        if returncode == 0:
                            console.write(Text("Execution successful!", style="bold green"))
                            if stdout:
                                console.write(f"\nOutput:\n{stdout}")
                        else:
                            console.write(Text("Execution failed!", style="bold red"))
                            if stderr:
                                console.write(f"\nError:\n{stderr}")

                else:
                    status_label.update("Deployment failed")
                    console.write(Text("\nDeployment failed!", style="bold red"))
                    if result.error_message:
                        console.write(f"\nError:\n{result.error_message}")

                    self.app.notify("Deployment failed", severity="error")

        except Exception as e:
            console.write(Text(f"\nUnexpected error: {e}", style="bold red"))
            status_label.update("Error")
            self.app.notify(f"Upload error: {e}", severity="error")

    def action_cancel(self) -> None:
        """Cancel the upload process."""
        if self._worker and self._worker.state == WorkerState.RUNNING:
            self._worker.cancel()
            self.app.notify("Upload cancelled", severity="warning")

        self.app.pop_screen()
