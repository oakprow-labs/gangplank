<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# gangplank

gangplank is a small Python program that will make simple shapes with Open CASCADE (OCCT) and record what it finds for each: a `.brep` file, whether the shape is valid, its volume and its area. The tests of [rcad-kernel](https://github.com/oakprow-labs/rcad-kernel), a CAD kernel in Rust, will use the results as a second opinion.

**Status: nothing runs yet.** The repo holds the plan, the rules and the checks.

<p align="center">
  <a href="docs/PROGRESS.md">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/oakprow-labs/gangplank/main/docs/progress/map-light.svg">
      <img src="https://raw.githubusercontent.com/oakprow-labs/gangplank/main/docs/progress/map-dark.svg" alt="Progress map: one tile for each feature in docs/PROGRESS.md, coloured by its state" width="600">
    </picture>
  </a>
</p>

[Spec](docs/SPEC.md) · [Progress](docs/PROGRESS.md) · [Decisions](docs/adr/) · [Contributing](CONTRIBUTING.md)

## Licence

gangplank is under the GNU Lesser General Public License, version 2.1 only: see [LICENSE](LICENSE).

`SPDX-License-Identifier: LGPL-2.1-only`

Open CASCADE is a separate project with its own licence. It is not shipped here, and gangplank is not affiliated with it or endorsed by it.
