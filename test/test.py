# SPDX-License-Identifier: Apache-2.0
"""Port-level tests for tt_um_mastanshaik_cmyk_counter in RTL and gate simulations."""

import csv
from pathlib import Path
import random

import cocotb
from cocotb.clock import Clock
from cocotb.utils import get_sim_time
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge, Timer


RUN = 0x01
LOAD = 0x02
DOWN = 0x04
ZERO = 0x40
WRAP = 0x80


def check_pins(dut, count, wrapped=False):
    """Check the complete output buses, including unused bits and directions."""
    expected = (ZERO if count == 0 else 0) | (WRAP if wrapped else 0)
    for signal, want in ((dut.uo_out, count), (dut.uio_out, expected),
                         (dut.uio_oe, ZERO | WRAP)):
        actual = signal.value
        assert actual.is_resolvable, f"{signal._name} contains X or Z: {actual}"
        assert int(actual) == want, (
            f"{signal._name}: expected 0x{want:02X}, got 0x{int(actual):02X}; "
            f"ui={dut.ui_in.value} uio={dut.uio_in.value} "
            f"ena={dut.ena.value} rst_n={dut.rst_n.value}"
        )


async def start(dut):
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    clock = Clock(dut.clk, 1, unit="us")
    clock.start(start_high=False)
    await ClockCycles(dut.clk, 3)
    await Timer(200, unit="ns")
    check_pins(dut, 0)


async def step(dut, control, data=0, enabled=1, rst_n=1):
    # Drive halfway between active edges and sample after gate delays settle.
    await FallingEdge(dut.clk)
    dut.ena.value = enabled
    dut.rst_n.value = rst_n
    dut.ui_in.value = data
    dut.uio_in.value = control
    await RisingEdge(dut.clk)
    await Timer(200, unit="ns")


@cocotb.test()
async def synchronous_reset(dut):
    """A reset asserted between edges cannot immediately change the count."""
    await start(dut)
    await step(dut, LOAD, 0xA5)
    check_pins(dut, 0xA5)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 0
    dut.ena.value = 0
    dut.ui_in.value = 0xFF
    dut.uio_in.value = LOAD | RUN
    await Timer(200, unit="ns")
    check_pins(dut, 0xA5)
    await RisingEdge(dut.clk)
    await Timer(200, unit="ns")
    check_pins(dut, 0)
    await step(dut, RUN)
    check_pins(dut, 1)


@cocotb.test()
async def control_priority(dut):
    """Load overrides run. Pause and deselection preserve the count."""
    await start(dut)
    await step(dut, LOAD | RUN | DOWN, 42)
    check_pins(dut, 42)
    await step(dut, DOWN, 99)
    check_pins(dut, 42)
    await step(dut, LOAD | RUN, 0xFF, enabled=0)
    check_pins(dut, 42)
    await step(dut, RUN, enabled=0)
    check_pins(dut, 42)
    await step(dut, RUN)
    check_pins(dut, 43)
    await step(dut, RUN | DOWN)
    check_pins(dut, 42)


@cocotb.test()
async def wrap_and_zero(dut):
    """Distinguish reaching zero, passing a boundary and loading zero."""
    await start(dut)
    # These rows drive the same seven edges as docs/week1.md.
    # The CSV and simulator log are sampled from the pins, not the predictions.
    sequence = [
        # operation, control, data, rst_n, expected count, expected wrap
        ("reset", 0, 0, 0, 0, False),
        ("load", LOAD, 254, 1, 254, False),
        ("up", RUN, 0, 1, 255, False),
        ("up", RUN, 0, 1, 0, True),
        ("hold", 0, 0, 1, 0, False),
        ("down", RUN | DOWN, 0, 1, 255, True),
        ("down", RUN | DOWN, 0, 1, 254, False),
    ]
    output = Path("output")
    output.mkdir(exist_ok=True)
    with (output / "counter-trace.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["edge", "time_ns", "operation", "rst_n", "ui_in",
                         "uio_in", "count", "zero", "wrap", "uio_oe"])
        for edge, row in enumerate(sequence, 1):
            label, ctrl, data, rst_n, expected, crossed = row
            await step(dut, ctrl, data, rst_n=rst_n)
            check_pins(dut, expected, wrapped=crossed)
            count = int(dut.uo_out.value)
            status = int(dut.uio_out.value)
            zero, wrap = (status >> 6) & 1, (status >> 7) & 1
            writer.writerow([edge, get_sim_time(unit="ns"), label,
                             int(dut.rst_n.value), int(dut.ui_in.value),
                             int(dut.uio_in.value), count, zero, wrap,
                             int(dut.uio_oe.value)])
            dut._log.info("TRACE edge=%d op=%s COUNT=%d ZERO=%d WRAP=%d",
                          edge, label, count, zero, wrap)
    # Loading zero and resetting a wrap event are separate corner cases.
    await step(dut, LOAD, 0)
    check_pins(dut, 0)
    await step(dut, RUN | DOWN)
    check_pins(dut, 255, wrapped=True)
    await step(dut, LOAD, 77, rst_n=0)
    check_pins(dut, 0)


@cocotb.test()
async def every_count_and_direction(dut):
    """Check all 256 loads and both arithmetic transitions from every value."""
    await start(dut)
    for value in range(256):
        for direction, delta in ((0, 1), (DOWN, -1)):
            await step(dut, LOAD, value)
            check_pins(dut, value)
            await step(dut, RUN | direction)
            carry, result = divmod(value + delta, 256)
            check_pins(dut, result, wrapped=(carry != 0))


@cocotb.test()
async def mixed_sequence(dut):
    """Compare 256 reproducible cycles with an integer reference model."""
    await start(dut)
    rng = random.Random(130)
    count = 0
    for cycle in range(256):
        data = rng.randrange(256)
        control = rng.randrange(256)  # Drive ignored input bits too.
        enabled = int(rng.randrange(4) != 0)
        rst_n = int(cycle % 53 != 0)
        await step(dut, control, data, enabled, rst_n)
        candidate = count
        if not rst_n:
            candidate = 0
        elif enabled and control & LOAD:
            candidate = data
        elif enabled and control & RUN:
            candidate += -1 if control & DOWN else 1
        count = candidate % 256
        check_pins(dut, count, wrapped=(candidate != count))
