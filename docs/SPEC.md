<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# gangplank spec

Status: proposal, 2026-12-24. **Nothing on this page is built yet.** [PROGRESS.md](PROGRESS.md) says what exists; the reasons are in [adr/](adr/).

## What it is for

gangplank is a small Python program that makes simple shapes of our own with Open CASCADE (OCCT) and writes down what OCCT finds: is the shape valid, what is its volume, what is its area. The tests of [rcad-kernel](https://github.com/oakprow-labs/rcad-kernel), a CAD kernel in Rust, will use the files and numbers as a second opinion. Where a formula gives the exact value, the formula decides, not OCCT.

## Command line

```
python3 -m gangplank shapes --out out
```

`shapes` makes every shape listed below; it is the only mode for now. The folder must be new or empty, so that two runs never mix. The exit status is 0 when every shape was written, 1 when one could not be made or written, and 2 for a wrong command line. A shape that OCCT finds invalid is a result, not an error. OCCT's own log output is thrown away.

## What it writes

- `<name>.brep` for each shape: the shape in OCCT's text format.
- `results.json`, one for each run:

```json
{
  "format": 1,
  "gangplank_commit": "0123456789abcdef0123456789abcdef01234567",
  "gangplank_changed": false,
  "occt_version": "8.0.2",
  "length_unit": "mm",
  "shapes": [
    {"name": "box", "file": "box.brep", "valid": true, "volume": 6000.0, "area": 2200.0}
  ]
}
```

- `volume` is the volume of the solids in the file, in mm³. `area` is the area of every face in the file, in mm².
- Numbers have a decimal point and as many digits as it takes to read back the same 64-bit value. Nothing is rounded. A number that is not finite stops the run.
- `gangplank_changed` is true when the run used files that were not committed.
- `format` goes up by one when a field changes its name or meaning.

## The first shapes

Lengths are in millimetres. Names are lower case with hyphens. A name always means the same shape; a changed shape gets a new name.

| Name | Shape | Volume | Area |
|---|---|---|---|
| `box` | 10 × 20 × 30 | 6000 | 2200 |
| `box-round-hole` | that box, with a hole of radius 3 through the middle of the 10 × 20 faces | 6000 − 270π | 2200 + 162π |
| `cylinder` | radius 5, height 20 | 500π | 250π |
| `cone` | base radius 3, height 4, pointed | 12π | 24π |
| `torus` | radius 10 to the middle of the tube, tube radius 3 | 180π² | 120π² |
| `spline-top` | a 10 × 10 block with a flat bottom and straight sides; the top is one cubic spline face with 4 × 4 control points, evenly spaced in x and y, with a mean height of 10 | 1000 | no simple formula |

The volumes and areas are worked by hand and show whether a run makes sense. They are not written to `results.json`.

## Repeating a run

- The repo will hold a list of the packages to install, by name and exact version. No package itself is in the repo.
- `results.json` records gangplank's commit and OCCT's version, so a file can be traced to what made it.
- The same commit and packages on the same kind of machine should give the same numbers. With other versions the last digits can change, so compare with a tolerance and not digit by digit.

## Where OCCT comes from

Whoever runs gangplank installs OCCT, with the Python package `ocp` from conda-forge ([ADR 0002](adr/0002-ocp-from-conda-forge.md)). OCCT is a separate project with its own licence. It is not in this repo, gangplank does not download it, and it never runs in CI ([ADR 0003](adr/0003-occt-stays-outside.md)). The code that calls OCCT is kept thin, so that the rest can be tested without it.

## Never in the repo

Anything taken from OCCT, `ocp`, VTK or FreeImage; CAD models, `.brep` files included; OCCT's log output; built programs, container images and bundles; code from rcad-kernel. The full list is in [CONTRIBUTING.md](../CONTRIBUTING.md).

## Out of scope

- Reading CAD files made by other programs, or converting between formats.
- A general way to use OCCT from Python: that is what `ocp` is.
- Deciding whether rcad-kernel is right. gangplank only writes files and numbers; rcad-kernel's tests compare them.
- Speed, drawings on screen, and a published package.
