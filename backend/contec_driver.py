"""
CONTEC PIO-1616B(PCI Express) driver wrapper.

Real mode  : wraps cdio.dll via ctypes (CONTEC Windows DIO driver)
Mock mode  : logs to stdout — use when board is not present
"""

import ctypes
import logging

logger = logging.getLogger(__name__)


class ContecPIO:
    def __init__(self, mock: bool = False, device_name: bytes = b"DIO000"):
        self.mock = mock
        self._output_state = [False] * 16   # mirrors current output state
        self._input_state  = [False] * 16

        if mock:
            logger.info("[ContecPIO] Mock mode — hardware not used")
            return

        try:
            self.lib = ctypes.WinDLL(r"C:\Windows\System32\cdio.dll")
            self.id  = ctypes.c_short(0)
            ret = self.lib.DioInit(device_name, ctypes.byref(self.id))
            if ret != 0:
                raise RuntimeError(f"DioInit failed: error code {ret}")
            logger.info(f"[ContecPIO] Initialized — device_id={self.id.value}")
        except OSError as e:
            raise RuntimeError(
                "cdio.dll not found at C:\\Windows\\System32. Install CONTEC Windows DIO driver first.\n"
                "Set MOCK_DRIVER=true to run without hardware."
            ) from e

    # ── Output ──────────────────────────────────────────────────────────────

    def set_output(self, channel: int, value: bool):
        """Set a single output bit (channel 0-based)."""
        self._output_state[channel] = value
        if self.mock:
            state_str = " ".join(
                ("█" if v else "░") for v in self._output_state
            )
            logger.debug(f"[MOCK] CH{channel:02d}={'ON ' if value else 'OFF'} | {state_str}")
            return
        ret = self.lib.DioOutBit(self.id, ctypes.c_short(channel), ctypes.c_ubyte(int(value)))
        if ret != 0:
            logger.error(f"DioOutputBit(ch={channel}) error: {ret}")

    def set_output_byte(self, port: int, byte_val: int):
        """Set all 8 bits of one port at once (port 0 = CH0-7, port 1 = CH8-15)."""
        if self.mock:
            for i in range(8):
                self._output_state[port * 8 + i] = bool((byte_val >> i) & 1)
            logger.debug(f"[MOCK] PORT{port}=0x{byte_val:02X}")
            return
        ret = self.lib.DioOutByte(self.id, ctypes.c_short(port), ctypes.c_ubyte(byte_val))
        if ret != 0:
            logger.error(f"DioOutputByte(port={port}) error: {ret}")

    def set_all_outputs(self, states: list[bool]):
        """Set all 16 output channels at once (most efficient)."""
        assert len(states) == 16
        byte0 = sum(int(v) << i for i, v in enumerate(states[:8]))
        byte1 = sum(int(v) << i for i, v in enumerate(states[8:]))
        self.set_output_byte(0, byte0)
        self.set_output_byte(1, byte1)
        self._output_state = list(states)

    # ── Input ───────────────────────────────────────────────────────────────

    def get_input(self, channel: int) -> bool:
        """Read a single input bit (channel 0-based)."""
        if self.mock:
            return self._input_state[channel]
        result = ctypes.c_ubyte(0)
        ret = self.lib.DioInpBit(self.id, ctypes.c_short(channel), ctypes.byref(result))
        if ret != 0:
            logger.error(f"DioInputBit(ch={channel}) error: {ret}")
            return False
        return bool(result.value)

    def get_all_inputs(self) -> list[bool]:
        """Read all 16 input channels."""
        if self.mock:
            return list(self._input_state)
        results = []
        for ch in range(16):
            results.append(self.get_input(ch))
        return results

    # ── Utility ─────────────────────────────────────────────────────────────

    def get_output_state(self) -> list[bool]:
        return list(self._output_state)

    def close(self):
        if not self.mock:
            try:
                self.lib.DioExit(self.id)
            except Exception:
                pass
        logger.info("[ContecPIO] Closed")

    def __del__(self):
        self.close()
