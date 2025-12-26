"""Configuration manager for loading and saving project configurations."""

import json
from pathlib import Path
from typing import Optional

from .schema import (
    Config,
    ProjectConfig,
    TargetConfig,
    BuildConfig,
    UploadConfig,
    RaspberryPiConfig,
    UIConfig,
)


class ConfigError(Exception):
    """Base class for configuration errors."""

    pass


class InvalidConfigError(ConfigError):
    """Config file is malformed or invalid."""

    pass


class MissingConfigError(ConfigError):
    """Required config file not found."""

    pass


class ConfigManager:
    """Manages project configuration loading, saving, and defaults."""

    CONFIG_FILENAME = ".embedded-dev.json"

    def __init__(self, project_path: Optional[Path] = None):
        """Initialize configuration manager.

        Args:
            project_path: Path to project directory. Defaults to current directory.
        """
        self.project_path = Path(project_path) if project_path else Path.cwd()
        self.config_file = self.project_path / self.CONFIG_FILENAME
        self.config: Optional[Config] = None

    def load(self, create_if_missing: bool = True) -> Config:
        """Load configuration from file or create default.

        Args:
            create_if_missing: Create default config if file doesn't exist.

        Returns:
            Loaded or default Config object.

        Raises:
            InvalidConfigError: If config file is malformed.
            MissingConfigError: If config doesn't exist and create_if_missing is False.
        """
        if self.config_file.exists():
            try:
                data = json.loads(self.config_file.read_text())
                self.config = Config.model_validate(data)
                return self.config
            except json.JSONDecodeError as e:
                raise InvalidConfigError(f"Config file is not valid JSON: {e}") from e
            except Exception as e:
                raise InvalidConfigError(f"Config validation failed: {e}") from e
        else:
            if not create_if_missing:
                raise MissingConfigError(
                    f"Config file not found: {self.config_file}"
                )
            # Create default config
            self.config = self.create_default_config()
            self.save(self.config)
            return self.config

    def save(self, config: Optional[Config] = None) -> None:
        """Save configuration to file.

        Args:
            config: Config object to save. Uses self.config if None.
        """
        if config is None:
            config = self.config
        if config is None:
            raise ConfigError("No config to save")

        # Write with pretty formatting
        self.config_file.write_text(
            json.dumps(config.model_dump(exclude_none=True), indent=2)
        )

    def create_default_config(self) -> Config:
        """Create default configuration based on project detection.

        Returns:
            Default Config object.
        """
        project_type = self.detect_project_type()
        project_name = self.project_path.name

        config = Config(
            version="1.0",
            project=ProjectConfig(
                name=project_name,
                type=project_type,
                path=str(self.project_path),
                description=f"{project_name} - {project_type} project",
            ),
            target=self._get_default_target(project_type),
            build=BuildConfig(),
            upload=UploadConfig(),
            raspberry_pi=RaspberryPiConfig() if project_type == "raspberry_pi" else None,
            ui=UIConfig(),
        )

        return config

    def detect_project_type(self) -> str:
        """Auto-detect project type from files in directory.

        Returns:
            Detected project type: "arduino", "esp32", or "raspberry_pi".
        """
        # Check for Arduino sketch files
        ino_files = list(self.project_path.glob("*.ino"))
        if ino_files:
            # Try to detect if it's ESP32 by checking includes or platformio.ini
            for ino_file in ino_files:
                content = ino_file.read_text()
                if "ESP32" in content or "WiFi.h" in content:
                    return "esp32"
            return "arduino"

        # Check for Raspberry Pi indicators
        if (self.project_path / "CMakeLists.txt").exists():
            return "raspberry_pi"
        if (self.project_path / "Makefile").exists():
            makefile_content = (self.project_path / "Makefile").read_text()
            if "arm-linux" in makefile_content or "raspberry" in makefile_content.lower():
                return "raspberry_pi"

        # Check for C/C++ source files (likely RPi if no .ino)
        cpp_files = list(self.project_path.glob("*.cpp"))
        c_files = list(self.project_path.glob("*.c"))
        if cpp_files or c_files:
            return "raspberry_pi"

        # Default to Arduino
        return "arduino"

    def _get_default_target(self, project_type: str) -> TargetConfig:
        """Get default target configuration for project type.

        Args:
            project_type: Type of project.

        Returns:
            Default TargetConfig for the project type.
        """
        defaults = {
            "arduino": TargetConfig(
                board="Arduino Uno",
                fqbn="arduino:avr:uno",
                port="",
            ),
            "esp32": TargetConfig(
                board="ESP32 Dev Module",
                fqbn="esp32:esp32:esp32dev",
                port="",
            ),
            "raspberry_pi": TargetConfig(
                board="Raspberry Pi 5",
                fqbn="",  # Not used for RPi
                port="",  # Not used for RPi
            ),
        }
        return defaults.get(project_type, defaults["arduino"])

    def update(self, **kwargs) -> None:
        """Update configuration with new values.

        Args:
            **kwargs: Fields to update (nested updates supported with dict).
        """
        if self.config is None:
            raise ConfigError("No config loaded")

        # Update config dict and re-validate
        config_dict = self.config.model_dump()
        config_dict.update(kwargs)
        self.config = Config.model_validate(config_dict)

    def get(self, key: str, default=None):
        """Get configuration value by key path.

        Args:
            key: Dot-separated key path (e.g., "target.fqbn").
            default: Default value if key not found.

        Returns:
            Configuration value or default.
        """
        if self.config is None:
            return default

        parts = key.split(".")
        value = self.config.model_dump()
        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return default
        return value
