"""Command-line interface for Embedded Dev TUI."""

import sys
from pathlib import Path

import click

from . import __version__


@click.command()
@click.version_option(version=__version__, prog_name="embedded-dev")
@click.option(
    "-p",
    "--project-path",
    type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path),
    default=None,
    help="Path to project directory (defaults to current directory)",
)
@click.option(
    "--create-config",
    is_flag=True,
    help="Create a default configuration file and exit",
)
def main(project_path: Path, create_config: bool) -> None:
    """Embedded Dev TUI - Terminal UI for embedded device development.

    Supports Arduino, ESP32, and Raspberry Pi development with a beautiful
    terminal interface powered by Textual.
    """
    if project_path is None:
        project_path = Path.cwd()

    # Handle config creation
    if create_config:
        from .config.manager import ConfigManager

        try:
            config_manager = ConfigManager(project_path)
            config = config_manager.create_default_config()
            config_manager.save(config)
            click.echo(f"Created configuration file: {config_manager.config_file}")
            click.echo(f"Project type detected: {config.project.type}")
            sys.exit(0)
        except Exception as e:
            click.echo(f"Error creating config: {e}", err=True)
            sys.exit(1)

    # Run the TUI
    from .ui.app import EmbeddedDevApp

    try:
        app = EmbeddedDevApp(project_path=project_path)
        app.run()
    except KeyboardInterrupt:
        click.echo("\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
