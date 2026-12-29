# == DO NOT EDIT THE FOLLOWING LINES for the Raspberry Pi Pico VS Code Extension to work ==
if(WIN32)
    set(USERHOME $ENV{USERPROFILE})
else()
    set(USERHOME $ENV{HOME})
endif()
set(sdkVersion 2.2.0)
set(toolchainVersion 14_2_Rel1)
set(picotoolVersion 2.2.0)
set(picoVscode ${USERHOME}/.pico-sdk/cmake/pico-vscode.cmake)
if (EXISTS ${picoVscode})
    include(${picoVscode})
endif()
# ====================================================================================

cmake_minimum_required(VERSION 3.13)

set(PICO_BOARD frank_m2)
set(PICO_BOARD_HEADER_DIRS ${CMAKE_CURRENT_LIST_DIR}/boards)
set(PICO_PLATFORM rp2350-arm-s)

set(FREERTOS_KERNEL_PATH ${CMAKE_CURRENT_LIST_DIR}/lib/FreeRTOS-Kernel)

include(pico_sdk_import.cmake)
include(FreeRTOS_Kernel_import.cmake)

project(frankos C CXX ASM)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 20)

# TinyUSB from frank-sdk (its VENDORED.md): the Pico SDK's own host driver panics
# on a USB error, and goes deaf to a device after one lost ACK
set(PICO_TINYUSB_PATH ${CMAKE_CURRENT_LIST_DIR}/drivers/tinyusb)
pico_sdk_init()

# Tell FreeRTOS port where to find FreeRTOSConfig.h
set(FREERTOS_CONFIG_FILE_DIRECTORY ${CMAKE_CURRENT_LIST_DIR}/src CACHE STRING "")

# DispHSTX display driver (DVI via HSTX peripheral)
add_subdirectory(lib/DispHSTX DispHSTX)

# Unified PS/2 driver (keyboard + mouse)
add_subdirectory(drivers/ps2)

# FatFS filesystem library
add_subdirectory(drivers/fatfs)

# SD card SPI driver
include(drivers/sdcard/sdcard.cmake)

# PSRAM speed option (set to "" to disable PSRAM HW init; detection still runs)
set(PSRAM_SPEED "166" CACHE STRING "PSRAM max frequency in MHz (empty to disable HW init)")

# Flash chip max frequency
set(FLASH_SPEED "66" CACHE STRING "Flash chip max frequency in MHz")

# Collect MOS2 musl source files
file(GLOB MUSL_SRC "src/musl/*.c")

# Collect MOS2 posix.1 source files
file(GLOB POSIX_SRC "src/posix.1/*.c" "src/posix.1/sys/*.c")

# Main executable
add_executable(frankos
    # FRANK OS core
    src/main.c
    src/display.c
    src/keyboard.c
    src/font8x8.c
    src/font8x16.c
    src/gfx.c
    src/cursor.c
    src/window.c
    src/window_event.c
    src/window_draw.c
    src/theme.c
    src/sdcard_init.c
    src/font_ui.c
    src/font_ui_bold.c
    src/lang.c
    src/terminal.c
    src/shell.c
    src/menu.c
    src/taskbar.c
    src/startmenu.c
    src/sysmenu.c
    src/dialog.c
    src/dialog_icons.c
    src/file_dialog.c
    src/default_icon.c
    src/desktop_icon.c
    src/filemanager.c
    src/fn_icons.c
    src/clipboard.c
    src/controls.c
    src/find_dialog.c
    src/run_dialog.c
    src/swap.c
    src/alttab.c
    src/file_assoc.c
    src/desktop.c
    src/ico.c
    src/settings.c
    src/control_panel.c
    src/cp_icons.c
    src/serial.c
    src/netcard.c
    src/net_icons.c
    src/wifi_config.c
    src/network_settings.c
    src/rtc.c
    src/clock_app.c
    src/clock_icon.c

    # MOS2 core (copied from murmulator-os2)
    src/app.c
    src/cmd.c
    src/sys_table.c
    src/math-wrapper.c
    src/hooks.c
    src/overclock.c
    src/ram_page.c
    src/sound.c
    src/snd.c
    src/audio.c
    src/startup_sound.c
    src/startup_wav.S
    src/freertos_ext.c
    src/mos2_stubs.c

    # MOS2 POSIX / musl / obsd
    ${MUSL_SRC}
    ${POSIX_SRC}
    src/obsd/fts.c

    # PSRAM allocator (always compiled — returns NULL when no HW present)
    drivers/psram/psram.c
)

# Helix fixed-point MP3 decoder
add_subdirectory(lib/helix)

# HxCModPlayer MOD tracker decoder
add_subdirectory(lib/hxcmod)

# OPL FM synth + MIDI player
add_subdirectory(lib/opl)

# I2S audio PIO program (generates audio_i2s.pio.h)
add_subdirectory(drivers/audio)

