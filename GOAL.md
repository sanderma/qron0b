# GOAL

## What
Build 1 or 2 wristwatches for personal use, with own electronics.
Preferred approach: buy an existing cheap watch and replace its electronics and display with a custom board. The donor gives the case, glass, buttons, strap and sealing.

## Why
The aim is to build a watch, not to finish one specific project. The qron0b work (firmware fixes, CNC case, build guide) showed that the case is the costly and risky part (≈ €132 of ≈ €190 per watch). A donor watch removes that part.

## Hard constraints
- 1 or 2 units, personal use, not for sale.
- No soldering by the user. The board comes fully assembled from the fab (JLCPCB or PCBWay). The user only swaps it into the donor watch and flashes the firmware without soldering (pogo-pin adapter or fab programming).
- Parts ordered from the Netherlands; show prices in euro, with source.
- Only checked facts in docs; if something cannot be checked, say why.
- Battery life: at least several months with normal use (target to be set per display type).

## Decisions
- Display: binary LEDs, like qron0b (chosen 2026-12-05).
- Donor: Casio A158WA, stainless steel (module 593, CR2016; chosen 2026-12-05). The board must also fit the F-91W (same module) for test fitting.

## Earlier work
The qron0b improvements stay in this repository (BUILD.md, COST.md, firmware fixes, cad/cnc/). They are a fallback, and the firmware is a base for the new board.
