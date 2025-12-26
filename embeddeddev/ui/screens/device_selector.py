"""Device selector screen for choosing target device and port."""

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Label, OptionList, Static
from textual.widgets.option_list import Option


class DeviceSelectorScreen(Screen):
    """Screen for selecting connected devices."""

    CSS = """
    DeviceSelectorScreen {
        overflow: hidden;
    }

    #main-container {
        width: 100%;
        height: 100%;
        padding: 1;
    }

    #header {
        height: auto;
        background: #1A1D2E;
        border: tall #00D9FF;
        padding: 2;
        margin-bottom: 1;
    }

    #header Label {
        color: #00D9FF;
        text-style: bold;
    }

    #status {
        color: #00D9FF;
        text-style: italic;
    }

    #content-layout {
        width: 100%;
        height: 1fr;
        layout: horizontal;
    }

    /* ═══ Device List Panel ═══ */
    #list-panel {
        width: 65%;
        height: 100%;
        padding-right: 2;
    }

    #device-list {
        height: 100%;
        background: #0A0E27;
        border: tall #00D9FF;
    }

    #device-list:focus {
        border: heavy #00D9FF;
    }

    /* ═══ Info Panel ═══ */
    #info-panel {
        width: 35%;
        height: 100%;
        padding-left: 2;
    }

    #device-info {
        height: auto;
        background: #1A1D2E;
        border: tall #B967FF;
        padding: 2;
        margin-bottom: 1;
    }

    #device-info Label {
        padding: 0 0 1 0;
        color: #B967FF;
    }

    #help-box {
        height: 1fr;
        background: #1A1D2E;
        border: tall #00D9FF 60%;
        padding: 2;
    }

    #help-box Label {
        padding: 0 0 1 0;
        color: #00D9FF;
    }

    /* ═══ Button Container ═══ */
    #button-container {
        height: auto;
        layout: horizontal;
        align: center middle;
        margin-top: 1;
    }

    #button-container Button {
        margin: 0 1;
        min-width: 18;
        height: auto;
        min-height: 3;
    }

    #button-container Button > .button--label {
        width: 100%;
        height: 100%;
        content-align: center middle;
    }

    #btn-select {
        border: tall #00D9FF;
        background: #1A1D2E;
    }

    #btn-select > .button--label {
        color: #00D9FF;
    }

    #btn-select:hover, #btn-select:focus {
        border: heavy #00D9FF;
        background: #00D9FF 30%;
    }

    #btn-select:hover > .button--label,
    #btn-select:focus > .button--label {
        color: #FFFFFF;
    }

    #btn-refresh {
        border: tall #B967FF;
        background: #1A1D2E;
    }

    #btn-refresh > .button--label {
        color: #B967FF;
    }

    #btn-refresh:hover, #btn-refresh:focus {
        border: heavy #B967FF;
        background: #B967FF 30%;
    }

    #btn-refresh:hover > .button--label,
    #btn-refresh:focus > .button--label {
        color: #FFFFFF;
    }

    #btn-cancel {
        border: tall #FF2E63;
        background: #1A1D2E;
    }

    #btn-cancel > .button--label {
        color: #FF2E63;
    }

    #btn-cancel:hover, #btn-cancel:focus {
        border: heavy #FF2E63;
        background: #FF2E63 30%;
    }

    #btn-cancel:hover > .button--label,
    #btn-cancel:focus > .button--label {
        color: #FFFFFF;
    }
    """

    BINDINGS = [
        Binding("r", "refresh", "Refresh"),
        Binding("escape", "app.pop_screen", "Cancel"),
    ]

    def compose(self) -> ComposeResult:
        """Compose the device selector layout."""
        with Vertical(id="main-container"):
            # Header
            with Container(id="header"):
                yield Label("╔═══ DEVICE SCANNER ═══╗")
                yield Static(">> Scanning ports...", id="status")

            # Main Content - Horizontal Layout
            with Horizontal(id="content-layout"):
                # Left - Device List
                with Vertical(id="list-panel"):
                    yield OptionList(id="device-list")

                # Right - Info & Help
                with Vertical(id="info-panel"):
                    with Container(id="device-info"):
                        yield Label("╔═══ INFO ═══╗")
                        yield Label("Select target device")
                        yield Label(" ")
                        yield Label("PORT  :: N/A")
                        yield Label("BOARD :: N/A")
                        yield Label("FQBN  :: N/A")

                    with Container(id="help-box"):
                        yield Label("╔═══ CONTROLS ═══╗")
                        yield Label("↑↓      :: Navigate")
                        yield Label("ENTER   :: Select")
                        yield Label("R       :: Refresh")
                        yield Label("ESC     :: Cancel")

            # Bottom - Action Buttons
            with Container(id="button-container"):
                yield Button("SELECT", id="btn-select")
                yield Button("REFRESH", id="btn-refresh")
                yield Button("CANCEL", id="btn-cancel")

    async def on_mount(self) -> None:
        """Load devices when screen is mounted."""
        await self.action_refresh()

    async def action_refresh(self) -> None:
        """Refresh the list of detected devices."""
        option_list = self.query_one("#device-list", OptionList)
        status = self.query_one("#status", Static)

        option_list.clear_options()
        status.update("Detecting devices...")

        try:
            if self.app.arduino_backend:
                boards = await self.app.arduino_backend.detect_boards()

                if boards:
                    status.update(f"Found {len(boards)} device(s)")

                    for board in boards:
                        if board.board_name:
                            label = f"{board.board_name} - {board.port}"
                            description = f"FQBN: {board.fqbn}" if board.fqbn else "Unknown board"
                        else:
                            label = f"Unknown Board - {board.port}"
                            description = "Board not recognized"

                        option_list.add_option(
                            Option(
                                label,
                                id=f"device-{board.port}",
                            )
                        )

                else:
                    status.update("No devices found")
                    option_list.add_option(
                        Option(
                            "No devices detected",
                            id="no-devices",
                            disabled=True,
                        )
                    )

            else:
                status.update("Arduino backend not available")

        except Exception as e:
            status.update(f"Error: {e}")
            self.app.notify(f"Failed to detect devices: {e}", severity="error")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "btn-select":
            await self._select_device()
        elif event.button.id == "btn-refresh":
            await self.action_refresh()
        elif event.button.id == "btn-cancel":
            self.app.pop_screen()

    async def _select_device(self) -> None:
        """Select the highlighted device."""
        option_list = self.query_one("#device-list", OptionList)

        if option_list.highlighted is not None:
            # Get selected device
            selected_option = option_list.get_option_at_index(option_list.highlighted)

            if selected_option and selected_option.id and selected_option.id != "no-devices":
                # Extract port from option ID
                port = selected_option.id.replace("device-", "")

                # Get board info
                boards = await self.app.arduino_backend.detect_boards()
                selected_board = next((b for b in boards if b.port == port), None)

                if selected_board:
                    # Update config
                    self.app.config.target.port = selected_board.port
                    if selected_board.board_name:
                        self.app.config.target.board = selected_board.board_name
                    if selected_board.fqbn:
                        self.app.config.target.fqbn = selected_board.fqbn

                    # Save config
                    await self.app.save_config()

                    self.app.notify(
                        f"Selected: {selected_board.board_name or 'Unknown'} ({port})",
                        severity="information",
                    )

                    self.app.pop_screen()
        else:
            self.app.notify("Please select a device", severity="warning")
