# First SKY130 build · simulation and layout results

[Source commit c1e970f](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/tree/c1e970f907a01d3d031eaf360122f9569eb65493) · [RTL log](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514089390/job/155864599566) · [Gate-level log](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514089411/job/155865607213) · [LibreLane log](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514089411/job/155864599418) · [Datasheet](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514089449)

The first build of `tt_um_mastanshaik_cmyk_counter` passed all five tests at RTL and again on the routed gate netlist. This record describes the linked source commit. For subsequent runs, the [Actions page](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions) lists each commit separately.

## Functional verification

| Test | RTL | Gate level | Simulated time per run |
| --- | --- | --- | ---: |
| Synchronous reset | Pass | Pass | 5,700 ns |
| Control priority | Pass | Pass | 8,700 ns |
| Wrap and zero | Pass | Pass | 11,700 ns |
| Every count and direction | Pass | Pass | 1,026,700 ns |
| Mixed sequence | Pass | Pass | 258,700 ns |
| **Total** | **5/5** | **5/5** | **1,311,500 ns** |

The simulations used Python 3.11 and cocotb 2.1.0. Icarus Verilog ran version 12.0 for RTL and 13.0 for the gate models. The exhaustive test loaded each initial count twice to exercise all 512 single-step transitions. The mixed sequence added 256 cycles with a fixed random seed.

## Physical results

| Output | Observed value | Source in the build log |
| --- | ---: | --- |
| Mapped cells | 92 | Yosys final statistics |
| D flip-flops | 9 | `sky130_fd_sc_hd__dfxtp_2` |
| Mapped cell area | 859.5744 µm² | Yosys chip area |
| Tile dimensions | 161.00 × 111.52 µm | OpenROAD floorplan |
| Core area | 16,493.318 µm² | OpenROAD IFP-0102 |
| Global placement utilisation | 6.041% | OpenROAD GPL-0019 |
| Final detailed route wire length | 2,271 µm | Last total wire length in the routing log |

Eight flip-flops store the count and one stores WRAP. ZERO comes from a comparison, so it does not need a tenth flip-flop. Synthesis area, placement utilisation and the GDS instance inventory are measured at different stages. The physical flow inserts buffers, clock cells, taps and fillers after synthesis.

## Timing and physical checks

The implementation target was 20 ns. The post-route checks reported no setup or hold violations. There was a **maximum slew warning** for `nom_ss_100C_1v60` and `max_ss_100C_1v60`. A signal can arrive before its deadline and still take longer than allowed to transition between logic levels.

The routing DRC, Magic DRC, LVS and antenna checks passed. The template disables the separate KLayout DRC step. A successful simulation and layout build alone do not establish fabrication readiness.

For review, open **GDS_logs** under the [physical design run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514089411). Inspect the post-route STA reports at the two flagged corners to identify the driver and its load before changing the buffering. Compare those results with the nominal corner. The configured clock period is a target and cannot establish a maximum frequency by itself.

## View the outputs

- [3D layout viewer](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/) and [2D layout render](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/gds_render.png) show the latest Pages deployment.
- [RTL test results](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514089390) contain the waveform and XML test results.
- [GDS artifacts](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514089411) include the original `tt_submission` archive, `gds_render`, `GDS_logs` and gate-level test results.

The waveform in [Week 1](week1.md) illustrates the control sequence. Builds with the trace exporter also provide a measured CSV in the test artifacts.
