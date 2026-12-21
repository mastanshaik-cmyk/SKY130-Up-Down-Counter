# Week 1 · Design for silicon

[Project overview](../README.md) · [Verilog](../src/project.v) · [Tests](../test/test.py) · [Pin metadata](../info.yaml)

## What the block does

The design is an 8-bit up/down counter with parallel load. Its count ranges from 0 to 255. A separate output records when a step crosses either boundary. This makes it possible to distinguish a counter that was loaded with zero from one that just rolled over.

The Tiny Tapeout module is `tt_um_mastanshaik_cmyk_counter`. The GitHub handle `mastanshaik-cmyk` uses a hyphen, which becomes an underscore in the Verilog identifier. The same module name appears in the RTL, the testbench instance and the project metadata. The wrapper that cocotb drives is called `tb`.

## Pinout

| Port | Direction at the chip | Function |
| --- | --- | --- |
| `clk` | Input | Rising edge updates the registers |
| `rst_n` | Input | Active-low synchronous reset |
| `ena` | Input | Selects the project. A low value holds the count and clears WRAP on the next rising edge |
| `ui_in[7:0]` | Input | Eight-bit load value, bit 0 is the least significant bit |
| `uo_out[7:0]` | Output | Unsigned count, bit 0 is the least significant bit |
| `uio[0]` | Input | RUN enables a step |
| `uio[1]` | Input | LOAD copies the input byte |
| `uio[2]` | Input | DOWN selects subtraction when high and addition when low |
| `uio[5:3]` | Input | Unused |
| `uio[6]` | Output | ZERO indicates a count of 0 |
| `uio[7]` | Output | WRAP indicates a boundary crossing on the last edge |

The direction mask `uio_oe = 8'hC0` enables only the two status outputs. Bits 5 through 0 of `uio_out` are tied low. The chip does not drive those pads.

## What happens at a rising edge

Apply the first matching row. The current count is **Q**.

| Priority | Condition | Next count | Next WRAP |
| ---: | --- | --- | --- |
| 1 | Reset low | 0 | 0 |
| 2 | Project disabled | Q | 0 |
| 3 | LOAD high | Input byte | 0 |
| 4 | RUN low | Q | 0 |
| 5 | DOWN high | (Q − 1) modulo 256 | 1 only for Q = 0 |
| 6 | Otherwise | (Q + 1) modulo 256 | 1 only for Q = 255 |

The clocked block uses nonblocking assignments. Both the arithmetic and the boundary comparison read the old count. A missing assignment to the count in a clocked branch means the flip-flops retain their value. WRAP defaults to zero on every non-reset edge and is set again only by a crossing. ZERO is a combinational comparison with the stored count.

## Example to reproduce

With `ena = 1`, apply the controls below before each rising edge. The control column lists `DOWN LOAD RUN` in that order. Read the outputs after each edge.

| Edge | Reset pin | Control | Load data | Count | ZERO | WRAP |
| ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 000 | 0 | 0 | 1 | 0 |
| 2 | 1 | 010 | 254 | 254 | 0 | 0 |
| 3 | 1 | 001 | 0 | 255 | 0 | 0 |
| 4 | 1 | 001 | 0 | 0 | 1 | 1 |
| 5 | 1 | 000 | 0 | 0 | 1 | 0 |
| 6 | 1 | 101 | 0 | 255 | 0 | 1 |
| 7 | 1 | 101 | 0 | 254 | 0 | 0 |

![Expected timing for the seven rising edges](counter-timing.svg)

Edges 4 and 5 have the same count. The change in WRAP shows that the counter crossed a boundary on edge 4 and held its position on edge 5.

## Verification plan

The [cocotb suite](../test/test.py) observes only the external ports, so the same tests can check the RTL and the gate netlist. Each check compares all three output buses and rejects unknown or high-impedance values. The clock period is 1 microsecond. Inputs change on falling edges and outputs are sampled 200 ns after rising edges to allow the simulated gates to settle.

| Test | What it checks |
| --- | --- |
| `synchronous_reset` | Load 165 and assert reset between edges. The old value must persist until the next rising edge. Reset overrides deselection and the count restarts at 1. |
| `control_priority` | LOAD wins over RUN and DOWN. Pause and deselection hold the count. Reversing direction returns to the starting value. |
| `wrap_and_zero` | Check both rollovers, pulse clearing on pause and continued counting, loading zero and resetting during an active wrap. |
| `every_count_and_direction` | Reload each byte before stepping up and down. Check all 512 arithmetic transitions with Python integer division and remainder. |
| `mixed_sequence` | Compare 256 cycles to a reference model with seed 130, including resets, deselection and changes to unused inputs. |

## Three points for a design review

- **Synchronous reset.** Only `posedge clk` appears in the sensitivity list. Pulling reset low between two rising edges cannot immediately change the stored count. The first test checks both sides of the edge.
- **Python and simulation time.** Calling `await RisingEdge(dut.clk)` suspends the test until the simulator sees the next active edge. An additional timer lets the updated register outputs reach the pins. The test reads the result before the next falling edge.
- **Git and reproducibility.** A commit records the RTL, tests and metadata together. Pushing that commit starts the configured GitHub workflows. Use the same commit ID to compare the source, RTL waveform and hardened netlist.

## Week 1 results

[Design revision 03df58f](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/tree/03df58f91a7e0876bd6435388c2016bf1691ab33) passed all five tests in both simulations. The seven measured samples match the table above. The two consecutive zero counts illustrate why ZERO and WRAP need separate outputs.

| Check | Result | Evidence |
| --- | --- | --- |
| Icarus RTL and cocotb | 5 passed, 0 failed, 0 skipped | [Test job](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517318035/job/155874642727) · [Saved output](evidence/rtl-simulation.txt) |
| Gate-level simulation | 5 passed, 0 failed, 0 skipped | [Gate job](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317968/job/155875891984) · [Saved output](evidence/gate-simulation.txt) |
| Pin values | RTL and gate outputs agree on all seven samples | [Measured CSV](evidence/pin-trace.csv) |
| Metadata and datasheet | Passed | [Docs run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317993) |
| LibreLane and Tiny Tapeout precheck | Passed | [GDS run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317968) · [Timing and layout results](results.md) |

### Layout image

[![Routed SKY130 counter tile from the latest GitHub Pages deployment](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/gds_render.png)](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/)

The image above links to the latest interactive viewer. The [placement map for 03df58f](evidence/placement.svg) highlights the nine flip-flops in the verified design. Eight store the count and the ninth stores WRAP.

### How to verify the result

Open the **test** run and download `test-results` for `results.xml`, `tb.fst` and the sampled CSV. In the waveform, compare `uo_out` and `uio_out` around 21.1 µs and 22.1 µs. The count remains zero while the flag byte changes from `C0` to `40`. Compare the same signals in `gatelevel_test_results` from the matching **gds** run.

The 1 MHz reference clock in [info.yaml](../info.yaml) is the demonstration clock. The 20 ns period in [src/config.json](../src/config.json) specifies a 50 MHz implementation target. Neither value establishes the maximum operating frequency.
