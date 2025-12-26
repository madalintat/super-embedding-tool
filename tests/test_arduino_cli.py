"""Tests for Arduino CLI backend."""

import pytest

from embeddeddev.backends.arduino_cli import ArduinoCLIBackend, ArduinoCLIError


def test_arduino_cli_backend_initialization():
    """Test that Arduino CLI backend initializes (or fails gracefully)."""
    try:
        backend = ArduinoCLIBackend()
        assert backend is not None
    except ArduinoCLIError as e:
        # Arduino CLI not installed - this is expected in test environments
        assert "arduino-cli not found" in str(e)


@pytest.mark.asyncio
@pytest.mark.integration
async def test_detect_boards():
    """Integration test for board detection (requires arduino-cli)."""
    try:
        backend = ArduinoCLIBackend()
        boards = await backend.detect_boards()

        # Should return a list (may be empty if no boards connected)
        assert isinstance(boards, list)

    except ArduinoCLIError:
        pytest.skip("arduino-cli not installed")


def test_parse_memory_usage():
    """Test memory usage parsing from compilation output."""
    backend = ArduinoCLIBackend()

    output = """
    Sketch uses 1234 bytes (3%) of program storage space.
    Global variables use 45 bytes (2%) of dynamic memory
    """

    memory = backend._parse_memory_usage(output)

    assert memory is not None
    assert memory["program_bytes"] == 1234
    assert memory["program_percent"] == 3
    assert memory["dynamic_bytes"] == 45
    assert memory["dynamic_percent"] == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
