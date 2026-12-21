# Counter verification

The [testbench](tb.v) connects `tt_um_mastanshaik_cmyk_counter` to [five cocotb tests](test.py). Both RTL and gate-level simulations use the same checks. The tests read only the wrapper pins, so changing internal signal names during synthesis does not affect the assertions.

## RTL simulation

Use Python 3.11 with the packages pinned in [requirements.txt](requirements.txt), Icarus Verilog and GNU Make. From the repository root, run the following commands.

```sh
python -m pip install -r test/requirements.txt
cd test
make clean
make
python -m cocotb_tools.check_results results.xml
```

The last command checks the XML for failing test cases. On GitHub, open the **test** workflow and download the **test-results** artifact to get the waveform and XML.

## Inspect the rollover

Open `tb.fst` in GTKWave or Surfer. Display the count and both UIO buses in hexadecimal. Find a pair of cycles where `uo_out` changes from `FF` to `00` with RUN high and DOWN low.

- At the crossing, `uio_out` is `C0` because both WRAP and ZERO are high.
- If paused at zero for the next edge, `uio_out` becomes `40`.
- A downward step from zero gives count `FF` and flags `80`.
- The direction mask `uio_oe` stays at `C0` throughout.

## Gate-level simulation

The **gl_test** job inside the **gds** workflow installs the matching PDK and copies the hardened netlist into the test directory. Its artifact is **gatelevel_test_results**. Compare the XML and waveform against the RTL run from the same commit.

For a local rerun, set `PDK_ROOT` to the directory containing the matching `sky130A` installation. Put the hardened Verilog netlist at `test/gate_level_netlist.v`. From inside `test`, run the following commands.

```sh
make clean
make -B GATES=yes
python -m cocotb_tools.check_results results.xml
```

The gate-level run checks logical behaviour with the cell models. Use the timing reports from the physical design flow for setup and hold analysis.

## Read the measured output

The `wrap_and_zero` test samples seven edges and writes `output/counter-trace.csv`. Search the RTL and gate-level logs for `TRACE edge=` to see the readings without downloading the waveform. The clock is 1 MHz. The time column records the sample time within the simulation, including earlier tests.

The gate job also runs [layout_report.py](layout_report.py) on the GDS from the same build. The report shows the top bounding box, instance counts, a sample cell and selected final LibreLane metrics. It includes physical-only cells in the instance inventory. Yosys reports the logic separately before placement.

To repeat the layout inspection from the test directory, extract the `tt_submission` artifact and give the script the directory containing the GDS and `stats` folder.

```sh
python layout_report.py ../tt_submission
```

Open `output/layout-report.txt` or the job log. The script uses KLayout to intersect the [SKY130 diffusion and polysilicon layers](https://skywater-pdk.readthedocs.io/en/main/rules/layers.html) and separates the resulting gate regions by n-well membership. The reported coordinates are local to the selected standard cell. Use the flow's LVS result for electrical connectivity.

## Reproduce the timing check

From `test/`, the commands below use only Python's standard library. The first runs the regression tests, including the original failing measurements. The second checks a saved extract from the repaired run.

```sh
python -m unittest -v test_timing
python check_timing.py ../docs/evidence/timing-after.csv
```

To see how a failure is reported, run the following command separately. It should exit with a nonzero status and identify the aggregate count of 11 and both affected slow corners.

```sh
python check_timing.py ../docs/evidence/timing-before.csv
```

The CSVs contain the seven checked metrics for the aggregate and each of nine corners. Their keys and values come from the [two workflow logs](../docs/results.md#how-the-slew-warning-was-resolved). The [checker](check_timing.py) requires finite, nonnegative setup and hold slack and zero violations for setup, hold, slew, capacitance and fanout. Missing measurements fail the check.

Both simulation jobs run the regression tests. The **gl_test** job also checks the freshly generated metrics from the current GDS build. To reproduce that step locally, unpack the matching `tt_submission` artifact at the repository root, then run this command from `test/`.

```sh
python check_timing.py ../tt_submission/stats/metrics.csv
```

For a new revision, keep the GDS, netlist, metrics and simulations from the same commit. The checked-in extracts document historical runs and never substitute for the current build's timing report.
