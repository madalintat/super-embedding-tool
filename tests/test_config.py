"""Tests for configuration management."""

import json
import tempfile
from pathlib import Path

import pytest

from embeddeddev.config.manager import ConfigManager
from embeddeddev.config.schema import Config, ProjectConfig, TargetConfig


def test_create_default_config():
    """Test creating a default configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_path = Path(tmpdir)

        # Create a sample .ino file to trigger Arduino detection
        (project_path / "test.ino").write_text("void setup() {}\nvoid loop() {}")

        config_manager = ConfigManager(project_path)
        config = config_manager.create_default_config()

        assert config.project.type == "arduino"
        assert config.project.name == project_path.name
        assert config.target.fqbn == "arduino:avr:uno"


def test_load_and_save_config():
    """Test loading and saving configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_path = Path(tmpdir)

        config_manager = ConfigManager(project_path)

        # Create and save a config
        config = Config(
            version="1.0",
            project=ProjectConfig(
                name="test_project",
                type="arduino",
                path=str(project_path),
            ),
            target=TargetConfig(
                board="Arduino Uno",
                fqbn="arduino:avr:uno",
                port="/dev/ttyACM0",
            ),
        )

        config_manager.save(config)

        # Verify file was created
        assert config_manager.config_file.exists()

        # Load it back
        loaded_config = config_manager.load(create_if_missing=False)

        assert loaded_config.project.name == "test_project"
        assert loaded_config.project.type == "arduino"
        assert loaded_config.target.fqbn == "arduino:avr:uno"


def test_detect_arduino_project():
    """Test Arduino project type detection."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_path = Path(tmpdir)

        # Create .ino file
        (project_path / "sketch.ino").write_text("void setup() {}")

        config_manager = ConfigManager(project_path)
        project_type = config_manager.detect_project_type()

        assert project_type == "arduino"


def test_detect_raspberry_pi_project():
    """Test Raspberry Pi project type detection."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_path = Path(tmpdir)

        # Create CMakeLists.txt
        (project_path / "CMakeLists.txt").write_text("cmake_minimum_required(VERSION 3.10)")

        config_manager = ConfigManager(project_path)
        project_type = config_manager.detect_project_type()

        assert project_type == "raspberry_pi"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
