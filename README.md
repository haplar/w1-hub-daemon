# W1 Hub Button Daemon

Enable the **Start**, **Stop**, and **Macro** hub buttons on the Wraith W1 gaming mouse under Linux.

On Windows, the official W1 service intercepts vendor-specific HID reports from these buttons and translates them to actions like media play/pause. This daemon does the exact same thing on Linux -- no Wine or Windows service required.

## Features

- Auto-detects hub button presses from mouse HID reports
- Translates them to X11 media keys via `xdotool`
- Works on both **X11** and **Wayland** (with XWayland)
- Zero configuration required
- Low resource usage

## Requirements

- Linux with `hidraw` support
- Python 3.7+
- `xdotool` (`sudo apt install xdotool` or `sudo pacman -S xdotool`)
- Root access (or udev rule) for HID device access

## Installation

### 1. Install dependencies

```bash
# Debian/Ubuntu
sudo apt install xdotool

# Arch
sudo pacman -S xdotool

# Fedora
sudo dnf install xdotool
```

### 2. Clone and run

```bash
git clone https://github.com/wooooooooooooooop/w1-hub-daemon.git
cd w1-hub-daemon
sudo python3 w1-hub-daemon.py
```

### 3. (Optional) Install udev rule to avoid sudo

```bash
sudo cp 50-wraith-w1.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger
# Unplug and replug the mouse dongle
```

## Usage

### Run manually

```bash
sudo python3 w1-hub-daemon.py
```

Press **Ctrl+C** to stop.

### Run as a systemd service (auto-start on boot)

```bash
sudo tee /etc/systemd/system/w1-hub-daemon.service << 'EOF'
[Unit]
Description=W1 Mouse Hub Button Daemon
After=multi-user.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /usr/local/bin/w1-hub-daemon.py
Restart=always
Environment="DISPLAY=:0"

[Install]
WantedBy=multi-user.target
EOF

sudo cp w1-hub-daemon.py /usr/local/bin/
sudo systemctl daemon-reload
sudo systemctl enable --now w1-hub-daemon
```

## Default Button Mappings

| Button | Action | xdotool Key |
|--------|--------|-------------|
| **START** | Play/Pause | `XF86AudioPlay` |
| **STOP** | Previous Track | `XF86AudioPrev` |
| **MACRO** | Next Track | `XF86AudioNext` |

## Customizing Button Actions

Edit `w1-hub-daemon.py` and modify the `DEFAULT_ACTIONS` dictionary:

```python
DEFAULT_ACTIONS = {
    'start': 'XF86AudioPlay',
    'stop': 'XF86AudioPrev',
    'macro': 'XF86AudioNext',
}
```

Any `xdotool` key name works. Popular media keys:

| Key | Description |
|-----|-------------|
| `XF86AudioPlay` | Play/Pause |
| `XF86AudioPause` | Pause |
| `XF86AudioNext` | Next Track |
| `XF86AudioPrev` | Previous Track |
| `XF86AudioStop` | Stop |
| `XF86AudioRaiseVolume` | Volume Up |
| `XF86AudioLowerVolume` | Volume Down |
| `XF86AudioMute` | Mute |

You can also use regular keys like `a`, `Return`, `space`, `F1`, or modifiers like `Super_L` (Windows key), `Control_L`, `Alt_L`.

## How It Works

The W1 mouse sends vendor-specific HID reports through the `hidraw11` interface. When a hub button is pressed, an unsolicited status report is sent with:

- Byte 7 = `0x5a` (90) -- hub button marker
- Byte 8 = `0x01` (START), `0x80` (MACRO), or `0x00` (STOP)

The daemon monitors `hidraw11` for these reports and uses `xdotool` to inject the configured keypresses into the active display session.

## Troubleshooting

### "Failed to open /dev/hidraw11"

Run with `sudo`, or install the udev rule (see Installation step 3).

### "xdotool failed"

Make sure `xdotool` is installed and you're running the daemon in a graphical session. On Wayland, `xdotool` requires XWayland compatibility.

### Buttons not detected

Make sure no other process (like the Wine W1 service) is holding the HID device open:

```bash
ps aux | grep w1-service
# If running, kill it:
wineserver -k
```

## Related Projects

- [w1-linux-driver](https://github.com/wooooooooooooooop/w1-linux-driver) -- Native Linux CLI driver for Wraith W1 mouse settings

## License

MIT -- Reverse engineered for educational and interoperability purposes.
