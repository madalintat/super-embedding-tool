"""Dashboard screen - main interface for the application."""

from pathlib import Path

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Label, Static, OptionList
from textual.widgets.option_list import Option

from ...config.schema import Config


class ProjectInfo(Static):
    """Widget displaying current project information."""

    def __init__(self, config: Config, **kwargs):
        """Initialize project info widget.

        Args:
            config: Project configuration.
            **kwargs: Additional arguments passed to Static.
        """
        super().__init__(**kwargs)
        self.config = config

    def compose(self) -> ComposeResult:
        """Compose the project info display."""
        yield Label(f"[b]Project:[/b] {self.config.project.name}")
        yield Label(f"[b]Type:[/b] {self.config.project.type.upper()}")

        if self.config.project.type in ["arduino", "esp32"]:
            yield Label(f"[b]Board:[/b] {self.config.target.board or 'Not configured'}")
            yield Label(f"[b]FQBN:[/b] {self.config.target.fqbn or 'Not configured'}")
            yield Label(f"[b]Port:[/b] {self.config.target.port or 'Not configured'}")
        elif self.config.project.type == "raspberry_pi" and self.config.raspberry_pi:
            yield Label(
                f"[b]Target:[/b] {self.config.raspberry_pi.ssh.user}@"
                f"{self.config.raspberry_pi.ssh.host}"
            )
            yield Label(f"[b]Remote Path:[/b] {self.config.raspberry_pi.remote.project_path}")


