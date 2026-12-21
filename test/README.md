# Run the counter tests

Install Icarus Verilog, Python 3.11 and GNU Make. From the repository root, run the following commands.

```sh
python -m pip install -r test/requirements.txt
cd test
make clean
make
python -m cocotb_tools.check_results results.xml
```

The [testbench](tb.v) connects the counter to the [five cocotb tests](test.py). See the [Week 1 results](../docs/week1.md#rtl-verification) for the purpose of each test.

The [test workflow](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml) runs the same checks on GitHub. Download the `test-results` artifact to inspect the waveform `tb.fst` and the test results in `results.xml`.
