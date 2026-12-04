# GOAL

## What
A step-by-step guide to physically build one working qron0b binary wristwatch from the files in this repository:
- Bill of materials (all parts, including parts the KiCad BOM omits: crystal, CR2032 holder, ISP header, battery, strap, filament).
- PCB order steps (which gerbers/zip to upload, board settings).
- Hand-assembly order and soldering notes for the parts on the board.
- First power-up checks, firmware flash (fuses + hex) through the ISP header.
- 3D-print and case assembly steps.
- Known pitfalls (the README warns about design flaws).

## Why
The README describes the product but does not tell a builder how to go from repo to a watch on the wrist.

## Hard constraints
- Use only facts from this repository or from cited datasheets/vendor pages. Mark anything unverified as "not verified".
- Do not change the PCB, CAD or firmware.
- The guide is a document for people (Markdown in the repo, `BUILD.md`), separate from this file.
- Hand soldering at hobby level (iron + hot air optional); no assembly-service dependency.
