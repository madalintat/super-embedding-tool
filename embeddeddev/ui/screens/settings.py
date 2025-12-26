"""Settings screen for editing project configuration."""

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Vertical
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Select

from ...config.schema import Config


class SettingsScreen(Screen):
    """Screen for editing project settings."""

    CSS = """
    SettingsScreen {
        align: center middle;
    }

    #settings-container {
        width: 80;
        height: auto;
        background: $panel;
        border: tall $primary;
        padding: 2;
    }

    .setting-group {
        margin-bottom: 2;
        padding: 1;
        background: $surface;
        border: tall $accent;
    }

    .setting-row {
        height: auto;
        margin-bottom: 1;
    }

    Label {
        width: 20;
    }

    Input {
        width: 1fr;
    }

    Select {
        width: 1fr;
    }

    #button-container {
        height: auto;
        align: center middle;
    }

    Button {
        margin: 0 1;
    }
    """

    BINDINGS = [
        Binding("escape", "app.pop_screen", "Cancel"),
        Binding("s", "save", "Save"),
    ]

    def __init__(self, config: Config):
        """Initialize settings screen.

        Args:
            config: Project configuration.
        """
        super().__init__()
        self.config = config

    def compose(self) -> ComposeResult:
        """Compose the settings layout."""
        with Container(id="settings-container"):
            yield Label("[b]Project Settings[/b]")

            # Project settings
            with Vertical(classes="setting-group"):
                yield Label("[b]Project[/b]")

                with Vertical(classes="setting-row"):
                    yield Label("Name:")
                    yield Input(
                        value=self.config.project.name,
                        id="input-project-name",
                        placeholder="Project name",
                    )

                with Vertical(classes="setting-row"):
                    yield Label("Type:")
                    yield Select(
                        options=[
                            ("Arduino", "arduino"),
                            ("ESP32", "esp32"),
                            ("Raspberry Pi", "raspberry_pi"),
                        ],
                        value=self.config.project.type,
                        id="select-project-type",
                    )

            # Target settings (Arduino/ESP32)
            if self.config.project.type in ["arduino", "esp32"]:
                with Vertical(classes="setting-group"):
                    yield Label("[b]Target Device[/b]")

                    with Vertical(classes="setting-row"):
                        yield Label("Board Name:")
                        yield Input(
                            value=self.config.target.board,
                            id="input-board-name",
                            placeholder="e.g., Arduino Uno",
                        )

                    with Vertical(classes="setting-row"):
                        yield Label("FQBN:")
                        yield Input(
                            value=self.config.target.fqbn,
                            id="input-fqbn",
                            placeholder="e.g., arduino:avr:uno",
                        )

                    with Vertical(classes="setting-row"):
                        yield Label("Port:")
                        yield Input(
                            value=self.config.target.port,
                            id="input-port",
                            placeholder="e.g., /dev/ttyACM0",
                        )

            # Raspberry Pi settings
            if self.config.project.type == "raspberry_pi" and self.config.raspberry_pi:
                with Vertical(classes="setting-group"):
                    yield Label("[b]Raspberry Pi SSH[/b]")

                    with Vertical(classes="setting-row"):
                        yield Label("Host:")
                        yield Input(
                            value=self.config.raspberry_pi.ssh.host,
                            id="input-rpi-host",
                            placeholder="e.g., 192.168.1.100",
                        )

                    with Vertical(classes="setting-row"):
                        yield Label("User:")
                        yield Input(
                            value=self.config.raspberry_pi.ssh.user,
                            id="input-rpi-user",
                            placeholder="e.g., pi",
                        )

                    with Vertical(classes="setting-row"):
                        yield Label("Remote Path:")
                        yield Input(
                            value=self.config.raspberry_pi.remote.project_path,
                            id="input-rpi-remote-path",
                            placeholder="e.g., ~/projects/app",
                        )

            # Buttons
            with Vertical(id="button-container"):
                with Container():
                    yield Button("Save [S]", id="btn-save", variant="primary")
                    yield Button("Cancel [ESC]", id="btn-cancel", variant="default")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "btn-save":
            await self.action_save()
        elif event.button.id == "btn-cancel":
            self.app.pop_screen()

    async def action_save(self) -> None:
        """Save settings to configuration."""
        try:
            # Update project settings
            if project_name := self.query_one("#input-project-name", Input):
                self.config.project.name = project_name.value

            if project_type := self.query_one("#select-project-type", Select):
                self.config.project.type = project_type.value

            # Update target settings (Arduino/ESP32)
            if self.config.project.type in ["arduino", "esp32"]:
                if board_name := self.query_one("#input-board-name", Input):
                    self.config.target.board = board_name.value

                if fqbn := self.query_one("#input-fqbn", Input):
                    self.config.target.fqbn = fqbn.value

                if port := self.query_one("#input-port", Input):
                    self.config.target.port = port.value

            # Update Raspberry Pi settings
            if self.config.project.type == "raspberry_pi" and self.config.raspberry_pi:
                if rpi_host := self.query_one("#input-rpi-host", Input):
                    self.config.raspberry_pi.ssh.host = rpi_host.value

                if rpi_user := self.query_one("#input-rpi-user", Input):
                    self.config.raspberry_pi.ssh.user = rpi_user.value

                if rpi_path := self.query_one("#input-rpi-remote-path", Input):
                    self.config.raspberry_pi.remote.project_path = rpi_path.value

            # Save configuration
            await self.app.save_config()

            # Reload backends
            await self.app.reload_config()

            self.app.notify("Settings saved successfully!", severity="information")
            self.app.pop_screen()

        except Exception as e:
            self.app.notify(f"Failed to save settings: {e}", severity="error")
