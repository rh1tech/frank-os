# TinyUSB 0.21.0, from pico-speccy

From pico-speccy (drewpo28/pico-speccy) `external/tinyusb` at origin/main
712a87f5, itself TinyUSB 0.21.0 with its local patches: grep "PICO-SPEC" /
"PICO-SPECCY". Kept: `LICENSE`, `src/` (`src/portable` cut to `raspberrypi`
and `analog/max3421`, the only ones `hw/bsp/rp2040/family.cmake` names) and
`hw/bsp` (the Pico SDK's tinyusb glue includes `hw/bsp/family_support.cmake`).

What the patches give frank-sdk:
- `host/usbh.c`: a mask of active host controllers, so the native port
  (rhport 0) and PIO-USB (rhport 1) are both hosts (`FRANK_USB_HOST=both`,
  `drivers/input/usbhid/usb_hcd_router.c`); an enumeration watchdog, a STALL
  re-ask and a retry from the port reset for devices behind a hub
- `host/hub.c`: polling starts after bPwrOn2PwrGood + 100 ms
- `portable/raspberrypi/rp2040/hcd_rp2040.c`: compiled a second time, as
  `hcd_native_*`, by `usb_hcd_native_wrap.c`
- `portable/raspberrypi/rp2040/rp2040_usb.c`: a stale AVAILABLE in host mode
  is disarmed, not a panic
- `class/hid/hid_host.c`: GET_REPORT completes with the length received

frank-sdk's own: grep "frank-sdk":
- `portable/raspberrypi/rp2040/hcd_rp2040.c`: `hcd_rp2040_in_toggle()`: a
  silent pad asked on the other data toggle; `hcd_rp2040_in_listen()`: the same
  for every silent endpoint, off, for tests (docs/gotchas/usb-lost-ack-toggle.md);
  an aborted interrupt transfer takes its data toggle back; `hcd_rp2040_dump()`: the endpoints as
  the hardware has them
