# Contributing to Embedded Dev TUI

Thank you for your interest in contributing to Embedded Dev TUI!

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/embedded-dev-tui.git
   cd embedded-dev-tui
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -e ".[dev]"
   ```

3. Install system dependencies:
   - Arduino CLI (for Arduino/ESP32 support)
   - ARM cross-compiler (for Raspberry Pi support)

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=embeddeddev

# Run specific test file
pytest tests/test_config.py -v
```

## Code Style

We use:
- **Black** for code formatting
- **Ruff** for linting
- **MyPy** for type checking

Format and lint your code before submitting:

```bash
black embeddeddev/
ruff check embeddeddev/
mypy embeddeddev/
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Format and lint your code
7. Commit your changes (`git commit -m 'Add amazing feature'`)
8. Push to your branch (`git push origin feature/amazing-feature`)
9. Open a Pull Request

## Project Structure

```
embeddeddev/
├── backends/       # Backend implementations (Arduino CLI, RPi)
├── config/         # Configuration management
├── models/         # Data models
├── ui/            # Textual UI components
│   ├── screens/   # TUI screens
│   └── widgets/   # Custom widgets
└── utils/         # Utility functions
```

## Reporting Bugs

Please open an issue with:
- Description of the bug
- Steps to reproduce
- Expected behavior
- Actual behavior
- System information (OS, Python version, etc.)

## Feature Requests

We welcome feature requests! Please open an issue describing:
- The feature you'd like to see
- Why it would be useful
- Possible implementation approach

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
