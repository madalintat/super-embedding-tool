"""Main Textual application for Embedded Dev TUI."""

from pathlib import Path
from typing import Optional

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header

from ..backends.arduino_cli import ArduinoCLIBackend, ArduinoCLIError
from ..backends.rpi_compiler import RaspberryPiBackend, RaspberryPiError
from ..config.manager import ConfigManager
from ..config.schema import Config


class EmbeddedDevApp(App):
    """Main TUI application for embedded development."""

    CSS = """
    /* ═══════════════════════════════════════════════════════════
       CYBERPUNK SCI-FI THEME - Electric Blue Minimalist
       ═══════════════════════════════════════════════════════════ */

    /* Global */
    Screen {
        background: #0A0E27;
        overflow: hidden;
    }

    Header {
        dock: top;
        height: 3;
        background: #00D9FF 10%;
        color: #00D9FF;
        text-style: bold;
        padding: 1;
        border-bottom: heavy #00D9FF;
    }

    Footer {
        dock: bottom;
        height: 1;
        background: #0A0E27;
        color: #00D9FF;
        border-top: solid #00D9FF;
    }

    /* Notifications */
    .error {
        background: #FF2E63 20%;
        color: #FF2E63;
        padding: 1;
        border: heavy #FF2E63;
        text-style: bold;
    }

    .success {
        background: #00D9FF 20%;
        color: #00D9FF;
        padding: 1;
        border: heavy #00D9FF;
        text-style: bold;
    }

    .info {
        background: #B967FF 20%;
        color: #B967FF;
        padding: 1;
        border: heavy #B967FF;
    }

    /* Focus */
    Vertical:focus {
        border: tall #00D9FF;
    }

    /* Buttons - Minimalist */
    Button {
        width: auto;
        height: auto;
        min-width: 18;
        min-height: 3;
        border: tall #00D9FF;
        background: #1A1D2E;
        text-style: bold;
        padding: 0;
    }

    Button > .button--label {
        color: #00D9FF;
        text-align: center;
        width: 1fr;
        height: 1fr;
        content-align: center middle;
        padding: 1;
    }

    Button:hover {
        border: tall #00D9FF;
        background: #00D9FF 15%;
    }

    Button:hover > .button--label {
        color: #FFFFFF;
    }

    Button:focus {
        border: heavy #00D9FF;
        background: #00D9FF 25%;
    }

    Button:focus > .button--label {
        color: #FFFFFF;
    }

    /* Progress Bars - Electric */
    ProgressBar {
        background: #1A1D2E;
    }

    ProgressBar > .bar--bar {
        color: #00D9FF 40%;
    }

    ProgressBar > .bar--complete {
        color: #00D9FF;
    }

    ProgressBar > .bar--indeterminate {
        color: #00D9FF;
    }

    /* Input Fields */
    Input {
        background: #1A1D2E;
        border: tall #00D9FF 40%;
        color: #00D9FF;
    }

    Input:focus {
        border: tall #00D9FF;
        background: #0A0E27;
    }

    Input > .input--placeholder {
        color: #00D9FF 40%;
    }

    /* OptionList - Clean */
    OptionList {
        background: #1A1D2E;
        border: tall #00D9FF 40%;
    }

    OptionList:focus {
        border: heavy #00D9FF;
    }

    OptionList > .option-list--option {
        color: #00D9FF;
        padding: 0 2;
        height: auto;
    }

    OptionList > .option-list--option-highlighted {
        background: #00D9FF 30%;
        color: #FFFFFF;
        text-style: bold;
    }

    OptionList > .option-list--option-disabled {
        color: #00D9FF 50%;
    }

    /* RichLog - Terminal Style */
    RichLog {
        background: #0A0E27;
        border: tall #00D9FF 40%;
        color: #00D9FF;
    }

    RichLog:focus {
        border: tall #00D9FF;
    }

    /* Labels - Explicit and Visible */
    Label {
        color: #00D9FF;
        content-align: left top;
    }

    Static {
        color: #00D9FF;
    }

    /* Containers */
    Container {
        background: transparent;
        overflow: auto;
    }

    Vertical {
        overflow: auto;
    }

    Horizontal {
        overflow: auto;
    }
    """

    TITLE = "Embedded Dev TUI"
    SUB_TITLE = "Arduino | ESP32 | Raspberry Pi Development"

    BINDINGS = [
        Binding("q", "quit", "Quit", priority=True),
        Binding("d", "show_screen('device_selector')", "Devices", show=False),
        Binding("s", "show_screen('settings')", "Settings", show=False),
    ]

    def __init__(
        self,
        project_path: Optional[Path] = None,
        **kwargs,
    ):
        """Initialize the application.

        Args:
            project_path: Path to project directory. Defaults to current directory.
            **kwargs: Additional arguments passed to App.
        """
        super().__init__(**kwargs)

        self.project_path = Path(project_path) if project_path else Path.cwd()
        self.config_manager = ConfigManager(self.project_path)
        self.config: Optional[Config] = None

        # Backends
        self.arduino_backend: Optional[ArduinoCLIBackend] = None
        self.rpi_backend: Optional[RaspberryPiBackend] = None

    def compose(self) -> ComposeResult:
        """Compose the app layout."""
        yield Header()
        yield Footer()

    async def on_mount(self) -> None:
        """Initialize the application after mounting."""
        try:
            # Load configuration
            self.config = self.config_manager.load()

            # Initialize backends based on project type
            await self._initialize_backends()

            # Show dashboard as initial screen
            from .screens.dashboard import DashboardScreen

            await self.push_screen(DashboardScreen(self.config))

        except Exception as e:
            self.notify(f"Error initializing app: {e}", severity="error", timeout=10)

    async def _initialize_backends(self) -> None:
        """Initialize backend services based on project configuration."""
        try:
            # Always initialize Arduino CLI backend (works for arduino and esp32)
            if self.config.project.type in ["arduino", "esp32"]:
                self.arduino_backend = ArduinoCLIBackend()
        except ArduinoCLIError as e:
            self.notify(str(e), severity="error", timeout=10)

        # Initialize Raspberry Pi backend if enabled
        if (
            self.config.project.type == "raspberry_pi"
            and self.config.raspberry_pi
            and self.config.raspberry_pi.enabled
        ):
            try:
                self.rpi_backend = RaspberryPiBackend(self.config.raspberry_pi)
            except RaspberryPiError as e:
                self.notify(str(e), severity="error", timeout=10)

    def action_show_screen(self, screen_name: str) -> None:
        """Show a specific screen.

        Args:
            screen_name: Name of the screen to show.
        """
        # Lazy import to avoid circular dependencies
        if screen_name == "device_selector":
            from .screens.device_selector import DeviceSelectorScreen

            self.push_screen(DeviceSelectorScreen())
        elif screen_name == "settings":
            from .screens.settings import SettingsScreen

            self.push_screen(SettingsScreen(self.config))

    async def save_config(self) -> None:
        """Save the current configuration to file."""
        try:
            self.config_manager.save(self.config)
            self.notify("Configuration saved", severity="information")
        except Exception as e:
            self.notify(f"Failed to save configuration: {e}", severity="error")

    async def reload_config(self) -> None:
        """Reload configuration from file."""
        try:
            self.config = self.config_manager.load(create_if_missing=False)
            await self._initialize_backends()
            self.notify("Configuration reloaded", severity="information")
        except Exception as e:
            self.notify(f"Failed to reload configuration: {e}", severity="error")
