# AE2 Lithography

**A photolithography production line for Applied Energistics 2.**

Build a fab, not a magic box: 13 single-block process benches, 4 assembleable multiblocks, 30 custom fluids, and 45 boards that upgrade your AE2 crafting CPUs.

| Content | Count |
|---|---|
| Items / fluids / recipes | 190 / 30 / 242 |
| Process benches / multiblocks | 13 / 4 |
| Lithography boards | 45 (15 families × Mk I–III) |

## How it plays

- **Split the line** — 13 benches, one per process step; each only runs recipes from its own step. Crystal growth, CMP, diffusion, resist coating, plasma etch, ion implantation, plating, metrology, PCB, and the three board stages.
- **Assemble the lithography machine** — I-LINE / DUV / EUV multiblocks built from casing, frames, optical table and projection column, with a load port, chemical inlet, energy inlet and product outlet. Ports only open once the shell is complete.
- **Run the fluids** — a Chemical Synthesizer multiblock makes resists, developers, etchants, slurries and plating baths.
- **Upgrade the network** — 45 boards slot into AE2 crafting CPUs; every mark raises CPU stats and lowers idle energy.

## Machine behaviour

- GUI with manual slots, 7 fluid tanks and a 100,000 FE buffer.
- Mekanism-style side config: 3×3 face grid, each face Off / Input / Output / Both, honoured by items, fluids and energy.
- Native auto-eject switch — no upgrade required.
- AE2 cards plus 6 modules; all six + Speed Card + Nether Star = **Creative Upgrade** (instant, zero energy).

## Compatibility

- Mekanism fluid pipes, tanks and cables work; chemical pipes can't move our fluids, use fluid pipes.
- JEI recipes grouped per bench; all capabilities are standard NeoForge.

## Requirements

Minecraft **1.21.1** · NeoForge **21.1.169+** · Applied Energistics 2 **19.2.0+** (required). Drop the jar into `mods` on client and server.
