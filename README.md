<a href="https://frank2350.com/"><img src="https://raw.githubusercontent.com/rh1tech/frank/master/.github/frank-banner.svg" alt="FRANK: small boards that run old computers and consoles. frank2350.com, rh1.tech, by Mikhail Matveev" width="100%"></a>

<p align="center"><a href="https://frank2350.com/"><b>frank2350.com</b></a> · <a href="https://frank2350.com/firmware">All firmware</a> · <a href="https://rh1.tech/">rh1.tech</a></p>

# FRANK OS

Official page: **[frank2350.com/os](https://frank2350.com/os)**

A desktop operating system for the RP2350 microcontroller: windows, a mouse, a file manager, a terminal and programs of its own, in 520 KB of SRAM.

It is built on FreeRTOS. The picture goes to HDMI or VGA, the keyboard and the mouse are USB or PS/2, and programs load from the SD card into PSRAM. Programs for [Murmulator OS 2](https://github.com/DnCraptor/murmulator-os2) run in its terminal.

![Desktop with file manager and terminal](images/screenshot1.png)

![Start menu and applications](images/screenshot2.png)

![Minesweeper](images/screenshot3.png)

## Features

- Windows 95-style desktop on a microcontroller: window management, menus, dialogs, multitasking
- Loads standalone ELF apps from SD card via a stable syscall table (binary-compatible across firmware updates)
- 16 programs: text editor, drawing program, games, music and video players, NES and ZX Spectrum emulators, BASIC, a web browser, network tools and more
- English and Russian interface
- Dual-core: Core 0 runs FreeRTOS (UI, input, apps), Core 1 draws the picture
- Hard fault recovery with crash dumps that survive warm resets

## Desktop Environment

### Window Manager
- Overlapping windows with title bars, borders, and minimize/maximize/close buttons
- Drag-to-move from title bar, resize from edges and corners
- Window states: normal, minimized, maximized, and fullscreen
- Z-order stacking with up to 16 simultaneous windows
- XOR-outline visual feedback during drag and resize
- System menu (Alt+Space) with Restore, Move, Size, Minimize, Maximize, Close

### Taskbar
- 28px taskbar at the bottom of the screen
- Start button for launching applications
- Task buttons for each open window
- System tray with clock display and volume slider popup

### Start Menu
- Scans `/fos/` on the SD card at boot and lists all discovered applications
- Displays 32x32 app icons with names
- Keyboard navigation with arrow keys
- Firmware submenu lists `.uf2` and `.m2p2` files from `/uf2/` on the SD card for direct flashing
- Right-click "Send to Desktop" on Programs items

### Desktop
- Configurable background color (16-color palette)
- Desktop shortcuts (up to 24) with right-click context menu
- Keyboard navigation: arrow keys to move between icons, Enter to launch
- Shortcuts persist across reboots via `/fos/desktop.dat`

### Alt+Tab Switcher
- Windows 95-style centered overlay showing 32x32 icons and window titles
- Cycles through all open windows sorted by z-order
- Includes minimized and suspended windows

### Menus and Dialogs
- Menu bars with up to 5 dropdown menus per window, 8 items each
- Alt+letter accelerators (Alt+F opens File menu, etc.)
- Right-click context menus
- Modal dialogs: message boxes (OK/Cancel/Yes/No), input dialogs
- File Open and Save dialogs with directory browsing and extension filters
- Find and Replace dialogs (modeless, Notepad-style)
- Run dialog (Win+R) with command history dropdown

### UI Controls
- Push buttons with Win95 raised/sunken bevel style
- Scrollbars (vertical and horizontal, 16px)
- Multi-line text areas with selection, undo, and up to 32 KB of text
- Checkboxes and radio groups
- Combobox dropdowns
- Sliders for numerical input
- Text fields with cursor and keyboard editing

### Mouse Cursors
- Arrow (default), resize N-S, resize E-W, resize NW-SE, resize NE-SW, hourglass (wait)
- Its own mouse cursors, drawn by `tools/mkcursors.py`
- Save-under overlay technique for flicker-free cursor movement

### Control Panel
Five applets, under Start > Settings > Control Panel:

| Applet | Settings |
|--------|----------|
| **Desktop** | Background color (16-color palette picker) |
| **System** | CPU frequency, PSRAM size, uptime, kernel info (read-only) |
| **Mouse** | Double-click speed (200-800ms slider with test area) |
| **Frequencies** | CPU clock (252/378/504 MHz), PSRAM clock (default/133/166 MHz) |
| **Language** | English or Russian |

All settings persist to `/fos/settings.dat` on the SD card.

## Command lines

There are two. **Terminal** (Win+T) has a few commands of its own and runs the programs in `/mos2/`:

| Command | Description |
|---------|-------------|
| `help` | List these commands |
| `ls`, `dir` | List a directory |
| `cd`, `pwd` | Change to a directory (full path); show the current one |
| `clear`, `cls` | Clear the screen |
| `free` | Show free memory |
| `mount` | Try the SD card again |
| `reboot` | Restart the board |

**PShell**, in the Programs menu, has more built in:

| Command | Description |
|---------|-------------|
| `ls`, `cd`, `mkdir` | List (`-a` for hidden files), change, create a directory |
| `cat`, `hex` | Show a file as text or as a hexdump (`-p` to paginate) |
| `cp`, `mv`, `rm` | Copy, rename, delete (`-r` for recursive) |
| `cc` | Compile and run a C source file |
| `vi` | Edit a file |
| `tar` | Pack and unpack tar archives |
| `status` | Space on the card |
| `clear`, `version`, `news`, `quit` | Clear the screen, version, what's new, leave |

## Applications

FRANK OS comes with 16 programs. Terminal is part of the system; the other 15 are files in `/fos/`:

### Terminal
VT100 terminal emulator with multiple concurrent instances, each running its own shell session. Supports 16-color text, cursor movement, SGR escape sequences, and a 70x20 character grid (80x30 in fullscreen with Alt+Enter). It has a few commands of its own and runs the Murmulator OS 2 programs in `/mos2/`: a two-panel file manager, file tools, Tiny BASIC, benchmarks and more.

### Notepad
Text editor with menu bar, clipboard, find/replace, and syntax highlighting. Supports C, C++, and INI highlighting modes. Includes a Dev menu for compiling and running C source files directly.

### Calculator
Simple calculator application with standard arithmetic operations. Button-driven interface styled after the classic Windows calculator.

### Paintbrush
MS Paint-style bitmap drawing application. Has 16 tools in a 2x8 toolbar grid: pencil, brush, eraser, fill, line, rectangle, ellipse, and selection tools. Cut/copy/paste, undo, image flip and invert, BMP file loading and saving. Sub-options panel for tool variants (line width, shape fill mode). File/Edit/Image/Help menu bar.

### Solitaire
Classic Klondike card game with Draw One and Draw Three modes. 45x60 pixel cards with suit symbols rendered as bitmap art. Proper cascading tableau, stock/waste pile, and four foundation piles.

### Minesweeper
Grid-based mine sweeper with three difficulty levels: Beginner (9x9, 10 mines), Intermediate (16x16, 40 mines), and Expert (30x16, 99 mines). Has a 7-segment timer, mine counter, and the smiley reset button.

### Digger
Port of the 1983 Windmill Software arcade game. Dig through levels collecting gold while avoiding monsters. Sprite-based rendering with level progression and score tracking.

### Dendy (NES Emulator)
NES emulator based on QuickNES, running in a dedicated fullscreen 320x240 8bpp video mode. Loads `.nes` ROM files from the SD card. Keyboard-mapped joypad with D-pad, A/B, Start/Select. Audio through the system mixer at 22050 Hz.

### ZX Spectrum 48K Emulator
Zilog Z80 emulation with an ARM Thumb-2 assembly dispatcher for real-time performance on RP2350. Loads TAP tape files from SD card. Emulates the Spectrum keyboard matrix, 48 KB RAM across 3 banks, and the original ROM.

### FrankAmp
WinAmp 2.x-style MP3 player. Playlist of up to 64 tracks with shuffle and repeat modes. Transport controls (play/pause/stop/next/previous), seek bar, volume slider, and 7-segment time display. Decodes MP3 via the Helix fixed-point decoder.

### Video Player
MPEG-1 video playback application. Plays `.mpg` files from the SD card with dithered 4bpp output, audio decoding, and transport controls. Uses SRAM bitstream windowing and scaled dequantization for real-time performance on RP2350.

### MMBasic
PicoMite BASIC interpreter running as a windowed GUI application. Supports traditional BASIC syntax with file I/O, graphics commands, and sound.

### PShell
A second command line, with a vi editor, a C compiler (`cc`) and tar built in.

### Manul
Text web browser for HTTP and HTTPS pages, over an ESP-01 module with [frank-netcard](https://github.com/rh1tech/frank-netcard).

### NetTools
Network tools for the same WiFi module.

### Kickstart
UF2 firmware launcher for loading and managing firmware files. Lists `.uf2` and `.m2p2` files from the SD card and flashes them to the RP2350's lower flash region for execution on next boot.

## File Manager (Navigator)

- Three view modes: large icons, small icons, and list view
- Toolbar with back, up, cut, copy, paste, and delete buttons
- Path history with 8 levels of back/forward navigation
- File operations: copy, cut, paste, delete, rename
- Scrollbar for large directories (up to 128 entries)
- Status bar showing file size and modification date
- File type associations — double-click opens files in the registered app
- "Open With" submenu for files with multiple registered handlers

## File Associations

Applications register the file extensions they handle via `.inf` metadata files. When a user opens a file (from the file manager or shell), FRANK OS finds the matching app and launches it with the file path. Up to 16 apps can register, each handling up to 8 extensions.

## Audio

- I2S stereo output via PIO with DMA ping-pong buffering
- 4 concurrent sound channels
- Volume control (5 levels, persisted in settings)
- Its own startup chime, made by `tools/mkchime.py`
- MP3 playback (Helix fixed-point decoder)
- MOD tracker playback (HxCMod)
- MIDI/OPL FM synthesis

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| **Win** (alone) | Toggle Start menu |
| **Win+T** | Open new terminal |
| **Win+E** | Open file manager |
| **Win+R** | Open Run dialog |
| **Alt+Tab** | Cycle between windows |
| **Alt+Space** | System menu (Restore, Move, Size, Minimize, Maximize, Close) |
| **Alt+F4** | Close focused window |
| **Alt+Enter** | Toggle fullscreen (terminal) |
| **Alt+Shift** | English or Russian keyboard (when the system is set to Russian) |
| **Alt+Letter** | Open menu (e.g. Alt+F for File) |

## Display

- **Desktop mode:** 640x480 at 60 Hz, 4-bit paletted (16 colors)
- **Fullscreen mode:** 320x240 at 60 Hz, 8-bit paletted (256 colors), for emulator apps
- **Output:** HDMI (a DVI signal, without sound) or VGA, through the RP2350's HSTX. Each has its own `.uf2`
- **Rendering:** Core 1 draws every line with DispHSTX
- The video mode changes during vblank, without losing the signal

## Supported Board

FRANK OS runs on boards with the M2 GPIO layout: [FRANK PGA, FRANK Oldskool and FRANK Mini](https://frank2350.com/hardware), and Murmulator 2.0.

- **MCU:** RP2350A or RP2350B
- **Flash:** 16 MB
- **PSRAM:** QSPI, found automatically. Without it the bigger programs do not fit
- **Video:** HDMI or VGA
- **Input:** USB or PS/2 keyboard and mouse
- **Storage:** SD card (SPI mode)
- **Audio:** I2S stereo
- **Network:** ESP-01 with frank-netcard (optional). Release 1.04 finds it on GPIO20/21, that is on FRANK Mini. The code after 1.04 uses GPIO38/39 (FRANK PGA and Oldskool) by default and lets you choose the pins in Start > Settings > Network

> **Note:** The M1 board layout is no longer supported. FRANK OS builds exclusively for the M2 GPIO layout.

## GPIO Pinout (M2 Layout)

### HDMI (HSTX)
| Signal | GPIO |
|--------|------|
| CLK-   | 12   |
| CLK+   | 13   |
| D0-    | 14   |
| D0+    | 15   |
| D1-    | 16   |
| D1+    | 17   |
| D2-    | 18   |
| D2+    | 19   |

The VGA version uses the same pins.

### PS/2 Keyboard
| Signal | GPIO |
|--------|------|
| CLK    | 2    |
| DATA   | 3    |

### PS/2 Mouse
| Signal | GPIO |
|--------|------|
| CLK    | 0    |
| DATA   | 1    |

### SD Card (SPI)
| Signal   | GPIO |
|----------|------|
| CLK      | 6    |
| CMD/MOSI | 7    |
| DAT0/MISO| 4    |
| DAT3/CS  | 5    |

### PSRAM (QSPI CS1)
| Package     | GPIO |
|-------------|------|
| RP2350A (QFN-60) | 8  |
| RP2350B (QFN-80) | 47 |

> Pin is auto-detected at runtime based on the RP2350 package variant.

### Audio
| Signal | GPIO |
|--------|------|
| I2S DATA | 9  |
| I2S BCLK | 10 |
| I2S LRCK | 11 |

## Architecture

FreeRTOS tasks on Core 0:

| Task | Priority | Description |
|------|----------|-------------|
| **USB** | Highest | USB keyboard and mouse; in a development build, the USB serial console |
| **Input** | 3 | Keyboard and mouse polling, event routing |
| **Compositor** | 2 | Window manager event dispatch and screen compositing |
| **Shell** (per terminal) | 1 | Command-line interpreter |
| **Network** | 1 | The ESP-01 module |
| **App** (per ELF) | -- | Standalone application task |

Core 1 runs the DispHSTX scanline renderer.

### Memory

- **520 KB SRAM** — FreeRTOS heap, framebuffer (150 KB), task stacks, window state, terminal buffers
- **16 MB flash** — FRANK OS occupies the top 1 MB (0x10F00000), user firmware can be flashed at offset 0 without overwriting the OS; sys_table at 0x10FFF000
- **PSRAM** (optional) — used for ELF application memory, auto-detected at boot

### ELF Application Model

Apps are standalone ARM ELF binaries compiled against `apps/api/frankos-app.h`. They call OS services through a sys_table, a fixed-address array of 500+ function pointers, so apps are binary-compatible across firmware versions without recompilation.

### Hard Fault Recovery

Crash dumps are saved to uninitialized SRAM and survive warm resets for post-mortem debugging.

## Building

### Prerequisites

1. [Raspberry Pi Pico SDK](https://github.com/raspberrypi/pico-sdk) (version 2.0+)
2. ARM GCC toolchain (`arm-none-eabi-gcc`)
3. CMake 3.13+
4. Python 3 (for icon tools)
5. `picotool` (for flashing)

```bash
export PICO_SDK_PATH=/path/to/pico-sdk
```

### Required Libraries (git submodules)

The following libraries are pulled automatically via `git clone --recursive` or `git submodule update --init --recursive`:

| Library | Path | Description |
|---------|------|-------------|
| [FreeRTOS-Kernel](https://github.com/raspberrypi/FreeRTOS-Kernel) | `lib/FreeRTOS-Kernel` | RTOS kernel (Raspberry Pi fork with RP2350 port) |
| [DispHSTX](https://github.com/Panda381/DispHSTX) | `lib/DispHSTX` | HDMI (DVI) and VGA output through the RP2350's HSTX |

Additional libraries in `lib/` (helix, hxcmod, opl) are bundled directly and do not require submodule init.

### Build Steps

```bash
# Clone with submodules (FreeRTOS-Kernel + DispHSTX):
git clone --recursive https://github.com/rh1tech/frank-os.git
cd frank-os

# If you already cloned without --recursive, fetch submodules separately:
git submodule update --init --recursive

# Set SDK path and build:
export PICO_SDK_PATH=/path/to/pico-sdk
./build.sh        # HDMI
./build.sh VGA    # VGA
```

`build.sh` makes a development build: its USB port is the debug console, so USB keyboards do not work in it. `./release.sh` builds the HDMI and VGA files with USB keyboards on.

### Flashing

```bash
./flash.sh                        # flash most recent build
./flash.sh path/to/firmware.elf   # flash specific file
```

### Building Apps

```bash
cd apps
./build_apps.sh
```

Compiled apps (binaries, `.inf` metadata, `.ico` icons) are placed directly in `sdcard/fos/`.

## SD Card Setup

1. Format an SD card as FAT32
2. Copy `fos` and `mos2` from `sdcard/` to the root of the card
3. Put the card in before you switch the board on

## Requirements

- FRANK PGA, FRANK Oldskool, FRANK Mini, or another board with the M2 pinout
- USB or PS/2 keyboard and mouse
- HDMI or VGA monitor
- FAT32-formatted SD card

## Documentation

See the [`docs/`](docs/) directory:

- [**Architecture**](docs/architecture.md) — system design, memory map, display pipeline, task model
- [**Building**](docs/building.md) — prerequisites, build steps, flashing, SD card setup
- [**App Development**](docs/app-development.md) — how to create apps, minimal example, drawing, events, menus, dialogs
- [**API Reference**](docs/api-reference.md) — complete sys_table index, data types, constants, all function signatures

## License

FRANK OS is licensed under the [GNU General Public License v3.0 or later](LICENSE).

Portions derived from Murmulator OS 2 by DnCraptor are used under the same license.

Third-party components retain their original licenses (MIT, BSD-3-Clause, ISC, Apache-2.0) as noted in their respective source files.

## Author

**Mikhail Matveev** <<xtreme@rh1.tech>>, [github.com/rh1tech/frank-os](https://github.com/rh1tech/frank-os)

## Acknowledgments

- **[Murmulator OS 2](https://github.com/DnCraptor/murmulator-os2)** by DnCraptor (GPL-3.0) — application loading, system table, shell, and POSIX compatibility layer
- **[FreeRTOS](https://github.com/FreeRTOS/FreeRTOS-Kernel)** by Amazon Web Services (MIT) — real-time kernel for task scheduling
- **[DispHSTX](https://github.com/Panda381/DispHSTX)** by Miroslav Nemecek (BSD-3-Clause) — display driver for the RP2350's HSTX
- **[FatFs](http://elm-chan.org/fsw/ff/)** by ChaN (BSD-style) — FAT filesystem for SD card access
- **[Pico SDK](https://github.com/raspberrypi/pico-sdk)** by Raspberry Pi Ltd. (BSD-3-Clause) — hardware abstraction for RP2350
- **Helix MP3 Decoder** (RealNetworks) — fixed-point MP3 decoding
- **Digger Remastered** by Andrew Jenner — port of the 1983 Windmill Software arcade game
- **[fMSX/Z80](https://fms.komkon.org/fMSX/)** by Marat Fayzullin — Z80 CPU emulation core
- **[QuickNES](https://github.com/kode54/QuickNES)** by Shay Green (blargg) — NES emulation core used in Dendy
