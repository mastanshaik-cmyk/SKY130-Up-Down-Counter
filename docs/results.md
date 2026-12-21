# SKY130 counter verification and layout

**All five tests passed at RTL and at gate level.** The final maximum-slew count fell from 11 to 0. All nine timing corners meet setup and hold at a 20 ns target.

These measurements belong to [design revision 03df58f](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/tree/03df58f91a7e0876bd6435388c2016bf1691ab33). The [earlier build](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514704046/job/155867662959) used the same RTL. The [first build notes](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/blob/03df58f91a7e0876bd6435388c2016bf1691ab33/docs/results.md) preserve the original warning.

[RTL run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517318035/job/155874642727) · [Gate-level run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317968/job/155875891984) · [LibreLane run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317968/job/155874642078) · [Precheck](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317968/job/155875891970) · [Datasheet](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317993) · [Viewer deployment](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317968/job/155875892018)

## Functional results

| cocotb test | RTL | Gate level | Simulated time per run |
| --- | :---: | :---: | ---: |
| Synchronous reset | Pass | Pass | 5,700 ns |
| Control priority | Pass | Pass | 8,700 ns |
| Wrap and zero | Pass | Pass | 12,700 ns |
| Every count and direction | Pass | Pass | 1,026,700 ns |
| Mixed sequence | Pass | Pass | 258,700 ns |
| **Total** | **5/5** | **5/5** | **1,312,500 ns** |

The testbench ran with cocotb 2.1.0 and Icarus Verilog 12.0 for RTL and 13.0 for the gate netlist. Both runs checked all 512 one-step count transitions and 256 mixed cycles. The [pin samples](evidence/pin-trace.csv) match on all seven edges, including both rollovers. At 21,100 ns the counter reads 0 with both flags high. At 22,100 ns the count stays at 0 and WRAP clears.

[RTL log excerpt](evidence/rtl-simulation.txt) · [Gate-level log excerpt](evidence/gate-simulation.txt) · [Test cases and pinout](week1.md)

## How the slew warning was resolved

A setup check asks whether data arrives in time. A slew check limits how slowly a signal can change level. The [earlier run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50514704046/job/155867662959) passed setup and hold but reported **11 maximum-slew violations** at each of two slow corners. Both use 1.60 V and 100 °C. The count of 11 is the reported aggregate. The same nets can fail in multiple corners, so adding the two counts would overstate the evidence.

The [implementation changes](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/compare/e0ea01ffef7e45766f280031e1f495b9935ad9f3...03df58f91a7e0876bd6435388c2016bf1691ab33) excluded delay cells and the smallest `buf_1` and `clkbuf_1` drivers, limited fanout to six and set a 35% placement repair margin. A second repair pass after global routing used estimated wire parasitics and a 30% slew margin. The [build log](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317968/job/155874642078) shows both `repair_design` calls. The clock target stayed at 20 ns and the final report covers the same nine corners.

| Corner | Slew before | Slew after | Setup slack (ns) | Hold slack (ns) |
| --- | ---: | ---: | ---: | ---: |
| `nom_tt_025C_1v80` | 0 | 0 | +13.7899 | +0.3089 |
| `nom_ss_100C_1v60` | 11 | 0 | +11.7933 | +0.8417 |
| `nom_ff_n40C_1v95` | 0 | 0 | +14.5292 | +0.1196 |
| `min_tt_025C_1v80` | 0 | 0 | +13.8045 | +0.3063 |
| `min_ss_100C_1v60` | 0 | 0 | +11.8180 | +0.8371 |
| `min_ff_n40C_1v95` | 0 | 0 | +14.5394 | +0.1176 |
| `max_tt_025C_1v80` | 0 | 0 | +13.7755 | +0.3121 |
| `max_ss_100C_1v60` | 11 | 0 | +11.7707 | +0.8473 |
| `max_ff_n40C_1v95` | 0 | 0 | +14.5193 | +0.1219 |

The smallest setup slack is **+11.7707 ns** at the slow corner with maximum interconnect parasitics. The smallest hold slack is **+0.1176 ns** at the fast corner with minimum parasitics. These values come from the worst slack metrics (`__ws`). Total negative slack is zero for both checks. The gate simulation checks function at a 1 MHz demonstration clock. Static timing analysis checks the 50 MHz implementation target separately.

[Before metrics](evidence/timing-before.csv) · [After metrics](evidence/timing-after.csv) · [Full KLayout and LibreLane report](evidence/layout-report.txt)

## Area and routing

| Stage | Result |
| --- | --- |
| Yosys synthesis | 92 mapped cells, including 9 D flip-flops, occupying 859.5744 µm² |
| Floorplan | 161.00 × 111.52 µm tile, 16,493.318 µm² core |
| Global placement | 6.041% utilisation |
| Final standard cells | 344 instances including 225 taps, 1,345.04 µm², 8.155% core utilisation |
| KLayout inventory | 4,530 direct instances including 4,186 filler and decap cells |
| Detailed routing | 2,430 µm of wire and 870 vias |
| Final checks | 0 routing DRC, Magic DRC, LVS and antenna errors |

Eight flip-flops store the count and one stores WRAP. ZERO is combinational. Synthesis counts mapped logic before physical cells are added. The final 344 standard cells comprise 119 logic, buffer and tie instances plus 225 taps. The routed wire length increased from 2,271 to 2,430 µm as slew improved.

![Cell placement plotted from KLayout bounding boxes](evidence/placement.svg)

The plot uses all 119 cell bounding boxes from [the recorded GDS inspection](evidence/layout-report.txt). Its inset marks the plotted region on the full tile. Cell bounds can overlap at shared rails. Use the GDS render for routing and metal layers.

## Inspecting a NAND gate with KLayout

KLayout 0.30.14 found eight instances of `sky130_fd_sc_hd__nand2_2`. One spans (87.67, 105.84) to (90.35, 109.04) µm on the tile. Inside the cell, the [inspection script](../test/layout_report.py) intersects diffusion (65/20) with polysilicon (66/20), then splits the resulting gate regions by n-well (64/20).

| Cell-local measurement | Inside n-well | Outside n-well |
| --- | --- | --- |
| Gate crossings | 4 | 4 |
| First crossing x range | 0.395–0.545 µm | 0.395–0.545 µm |
| First crossing y range | 1.485–2.485 µm | 0.235–0.885 µm |

The two rows show where the p-channel and n-channel gate fingers lie. A drawn finger count alone cannot establish device connectivity. The separate LVS check matched the extracted layout and reference netlist.

### Scope of the checks

OpenROAD reported two floating nets during repair and five disconnected pins, of which zero were critical. The template disables the separate KLayout DRC and XOR steps. The zero counts above apply to the named checks. They are not a fabrication signoff.

## Reproduce the checks

1. Run the [RTL and gate-level commands](../test/README.md). The timing checker also works independently on the two CSV files above.
2. For the full layout and reports, open the [GDS run](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/runs/50517317968). Download `tt_submission` for the GDS, netlist and `stats/metrics.csv`, or `GDS_logs` for detailed reports.
3. In this run, open `runs/wokwi/56-openroad-stapostpnr/` and choose a corner. Inspect `max.rpt` for setup, `min.rpt` for hold, and `checks.rpt` and `violator_list.rpt` for constraint checks. The step number can change between flow versions.
4. The [3D viewer](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/), [rendered layout](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/gds_render.png) and [GDS download](https://mastanshaik-cmyk.github.io/SKY130-Up-Down-Counter/tinytapeout.gds) follow the latest Pages deployment. The files in `docs/evidence` preserve the measured revision even when Actions artifacts expire.
