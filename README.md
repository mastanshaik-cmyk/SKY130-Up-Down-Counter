# 8-bit loadable up/down counter

**Week 1 · Design for silicon · Tiny Tapeout SKY130 · Shaik Mastan**

[![RTL tests](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml/badge.svg?branch=main)](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/test.yaml) [![Documentation](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/docs.yaml/badge.svg?branch=main)](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/docs.yaml) [![GDS build](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/gds.yaml/badge.svg?branch=main)](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions/workflows/gds.yaml)

This Verilog counter loads an 8-bit value, counts up or down, and holds its value when paused. Reset is active low and synchronous. The ZERO output shows when the count is zero. WRAP marks the cycle when the count crosses from 255 to 0 or from 0 to 255.

The design fits one 1×1 Tiny Tapeout tile. The top module is `tt_um_mastanshaik_cmyk_counter`.

## Week 1 files

| File | Purpose |
| --- | --- |
| [docs/week1.md](docs/week1.md) | Pinout, example waveform and test results |
| [src/project.v](src/project.v) | Synthesizable counter RTL |
| [test/test.py](test/test.py) | Five cocotb tests |
| [info.yaml](info.yaml) | Module name, source file, tile size and pin assignments |
| [docs/info.md](docs/info.md) | Operating instructions for the Tiny Tapeout datasheet |

[Run the RTL tests](test/README.md) · [View GitHub Actions](https://github.com/mastanshaik-cmyk/SKY130-Up-Down-Counter/actions) · [Tiny Tapeout template](https://github.com/TinyTapeout/ttsky-verilog-template)
