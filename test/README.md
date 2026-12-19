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
