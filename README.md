# 8-bit loadable up/down counter

[![RTL tests](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml/badge.svg?branch=main)](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml) [![Datasheet](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/docs.yaml/badge.svg?branch=main)](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/docs.yaml) [![GDS and gate-level tests](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/gds.yaml/badge.svg?branch=main)](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/gds.yaml)

**RTL to GDS · SkyWater SKY130 · Tiny Tapeout 1×1 · Shaik Mastan**

Load 254, count up twice, then pause. The counter shows **254 → 255 → 0 → 0**. The last two counts look the same, but only the first zero signals a rollover. This design provides a one-cycle **WRAP** output alongside a **ZERO** indicator so other logic can tell those cases apart.

[Measured results](docs/results.md) · [Week 1 notes](docs/week1.md) · [Datasheet](docs/info.md) · [Verilog](src/project.v) · [cocotb tests](test/test.py) · [3D layout](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/)

![Expected waveform showing increment, pause and decrement across zero](docs/counter-timing.svg)

## Data path

```mermaid
flowchart LR
    D["8-bit load data"] --> M{"Select next count"}
    A["Add or subtract 1"] --> M
    M --> Q["8-bit register"]
    Q --> A
    Q --> M
    Q --> O["COUNT and ZERO"]
    Q --> W["Boundary check"]
    W --> F["WRAP register"]
```

At each rising clock edge, reset has first priority. When selected, the counter can load a byte, step up or down, or hold. The [control table](docs/week1.md#what-happens-at-a-rising-edge) gives the exact priority and the expected result for each case.

| Pins | Role |
| --- | --- |
| `ui_in[7:0]` | Parallel load data |
| `uo_out[7:0]` | Current count |
| `uio[0]`, `uio[1]`, `uio[2]` | RUN, LOAD, DOWN |
| `uio[5:3]` | Unused inputs |
| `uio[6]`, `uio[7]` | ZERO, WRAP |
| `clk`, `rst_n`, `ena` | Rising-edge clock, synchronous active-low reset, project enable |

## Verify the design

The five tests check reset timing, competing controls, flag duration, every up/down transition and a repeatable mixed sequence. They use the same external pins for RTL and gate-level simulation.

For a local RTL run with Python 3.11, Icarus Verilog and GNU Make, start in the repository root.

```sh
python -m pip install -r test/requirements.txt
cd test
make -B
python -m cocotb_tools.check_results results.xml
```

See [the test guide](test/README.md) to inspect a waveform or run the gate-level netlist.

## SKY130 layout

[![Rendered GDS from the most recent Pages deployment](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/gds_render.png)](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/)

[Open the 3D viewer](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/) · [Download the GDS](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/tinytapeout.gds) · [Timing and area report](docs/results.md)

### Verified build

[Revision 03df58f](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/tree/03df58f91a7e0876bd6435388c2016bf1691ab33) passed **5/5 RTL tests and 5/5 gate-level tests**. The final maximum-slew count fell from 11 to 0 with the clock target held at 20 ns. Across nine corners, the smallest setup slack was +11.7707 ns and the smallest hold slack was +0.1176 ns.

| Synthesis | Routed design | Final checks |
| --- | --- | --- |
| 92 mapped cells, 9 flip-flops | 8.155% core utilisation, 2,430 µm routed wire | Zero routing DRC, Magic DRC, LVS and antenna errors |

[Pin samples from both simulations](docs/evidence/pin-trace.csv) · [Before and after timing](docs/results.md#how-the-slew-warning-was-resolved) · [KLayout output](docs/evidence/layout-report.txt)

![Cell positions from the verified GDS](docs/evidence/placement.svg)

The [KLayout inspection](docs/results.md#inspecting-a-nand-gate-with-klayout) locates one NAND cell and identifies its gate fingers using diffusion, polysilicon and n-well layers.

## Find the build results

Open [Actions](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions) and choose runs for the same commit.

| Workflow | Evidence |
| --- | --- |
| [test](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml) | Icarus RTL simulation, cocotb summary, waveform and XML |
| [docs](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/docs.yaml) | Tiny Tapeout metadata checks and generated datasheet |
| [gds](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/gds.yaml) | LibreLane layout, precheck, gate-level simulation and viewer deployment |

The [layout viewer](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/) shows the latest GitHub Pages deployment. Use the **gds** job summary and artifacts for the physical design reports.

## Project details

- Top module — `tt_um_mastanshaik_cmyk_counter`
- Nominal demonstration clock — 1 MHz
- Implementation target — 20 ns clock period in [the template configuration](src/config.json)
- Starting point — [Tiny Tapeout SKY130 Verilog template](https://github.com/TinyTapeout/ttsky-verilog-template)
- License — [Apache 2.0](LICENSE)