class DashboardScreen(Screen):
    """Main dashboard screen."""

    CSS = """
    DashboardScreen {
        overflow: hidden;
    }

    #main-layout {
        width: 100%;
        height: 100%;
        layout: horizontal;
    }

    /* ═══ Left Panel - Project Info ═══ */
    #left-panel {
        width: 35%;
        height: 100%;
        padding: 1 2 1 1;
    }

    #project-info-container {
        height: auto;
        background: #1A1D2E;
        border: tall #00D9FF;
        padding: 2;
        margin-bottom: 1;
    }

    #project-info-container Label {
        color: #00D9FF;
        margin: 0 0 1 0;
    }

    .section-header {
        color: #00D9FF;
        text-style: bold;
    }

    .info-label {
        color: #00D9FF;
    }

    .info-value {
        color: #FFFFFF;
        text-style: bold;
    }

    #stats-container {
        height: auto;
        background: #1A1D2E;
        border: tall #00D9FF 60%;
        padding: 2;
        margin-bottom: 1;
    }

    #stats-container Label {
        color: #00D9FF;
    }

    #activity-log {
        height: 1fr;
        background: #0A0E27;
        border: tall #00D9FF 40%;
        padding: 1;
        color: #00D9FF;
    }

    /* ═══ Right Panel - Command Menu ═══ */
    #right-panel {
        width: 65%;
        height: 100%;
        padding: 1 1 1 2;
    }

    #command-header {
        height: auto;
        background: #1A1D2E;
        border: tall #00D9FF;
        padding: 2;
        margin-bottom: 1;
    }

    #command-header Label {
        color: #00D9FF;
        text-style: bold;
    }

    #command-menu {
        height: 8;
        background: #0A0E27;
        border: tall #00D9FF;
    }

    #command-menu:focus {
        border: heavy #00D9FF;
    }

    OptionList#command-menu > .option-list--option {
        height: 1;
        min-height: 1;
        max-height: 1;
        padding: 0 3;
        color: #00D9FF;
        background: #0A0E27;
    }

    OptionList#command-menu > .option-list--option-highlighted {
        background: #00D9FF 20%;
        color: #FFFFFF;
        text-style: bold;
        border-left: thick #00D9FF;
    }

    #command-header {
        margin-bottom: 1;
    }

    #command-header Label {
        color: #00D9FF;
        margin: 0;
    }

    #menu-spacer {
        height: 1fr;
        background: transparent;
    }

    /* Activity Log */
    .log-entry {
        color: #00D9FF;
    }

    .log-entry-success {
        color: #00D9FF;
        text-style: bold;
    }

    .log-entry-error {
        color: #FF2E63;
        text-style: bold;
    }

    .log-entry-info {
        color: #B967FF;
    }
    """

    BINDINGS = [
        Binding("c", "compile", "Compile"),
        Binding("u", "upload", "Upload"),
        Binding("b", "build_and_upload", "Build & Upload"),
        Binding("d", "select_device", "Select Device"),
        Binding("s", "settings", "Settings"),
        Binding("escape", "app.pop_screen", "Back"),
    ]

    def __init__(self, config: Config):
        """Initialize dashboard screen.

        Args:
            config: Project configuration.
        """
        super().__init__()
        self.config = config

    def on_mount(self) -> None:
        """Focus the command menu when screen is mounted."""
        self.query_one("#command-menu", OptionList).focus()

    def compose(self) -> ComposeResult:
        """Compose the dashboard layout."""
        with Horizontal(id="main-layout"):
            # Left Panel - System Status
            with Vertical(id="left-panel"):
                # Project Information
                with Container(id="project-info-container"):
                    yield Label("╔═══ PROJECT ═══╗", classes="section-header")
                    yield ProjectInfo(self.config)

                # System Stats
                with Container(id="stats-container"):
                    yield Label("╔═══ STATUS ═══╗")
                    yield Label("SYSTEM   :: READY")
                    yield Label("UPTIME   :: 0m")
                    yield Label("BUILDS   :: 0")

                # Activity Terminal
                with Vertical(id="activity-log"):
                    yield Label("╔═══ TERMINAL ═══╗")
                    yield Static(">> Awaiting command...", classes="log-entry")

            # Right Panel - Command Menu
            with Vertical(id="right-panel"):
                with Container(id="command-header"):
                    yield Label("╔═══ COMMANDS ═══╗")
                    yield Label("↑↓ Navigate  •  ENTER Select  •  Q Quit")

                yield OptionList(
                    Option(">> COMPILE             [C]", id="compile"),
                    Option(">> UPLOAD              [U]", id="upload"),
                    Option(">> BUILD + UPLOAD      [B]", id="build-upload"),
                    Option(">> SELECT DEVICE       [D]", id="device"),
                    Option(">> SETTINGS            [S]", id="settings"),
                    Option(">> EXIT                [Q]", id="quit"),
                    id="command-menu"
                )

                # Spacer
                yield Container(id="menu-spacer")

    async def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        """Handle menu selection.

        Args:
            event: Option selection event.
        """
        option_id = event.option_id

        if option_id == "compile":
            await self.action_compile()
        elif option_id == "upload":
            await self.action_upload()
        elif option_id == "build-upload":
            await self.action_build_and_upload()
        elif option_id == "device":
            self.action_select_device()
        elif option_id == "settings":
            self.action_settings()
        elif option_id == "quit":
            self.app.exit()

    async def action_compile(self) -> None:
        """Start compilation process."""
        from .build_progress import BuildProgressScreen

        # Validate configuration
        if self.config.project.type in ["arduino", "esp32"]:
            if not self.config.target.fqbn:
                self.app.notify("Please configure target board (FQBN)", severity="warning")
                return

        await self.app.push_screen(BuildProgressScreen(self.config))

    async def action_upload(self) -> None:
        """Start upload process."""
        from .upload_progress import UploadProgressScreen

        # Validate configuration
        if self.config.project.type in ["arduino", "esp32"]:
            if not self.config.target.port:
                self.app.notify("Please select a device port", severity="warning")
                return
            if not self.config.target.fqbn:
                self.app.notify("Please configure target board (FQBN)", severity="warning")
                return

        await self.app.push_screen(UploadProgressScreen(self.config))

    async def action_build_and_upload(self) -> None:
        """Build and upload in sequence."""
        # First compile
        await self.action_compile()
        # Upload will be triggered after successful compilation
        # (handled in BuildProgressScreen)

    def action_select_device(self) -> None:
        """Show device selection screen."""
        from .device_selector import DeviceSelectorScreen

        self.app.push_screen(DeviceSelectorScreen())

    def action_settings(self) -> None:
        """Show settings screen."""
        from .settings import SettingsScreen

        self.app.push_screen(SettingsScreen(self.config))
