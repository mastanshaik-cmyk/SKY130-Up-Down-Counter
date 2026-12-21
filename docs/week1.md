# Week 1 · Design for silicon

[Verilog](../src/project.v) · [Pin assignments](../info.yaml) · [Testbench](../test/tb.v) · [cocotb tests](../test/test.py)

## Design

The 8-bit counter stores a value from 0 to 255. On each rising edge of `clk`, a low `rst_n` clears both the count and WRAP. Asserting reset between rising edges leaves the stored value unchanged until the next rising edge.

With reset released, the counter holds when `ena` is low. When enabled, LOAD takes priority over RUN. If LOAD is low and RUN is high, DOWN selects whether to subtract or add one. Otherwise the counter holds.

The top module is `tt_um_mastanshaik_cmyk_counter`. The GitHub username uses a hyphen, which becomes an underscore in the Verilog identifier.

## Pinout

| Pin | Direction | Function |
| --- | --- | --- |
| `clk` | Input | Rising-edge clock |
| `rst_n` | Input | Synchronous active-low reset |
| `ena` | Input | Project enable |
| `ui_in[7:0]` | Input | Parallel load data, bit 0 is the least significant bit |
| `uo_out[7:0]` | Output | Current unsigned count |
| `uio[0]` | Input | RUN enables counting |
| `uio[1]` | Input | LOAD copies the input byte |
| `uio[2]` | Input | DOWN selects decrement when high and increment when low |
| `uio[5:3]` | Input | Unused |
| `uio[6]` | Output | ZERO is high while the count is zero |
| `uio[7]` | Output | WRAP is high for the cycle following a boundary crossing |

The direction mask `uio_oe = 8'hC0` enables only pins 6 and 7 as outputs.

## Example waveform

Load 254, count up twice, pause for one cycle, then count down twice.

![Expected count and flags across seven rising clock edges](counter-timing.svg)

The fourth edge changes the count from 255 to 0, so both ZERO and WRAP go high. The next edge holds the count at zero. ZERO stays high while WRAP clears. Counting down once from zero sets WRAP again and produces 255.

## RTL verification

[![RTL tests](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml/badge.svg?branch=main)](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml)

The [cocotb tests](../test/test.py) drive the [testbench](../test/tb.v) with a 1 MHz clock in Icarus Verilog. Inputs change on falling edges. The tests sample the outputs 200 ns after rising edges and check the count, flags and direction mask.

| Test | What it checks | Result |
| --- | --- | :---: |
| `synchronous_reset` | Load 165, assert reset between rising edges and check that the count clears only at the next rising edge, even with the project disabled. | Pass |
| `control_priority` | Check LOAD priority, pause, deselection and direction reversal. | Pass |
| `wrap_and_zero` | Check both rollovers, the duration of WRAP, loading zero and reset after a wrap. | Pass |
| `every_count_and_direction` | Load all 256 values and check both steps from each value, covering 512 transitions. | Pass |
| `mixed_sequence` | Compare 256 cycles with a Python counter model using random seed 130. | Pass |

**5 passed, 0 failed, 0 skipped.** Open the latest [test run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml) for the simulation log. The `test-results` artifact contains `results.xml` and the recorded waveform `tb.fst`.

## What I learned

A synchronous reset takes effect on a clock edge. Checking the count before and after that edge distinguishes it from an asynchronous reset. The rollover test also shows why an event flag and a level indicator behave differently when the counter pauses at zero.
