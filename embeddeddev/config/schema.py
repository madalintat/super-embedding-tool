"""Pydantic models for project configuration."""

from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator


class ProjectConfig(BaseModel):
    """Project metadata configuration."""

    name: str = Field(..., description="Project name")
    type: Literal["arduino", "esp32", "raspberry_pi"] = Field(
        "arduino", description="Project type"
    )
    path: str = Field("./", description="Project path")
    description: str = Field("", description="Project description")


class TargetConfig(BaseModel):
    """Target device configuration."""

    board: str = Field("", description="Board name (human-readable)")
    fqbn: str = Field("", description="Fully Qualified Board Name")
    port: str = Field("", description="Serial port (e.g., /dev/ttyACM0)")
    programmer: str = Field("", description="Programmer (optional, for ISP)")

    @field_validator("port")
    @classmethod
    def validate_port(cls, v: str) -> str:
        """Validate serial port format."""
        if v and not (v.startswith("/dev/") or v.startswith("COM")):
            raise ValueError("Port must start with /dev/ (Unix) or COM (Windows)")
        return v


class BuildConfig(BaseModel):
    """Build configuration."""

    verbose: bool = Field(False, description="Verbose build output")
    warnings: Literal["none", "default", "more", "all"] = Field(
        "default", description="Warning level"
    )
    extra_flags: str = Field("", description="Additional compiler flags")
    libraries: list[str] = Field(default_factory=list, description="Required libraries")
    output_dir: str = Field("./build", description="Build output directory")


class UploadConfig(BaseModel):
    """Upload configuration."""

    verify: bool = Field(True, description="Verify upload after writing")
    speed: int = Field(115200, description="Baud rate")
    verbose: bool = Field(False, description="Verbose upload output")


class SSHConfig(BaseModel):
    """SSH connection configuration for Raspberry Pi."""

    host: str = Field("", description="SSH host (IP or hostname)")
    user: str = Field("pi", description="SSH username")
    port: int = Field(22, description="SSH port")
    key_file: str = Field("~/.ssh/id_rsa", description="SSH private key file")


class RemoteConfig(BaseModel):
    """Remote Raspberry Pi paths configuration."""

    project_path: str = Field("~/projects/app", description="Remote project directory")
    build_path: str = Field("~/projects/app/build", description="Remote build directory")


class CompilerConfig(BaseModel):
    """Cross-compiler configuration for Raspberry Pi."""

    executable: str = Field("arm-linux-gnueabihf-g++", description="Compiler executable")
    flags: str = Field("-Wall -O2", description="Compiler flags")
    include_dirs: list[str] = Field(default_factory=list, description="Include directories")
    lib_dirs: list[str] = Field(default_factory=list, description="Library directories")
    libs: list[str] = Field(default_factory=list, description="Libraries to link")


class RaspberryPiConfig(BaseModel):
    """Raspberry Pi specific configuration."""

    enabled: bool = Field(False, description="Enable Raspberry Pi features")
    ssh: SSHConfig = Field(default_factory=SSHConfig)
    remote: RemoteConfig = Field(default_factory=RemoteConfig)
    compiler: CompilerConfig = Field(default_factory=CompilerConfig)
    auto_execute: bool = Field(False, description="Auto-execute after deployment")


class UIConfig(BaseModel):
    """User interface configuration."""

    theme: Literal["dark", "light"] = Field("dark", description="UI theme")
    show_memory_usage: bool = Field(True, description="Show memory usage after compilation")
    auto_scroll_console: bool = Field(True, description="Auto-scroll console output")


class Config(BaseModel):
    """Main configuration model for embedded development projects."""

    version: str = Field("1.0", description="Config file version")
    project: ProjectConfig
    target: TargetConfig = Field(default_factory=TargetConfig)
    build: BuildConfig = Field(default_factory=BuildConfig)
    upload: UploadConfig = Field(default_factory=UploadConfig)
    raspberry_pi: Optional[RaspberryPiConfig] = Field(default=None)
    ui: UIConfig = Field(default_factory=UIConfig)

    model_config = {"extra": "allow"}  # Allow extra fields for future compatibility
