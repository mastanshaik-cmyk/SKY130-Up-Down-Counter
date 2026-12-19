# SPDX-License-Identifier: Apache-2.0
"""Read a Tiny Tapeout GDS and its LibreLane metrics without altering the layout."""

import argparse
from collections import Counter
import csv
from importlib.metadata import version
from pathlib import Path

import klayout.db as db


def measure_cell(layout, cell):
    """Locate drawn gate crossings using the SKY130 layer map."""
    def region(number):
        idx = layout.find_layer(number, 20)
        if idx is None or idx < 0:
            return db.Region()
        return db.Region(cell.begin_shapes_rec(idx)).merged()

    well, active, poly = region(64), region(65), region(66)
    gates = (active & poly).merged()
    yield f"Cell inspected: {cell.name}"
    yield "Layer pairs: nwell 64/20, diffusion 65/20, polysilicon 66/20"
    for name, area in (("inside n-well", gates & well),
                       ("outside n-well", gates - well)):
        polygons = list(area.each())
        yield f"Gate crossings {name}: {len(polygons)}"
        for shape in polygons:
            b = shape.bbox()
            yield (f"  Cell-local gate box (um): "
                   f"{b.left * layout.dbu:.3f},{b.bottom * layout.dbu:.3f} to "
                   f"{b.right * layout.dbu:.3f},{b.top * layout.dbu:.3f}")


def inspect_layout(path):
    layout = db.Layout()
    layout.read(str(path))
    top = layout.cell(path.stem)
    if top is None:
        top = layout.top_cell()
    box = top.bbox()
    yield f"KLayout {version('klayout')}, GDS top: {top.name}"
    yield (f"Top bounding box (um): {box.width() * layout.dbu:.3f} x "
           f"{box.height() * layout.dbu:.3f}")
    yield f"GDS database unit (um): {layout.dbu}"
    counts = Counter()
    placed = []
    for inst in top.each_inst():
        master = layout.cell(inst.cell_index).name
        counts[master] += len(inst)
        if any(tag in master for tag in ("__fill_", "__decap_", "__tap")):
            continue
        b = inst.bbox()
        coords = (b.left, b.bottom, b.right, b.top)
        placed.append((master, *(round(c * layout.dbu, 3) for c in coords)))
    yield f"Direct GDS instances including physical-only cells: {sum(counts.values())}"
    yield f"Unique directly instantiated masters: {len(counts)}"
    for suffix in ("__inv_1", "__inv_2", "__nand2_1", "__nand2_2",
                   "__nor2_1", "__nor2_2", "__buf_1", "__buf_2"):
        name = next((n for n in counts if n.endswith(suffix)), None)
        if name:
            yield from measure_cell(layout, layout.cell(name))
            break
    yield "Instance inventory (includes fillers and taps)"
    for name, count in counts.most_common():
        yield f"{name} {count}"
    yield "Placed cell boxes in um, excluding filler, decap and tap cells"
    yield "master,left,bottom,right,top"
    for row in sorted(placed):
        yield ",".join(map(str, row))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path)
    args = parser.parse_args()
    gds, = args.submission.glob("*.gds")
    lines = list(inspect_layout(gds))
    metrics = args.submission / "stats" / "metrics.csv"
    if metrics.is_file():
        lines.append("LibreLane final metrics (original keys and values)")
        with metrics.open(newline="") as read_file:
            rows = csv.reader(read_file)
            for row in rows:
                if len(row) != 2:
                    continue
                key, value = row
                if key.startswith(("design__", "timing__", "route__", "clock__",
                                   "power__", "design_violations__", "route_violations__",
                                   "detailedroute__", "magic__", "klayout__",
                                   "antenna__", "netgen__", "ir__")):
                    lines.append(f"{key} = {value}")
    out = Path("output")
    out.mkdir(exist_ok=True)
    report = "\n".join(lines) + "\n"
    (out / "layout-report.txt").write_text(report, encoding="utf-8")
    print(report, end="")


if __name__ == "__main__":
    main()
