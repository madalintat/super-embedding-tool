"""Device data models."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class BoardInfo:
    """Information about a detected board."""

    port: str
    protocol: str
    board_name: Optional[str] = None
    fqbn: Optional[str] = None
    core: Optional[str] = None

    def __str__(self) -> str:
        """String representation."""
        if self.board_name:
            return f"{self.board_name} ({self.port})"
        return f"Unknown Board ({self.port})"
