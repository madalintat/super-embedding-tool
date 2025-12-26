# 🚀 Embedded Dev TUI

<div align="center">

**A Beautiful Terminal UI for Embedded Device Development**

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Powered by Textual](https://img.shields.io/badge/Powered%20by-Textual-blue)](https://github.com/Textualize/textual)

*Write your code in your favorite editor, compile and deploy with style*

![Demo](https://via.placeholder.com/800x400/1e1e2e/cdd6f4?text=Embedded+Dev+TUI+Demo)

[Features](#-features) •
[Installation](#-installation) •
[Quick Start](#-quick-start) •
[Usage](#-usage) •
[Examples](#-examples) •
[Contributing](#-contributing)

</div>

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🎨 **Beautiful Terminal UI**
- Interactive menus built with Textual
- Real-time progress animations
- Syntax-highlighted console output
- Mouse & keyboard navigation

### 🔧 **Multi-Platform Support**
- **Arduino Uno** - Classic Arduino boards
- **ESP32** - WiFi-enabled microcontrollers
- **Raspberry Pi** - Cross-compilation & SSH deploy

</td>
<td width="50%">

### ⚡ **Smart & Fast**
- Auto-detect connected devices
- Parallel compilation
- Live memory usage stats
- Project-based configuration

### 🛠️ **Developer Friendly**
- Edit in your favorite editor (vim, nvim, vscode)
- No IDE required
- Git-friendly config files
- Extensible architecture

</td>
</tr>
</table>

---

## 📦 Installation

### Prerequisites

**System Dependencies:**

<details>
<summary><b>🍎 macOS</b></summary>

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Arduino CLI (for Arduino/ESP32)
brew install arduino-cli

# Install ARM toolchain (for Raspberry Pi)
brew install arm-linux-gnueabihf-binutils
```

</details>

<details>
<summary><b>🐧 Linux (Debian/Ubuntu)</b></summary>

```bash
# Install Arduino CLI (for Arduino/ESP32)
curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | sh
sudo mv bin/arduino-cli /usr/local/bin/

# Install ARM toolchain (for Raspberry Pi)
sudo apt-get update
sudo apt-get install gcc-arm-linux-gnueabihf g++-arm-linux-gnueabihf

# Fix USB permissions
sudo usermod -a -G dialout $USER
# Then log out and back in
```

</details>

### Install Embedded Dev TUI

```bash
# Clone the repository
git clone https://github.com/yourusername/embedded-dev-tui.git
cd embedded-dev-tui

# Install Python dependencies
pip install -r requirements.txt

# Install in editable mode
pip install -e .
```

### Post-Installation Setup

**Initialize Arduino CLI:**

```bash
# Create config file
arduino-cli config init

# Update core index
arduino-cli core update-index

# Install Arduino AVR core (for Arduino Uno)
arduino-cli core install arduino:avr

# Install ESP32 core (for ESP32)
arduino-cli config add board_manager.additional_urls https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
arduino-cli core update-index
arduino-cli core install esp32:esp32
```

---

## 🚀 Quick Start

### Your First Arduino Project

```bash
# 1. Create a new project
mkdir ~/blink_demo && cd ~/blink_demo

# 2. Create your sketch
cat > blink.ino << 'EOF'
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
  Serial.println("Blink started!");
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
EOF

# 3. Connect your Arduino via USB

# 4. Launch the TUI
embedded-dev
```

**In the TUI:**
1. Press `D` → Select your Arduino
2. Press `B` → Build & Upload
3. Watch the magic happen! ✨

---

## 💻 Usage

### Dashboard Interface

```
╔══════════════════════════════════════════════════════════╗
║ Embedded Dev TUI                              [Settings] ║
╠══════════════════════════════════════════════════════════╣
║                                                            ║
║  Project: my_arduino_sketch                               ║
║  Target: Arduino Uno (arduino:avr:uno)                    ║
║  Port: /dev/ttyACM0                                       ║
║                                                            ║
║  ┌────────────────────────────────────────────────────┐  ║
║  │ [C] Compile                                        │  ║
║  │ [U] Upload                                         │  ║
║  │ [B] Build & Upload                                 │  ║
║  │ [D] Select Device                                  │  ║
║  │ [S] Settings                                       │  ║
║  │ [Q] Quit                                          │  ║
║  └────────────────────────────────────────────────────┘  ║
║                                                            ║
║  Recent Activity:                                         ║
║  ✓ Compiled successfully                                  ║
║  ✓ Uploaded to /dev/ttyACM0                              ║
╚══════════════════════════════════════════════════════════╝
```

### Keyboard Shortcuts

| Key | Action | Description |
|-----|--------|-------------|
| `C` | **Compile** | Build your project |
| `U` | **Upload** | Upload to device |
| `B` | **Build & Upload** | Compile and upload in one go |
| `D` | **Select Device** | Choose target device/port |
| `S` | **Settings** | Edit configuration |
| `R` | **Refresh** | Refresh device list (in device selector) |
| `Q` | **Quit** | Exit application |
| `ESC` | **Back** | Go back/cancel |

### Command Line Options

```bash
# Basic usage (uses current directory)
embedded-dev

# Specify project path
embedded-dev -p /path/to/project

# Create config file only
embedded-dev --create-config

# Show version
embedded-dev --version

# Show help
embedded-dev --help
```

---

## 🎯 Examples

### Arduino Uno - Blink LED

**Project Structure:**
```
my_blink_project/
├── blink.ino
└── .embedded-dev.json
```

**blink.ino:**
```cpp
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
```

**Workflow:**
```bash
cd my_blink_project
embedded-dev
# Press D → Select Arduino → Press B → Done!
```

---

### ESP32 - WiFi Scanner

**Project Structure:**
```
wifi_scanner/
├── wifi_scanner.ino
└── .embedded-dev.json
```

**wifi_scanner.ino:**
```cpp
#include <WiFi.h>

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  delay(100);
}

void loop() {
  Serial.println("Scanning WiFi networks...");
  int n = WiFi.scanNetworks();

  for (int i = 0; i < n; i++) {
    Serial.print(i + 1);
    Serial.print(": ");
    Serial.print(WiFi.SSID(i));
    Serial.print(" (");
    Serial.print(WiFi.RSSI(i));
    Serial.println(" dBm)");
  }

  delay(5000);
}
```

**Config (.embedded-dev.json):**
```json
{
  "version": "1.0",
  "project": {
    "name": "wifi_scanner",
    "type": "esp32",
    "path": "./"
  },
  "target": {
    "board": "ESP32 Dev Module",
    "fqbn": "esp32:esp32:esp32dev",
    "port": "/dev/ttyUSB0"
  }
}
```

---

### Raspberry Pi - Hello World

**Project Structure:**
```
rpi_hello/
├── main.cpp
├── .embedded-dev.json
└── build/          (created automatically)
```

**main.cpp:**
```cpp
#include <iostream>
#include <thread>
#include <chrono>

int main() {
    std::cout << "Hello from Raspberry Pi!" << std::endl;

    for (int i = 0; i < 10; i++) {
        std::cout << "Count: " << i << std::endl;
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }

    return 0;
}
```

**Config (.embedded-dev.json):**
```json
{
  "version": "1.0",
  "project": {
    "name": "rpi_hello",
    "type": "raspberry_pi",
    "path": "./"
  },
  "raspberry_pi": {
    "enabled": true,
    "ssh": {
      "host": "192.168.1.100",
      "user": "pi",
      "port": 22
    },
    "remote": {
      "project_path": "~/projects/hello",
      "build_path": "~/projects/hello/build"
    },
    "compiler": {
      "executable": "arm-linux-gnueabihf-g++",
      "flags": "-Wall -O2 -std=c++17"
    },
    "auto_execute": true
  }
}
```

**Setup SSH keys (one-time):**
```bash
ssh-copy-id pi@192.168.1.100
```

**Workflow:**
```bash
cd rpi_hello
embedded-dev
# Press C to compile → Press U to deploy → Watch it run!
```

---

## 🎨 Screens & Features

### 📊 Build Progress Screen

```
╔══════════════════════════════════════════════════════════╗
║ Compiling...                          [Cancel: Ctrl+C]   ║
╠══════════════════════════════════════════════════════════╣
║                                                            ║
║  Target: Arduino Uno (arduino:avr:uno)                    ║
║  Sketch: /Users/dev/blink_demo                            ║
║                                                            ║
║  Progress:                                                ║
║  ████████████████████████████░░░░░░░░░░  75%             ║
║                                                            ║
║  Status: Compiling core libraries...                      ║
║                                                            ║
║  Console Output:                                          ║
║  ┌────────────────────────────────────────────────────┐  ║
║  │ Sketch uses 924 bytes (2%) of program storage     │  ║
║  │ Global variables use 9 bytes (0%) of dynamic mem  │  ║
║  │ Compiling sketch...                                │  ║
║  │ Compiling libraries...                             │  ║
║  │ Compiling core...                                  │  ║
║  │ Linking everything together...                     │  ║
║  └────────────────────────────────────────────────────┘  ║
╚══════════════════════════════════════════════════════════╝
```

**Features:**
- ✅ Real-time progress bar (0-100%)
- ✅ Live console output with syntax highlighting
- ✅ Memory usage statistics
- ✅ Build duration tracking
- ✅ Cancelable with ESC

---

### 📤 Upload Progress Screen

```
╔══════════════════════════════════════════════════════════╗
║ Uploading...                          [Cancel: Ctrl+C]   ║
╠══════════════════════════════════════════════════════════╣
║                                                            ║
║  Uploading to: /dev/ttyACM0                               ║
║  Board: Arduino Uno                                       ║
║                                                            ║
║  Progress:                                                ║
║  █████████████████████████████████████  100%             ║
║                                                            ║
║  Status: Upload complete!                                 ║
║                                                            ║
║  Console Output:                                          ║
║  ┌────────────────────────────────────────────────────┐  ║
║  │ Writing to flash...                                │  ║
║  │ Verifying upload...                                │  ║
║  │ ✓ Upload successful!                               │  ║
║  │                                                     │  ║
║  │ Upload time: 3.24s                                 │  ║
║  └────────────────────────────────────────────────────┘  ║
╚══════════════════════════════════════════════════════════╝
```

**Features:**
- ✅ Upload progress tracking
- ✅ Verification support
- ✅ Raspberry Pi: rsync deployment with progress
- ✅ Optional remote execution (RPi)

---

### 🔌 Device Selector Screen

```
╔══════════════════════════════════════════════════════════╗
║ Select Device & Port                        [Back: ESC]  ║
╠══════════════════════════════════════════════════════════╣
║                                                            ║
║  Available Devices:                                       ║
║  ┌────────────────────────────────────────────────────┐  ║
║  │ ● Arduino Uno                                      │  ║
║  │   Port: /dev/ttyACM0                              │  ║
║  │   FQBN: arduino:avr:uno                           │  ║
║  │                                                     │  ║
║  │ ○ Arduino Mega 2560                               │  ║
║  │   Port: /dev/ttyUSB0                              │  ║
║  │   FQBN: arduino:avr:mega                          │  ║
║  │                                                     │  ║
║  │ ○ ESP32 Dev Module                                │  ║
║  │   Port: /dev/ttyUSB1                              │  ║
║  │   FQBN: esp32:esp32:esp32dev                      │  ║
║  └────────────────────────────────────────────────────┘  ║
║                                                            ║
║  [Select]  [Refresh [R]]  [Cancel [ESC]]                 ║
╚══════════════════════════════════════════════════════════╝
```

**Features:**
- ✅ Auto-detect connected devices
- ✅ Show board name, port, and FQBN
- ✅ Live refresh (press R)
- ✅ Manual configuration fallback
- ✅ Saves selection automatically

---

### ⚙️ Settings Screen

```
╔══════════════════════════════════════════════════════════╗
║ Project Settings                               [Save: S] ║
╠══════════════════════════════════════════════════════════╣
║                                                            ║
║  ┌─ Project Configuration ────────────────────────────┐  ║
║  │ Project Type:    [Arduino ▼]                       │  ║
║  │ Target Board:    [Arduino Uno ▼]                   │  ║
║  │ FQBN:           arduino:avr:uno                    │  ║
║  │ Port:           /dev/ttyACM0                       │  ║
║  └────────────────────────────────────────────────────┘  ║
║                                                            ║
║  ┌─ Build Settings ───────────────────────────────────┐  ║
║  │ Verbose Build:   [✓]                               │  ║
║  │ Warnings:        [default ▼]                       │  ║
║  │ Libraries:       WiFi101, ArduinoJson              │  ║
║  └────────────────────────────────────────────────────┘  ║
║                                                            ║
║  [Save [S]]  [Cancel [ESC]]                               ║
╚══════════════════════════════════════════════════════════╝
```

---

## 📋 Configuration File

The `.embedded-dev.json` file is automatically created in your project directory:

### Arduino/ESP32 Configuration

```json
{
  "version": "1.0",
  "project": {
    "name": "my_sketch",
    "type": "arduino",
    "path": "./",
    "description": "My awesome Arduino project"
  },
  "target": {
    "board": "Arduino Uno",
    "fqbn": "arduino:avr:uno",
    "port": "/dev/ttyACM0",
    "programmer": ""
  },
  "build": {
    "verbose": false,
    "warnings": "default",
    "extra_flags": "",
    "libraries": ["WiFi101", "ArduinoJson"],
    "output_dir": "./build"
  },
  "upload": {
    "verify": true,
    "speed": 115200,
    "verbose": false
  },
  "ui": {
    "theme": "dark",
    "show_memory_usage": true,
    "auto_scroll_console": true
  }
}
```

### Raspberry Pi Configuration

```json
{
  "version": "1.0",
  "project": {
    "name": "rpi_project",
    "type": "raspberry_pi",
    "path": "./"
  },
  "raspberry_pi": {
    "enabled": true,
    "ssh": {
      "host": "192.168.1.100",
      "user": "pi",
      "port": 22,
      "key_file": "~/.ssh/id_rsa"
    },
    "remote": {
      "project_path": "~/projects/my_app",
      "build_path": "~/projects/my_app/build"
    },
    "compiler": {
      "executable": "arm-linux-gnueabihf-g++",
      "flags": "-Wall -O2 -std=c++17",
      "include_dirs": [],
      "lib_dirs": [],
      "libs": ["pthread"]
    },
    "auto_execute": false
  }
}
```

---

## 🐛 Troubleshooting

### Arduino CLI not found

```bash
# Check if arduino-cli is installed
which arduino-cli

# Install it
# macOS:
brew install arduino-cli

# Linux:
curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | sh
```

### No devices detected

```bash
# Check connected devices
ls /dev/tty*

# On macOS, look for:
/dev/tty.usbserial-*
/dev/tty.usbmodem-*

# On Linux, look for:
/dev/ttyACM0    # Arduino Uno
/dev/ttyUSB0    # ESP32, CH340 chips

# Refresh in TUI
# Press D → Press R
```

### Permission denied (Linux)

```bash
# Add user to dialout group
sudo usermod -a -G dialout $USER

# Log out and back in, or:
newgrp dialout

# OR temporarily:
sudo chmod 666 /dev/ttyACM0
```

### Board not recognized

```bash
# Install the correct core
arduino-cli core install arduino:avr        # Arduino
arduino-cli core install esp32:esp32        # ESP32

# List installed cores
arduino-cli core list

# Search for boards
arduino-cli board search uno
```

### Compilation fails

```bash
# Test arduino-cli directly
arduino-cli compile --fqbn arduino:avr:uno .

# Enable verbose output in settings (press S)
# Set "verbose": true

# Check for missing libraries
arduino-cli lib search <library-name>
arduino-cli lib install <library-name>
```

### SSH connection fails (Raspberry Pi)

```bash
# Test SSH connection
ssh pi@192.168.1.100 echo "Connected!"

# Set up SSH keys
ssh-copy-id pi@192.168.1.100

# Verify key-based auth works
ssh -o BatchMode=yes pi@192.168.1.100 echo "Works!"
```

---

## 🏗️ Project Structure

```
embedded-dev-tui/
├── embeddeddev/
│   ├── __init__.py
│   ├── __main__.py              # Entry point
│   ├── cli.py                   # CLI interface
│   │
│   ├── backends/                # Platform backends
│   │   ├── arduino_cli.py       # Arduino/ESP32 backend
│   │   └── rpi_compiler.py      # Raspberry Pi backend
│   │
│   ├── config/                  # Configuration management
│   │   ├── schema.py            # Pydantic models
│   │   └── manager.py           # Config loader/saver
│   │
│   ├── ui/                      # Textual UI components
│   │   ├── app.py               # Main application
│   │   └── screens/             # UI screens
│   │       ├── dashboard.py
│   │       ├── build_progress.py
│   │       ├── upload_progress.py
│   │       ├── device_selector.py
│   │       └── settings.py
│   │
│   ├── models/                  # Data models
│   │   ├── device.py
│   │   └── build.py
│   │
│   └── utils/                   # Utilities
│       └── process.py           # Async subprocess
│
├── tests/                       # Test suite
├── docs/                        # Documentation
├── pyproject.toml              # Project metadata
├── requirements.txt            # Dependencies
└── README.md                   # This file
```

---

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### Development Setup

```bash
# Clone the repo
git clone https://github.com/yourusername/embedded-dev-tui.git
cd embedded-dev-tui

# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black embeddeddev/

# Lint
ruff check embeddeddev/

# Type check
mypy embeddeddev/
```

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [Textual](https://github.com/Textualize/textual) - Amazing TUI framework
- Uses [Rich](https://github.com/Textualize/rich) - Beautiful terminal formatting
- Powered by [Arduino CLI](https://github.com/arduino/arduino-cli) - Official Arduino tool
- Inspired by the need for a better embedded development workflow

---

## 🌟 Star History

[![Star History Chart](https://api.star-history.com/svg?repos=yourusername/embedded-dev-tui&type=Date)](https://star-history.com/#yourusername/embedded-dev-tui&Date)

---

## 📬 Contact & Support

- 🐛 [Report a bug](https://github.com/yourusername/embedded-dev-tui/issues/new?template=bug_report.md)
- 💡 [Request a feature](https://github.com/yourusername/embedded-dev-tui/issues/new?template=feature_request.md)
- 💬 [Discussions](https://github.com/yourusername/embedded-dev-tui/discussions)
- 📧 Email: your.email@example.com

---

<div align="center">

**Made with ❤️ for the embedded development community**

If you found this helpful, please ⭐ star the repo!

[⬆ Back to Top](#-embedded-dev-tui)

</div>
