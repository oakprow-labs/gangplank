<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# 0002. OCCT is called through ocp from conda-forge

Status: proposed, 2026-12-24; accepted once the pull request that adds it is merged.

## Context
OCCT is a C++ library. gangplank needs a way to call it that somebody else keeps up to date.

## Decision
Use [`ocp`](https://github.com/CadQuery/OCP), the Python bindings made for CadQuery, from [conda-forge](https://anaconda.org/conda-forge/ocp). Its aims are thin bindings, all of OCCT's modules where practical, and quick updates for new OCCT releases. On conda-forge it follows OCCT 8.0.2 today and has OCCT as a separate package. The bindings are [under Apache-2.0](https://github.com/CadQuery/OCP#license), but their help texts come from OCCT's header files and still belong to OPEN CASCADE SAS, so no help text goes into this repo.

## Rejected
- [pythonocc-core](https://github.com/tpaviot/pythonocc-core): LGPL-3.0, and still on OCCT 8.0.1. It is the fallback.
- [opencascade-rs](https://github.com/bschwind/opencascade-rs), for Rust: it calls itself a major work in progress, and by default it compiles OCCT from source.

## Consequences
- gangplank is written in Python, and running it needs a conda environment.
- Revisit: if `ocp` stops following OCCT. Only the thin part that calls OCCT would change.
