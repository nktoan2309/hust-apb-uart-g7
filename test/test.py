
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, Timer


@cocotb.test()
async def reset_idle(dut):

    # Bat thiet ke
    dut.ena.value = 1

    # ui_in mapping:
    # bit 0: UART RX = 1 (idle)
    # bit 1: CTS_n = 1
    # bit 2: SPI CS_n = 1 (inactive)
    # bit 3: SPI SCLK = 0
    # bit 4: SPI MOSI = 0
    dut.ui_in.value = 0x07

    dut.uio_in.value = 0

    # Reset active low
    dut.rst_n.value = 0

    # Clock 25 MHz = 40 ns
    cocotb.start_soon(
        Clock(dut.clk, 40, unit="ns").start()
    )

    # Giu reset 10 chu ky
    await ClockCycles(dut.clk, 10)

    # Nha reset
    dut.rst_n.value = 1

    # Cho mach on dinh
    await ClockCycles(dut.clk, 10)
    await Timer(1, unit="ns")

    outputs = int(dut.uo_out.value)
    uio_oe = int(dut.uio_oe.value)

    # UART TX o muc cao khi idle
    assert (outputs & 0x01) != 0, \
        "UART TX khong o muc idle"

    # RX_DONE = 0 sau reset
    assert (outputs & 0x10) == 0, \
        "RX_DONE khong bang 0"

    # Khong su dung bidirectional outputs
    assert uio_oe == 0, \
        "UIO_OE phai bang 0"

    dut._log.info("APB-UART reset/idle test PASS")