# PIO UART for ESP-01 netcard (generates uart_tx.pio.h, uart_rx.pio.h)
add_subdirectory(drivers/uart_pio)

# USB HID Host driver (keyboard + mouse via USB)
add_subdirectory(drivers/usbhid)
target_include_directories(frankos PRIVATE
    ${CMAKE_CURRENT_LIST_DIR}/src
    ${CMAKE_CURRENT_LIST_DIR}/drivers/ps2
    ${CMAKE_CURRENT_LIST_DIR}/drivers/fatfs
    ${CMAKE_CURRENT_LIST_DIR}/drivers/psram
    ${CMAKE_CURRENT_LIST_DIR}/drivers/uart_pio
    ${CMAKE_CURRENT_LIST_DIR}/src/posix.1/include
    ${CMAKE_CURRENT_LIST_DIR}/src/musl/include
    ${CMAKE_CURRENT_LIST_DIR}/src/musl/internal
    ${CMAKE_CURRENT_LIST_DIR}/src/obsd/include
)

# PSRAM HW init (only when PSRAM_SPEED is set)
if(PSRAM_SPEED)
    target_sources(frankos PRIVATE drivers/psram/psram_init.c)
    target_compile_definitions(frankos PRIVATE PSRAM_MAX_FREQ_MHZ=${PSRAM_SPEED})
endif()

# Flash max frequency define (used by set_flash_timings in main.c)
if(FLASH_SPEED)
    target_compile_definitions(frankos PRIVATE FLASH_MAX_FREQ_MHZ=${FLASH_SPEED})
endif()

# Force-include our DispHSTX config so the library sees it before its own _config.h
target_compile_options(frankos PRIVATE -include ${CMAKE_CURRENT_LIST_DIR}/src/config.h)

# MOS2 code uses int↔ptr casts extensively; relax these warnings
target_compile_options(frankos PRIVATE
    -Wno-int-conversion
    -Wno-incompatible-pointer-types
    -Wno-discarded-qualifiers
    -Wno-pointer-sign
    -Wno-implicit-function-declaration
)

# Read version from version.txt ("major minor" format)
file(STRINGS "${CMAKE_CURRENT_LIST_DIR}/version.txt" _VERSION_LINE)
list(GET _VERSION_LINE 0 _VERSION_LINE)
string(REPLACE " " ";" _VERSION_PARTS "${_VERSION_LINE}")
list(GET _VERSION_PARTS 0 FRANK_VER_MAJOR)
list(GET _VERSION_PARTS 1 FRANK_VER_MINOR)
if(FRANK_VER_MINOR LESS 10)
    set(FRANK_VERSION_STR "${FRANK_VER_MAJOR}.0${FRANK_VER_MINOR}")
else()
    set(FRANK_VERSION_STR "${FRANK_VER_MAJOR}.${FRANK_VER_MINOR}")
endif()

# Display output: DVI (default) or VGA
set(FRANK_DISPLAY "DVI" CACHE STRING "Display output: DVI or VGA")
if(FRANK_DISPLAY STREQUAL "VGA")
    set(FRANK_DISPLAY_DEFS FRANK_DISPLAY_VGA=1)
endif()

# MOS2 compile definitions
target_compile_definitions(frankos PRIVATE
    FRANK_VERSION_STR="${FRANK_VERSION_STR}"
    ${FRANK_DISPLAY_DEFS}
    FIRMWARE_OFFSET=256
    M_API_VERSION=28
    MIN_API_VERSION=14
    RESERVED_RAM=512
    PICO_HEAP_SIZE=0x400
    OS_FLASH_SIZE=256
    OVERCLOCKING=378
    I2S_SOUND=1
)

target_link_libraries(frankos
    DispHSTX
    ps2_driver
    sdcard
    usbhid
    helix
    hxcmod
    opl
    pico_stdlib
    pico_multicore
    hardware_clocks
    hardware_gpio
    hardware_spi
    hardware_pio
    hardware_dma
    hardware_flash
    hardware_watchdog
    FreeRTOS-Kernel-Heap4
)

# Custom linker script: OS code at top of 16MB flash (0x10F00000),
# sys_table at 0x10FFF000, ZERO_BLOCK at 0x10EFF000.
configure_file(${CMAKE_CURRENT_LIST_DIR}/memmap.ld.in ${CMAKE_BINARY_DIR}/memmap.ld @ONLY)
pico_set_linker_script(frankos ${CMAKE_BINARY_DIR}/memmap.ld)
target_link_options(frankos PRIVATE
    -Wl,--undefined=sys_table_ptrs
)

# USB HID Host uses the USB port — disable CDC stdio, use UART instead
if(USB_HID_ENABLED)
    pico_enable_stdio_usb(frankos 0)
    pico_enable_stdio_uart(frankos 1)
else()
    pico_enable_stdio_usb(frankos 1)
    pico_enable_stdio_uart(frankos 0)
endif()

pico_add_extra_outputs(frankos)
