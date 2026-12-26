# AE2 Lithography · AE2 光刻工艺

**English:** A full photolithography production line add-on for Applied Energistics 2. Mine rare crystal ores, refine them through a long ore chain, grow silicon into wafers, lithograph dies and PCBs, upgrade 15 families of AE2 machines board by board, and build a standalone crafting CPU — ending in the Crafting Element.

**中文:** 一个面向 Applied Energistics 2 的完整光刻产线附属模组。开采稀有晶石矿、经一长串粗矿链精炼，硅料拉成晶圆再光刻出裸片与电路板，逐级升级 15 类 AE2 机器主板，搭建独立合成 CPU，最终合成创造元件。

---

## Content at a Glance / 内容规模

| Content / 项目 | Count / 数量 |
|---|---|
| Items / 物品 | **214** regular + **51** block items / 214 常规 + 51 方块物品 |
| Custom fluids / 自定义流体 | **30** |
| Recipes / 配方 | **266** (123 lithography · 30 chemical · 113 crafting) / 123 光刻 · 30 化学品 · 113 工作台 |
| Process benches / 工序工艺站 | **13** single-block / 13 台单方块 |
| Multiblocks / 多方块机器 | **4** (Chemical Synthesizer, I-LINE / DUV / EUV lithography) |
| Lithography boards / 光刻主板 | **45** (15 families × Mk.I / II / III) / 15 家族 × 三代 |
| Ores / 矿石 | **5** (overworld, deepslate, Nether, abyss, End) / 主世界、深板岩、下界、深渊、末地 |
| Tools / 工具 | **5** (pickaxe, axe, shovel, hoe, sword) / 镐、斧、锹、锄、剑 |
| Upgrade modules / 升级模块 | **6** + Creative Upgrade / 6 种模块 + 创造升级 |
| Crafting CPU blocks / 合成 CPU 方块 | **10** (core / parallel / memory ×3 + monitor) |

## Progression / 进阶路线

**English**

1. **Mine the ores** — five rare crystal ores across the overworld, deepslate, Nether, abyss and End. Raw ore goes through crushing → concentrate → refining → ingot → precision component along a long chain.
2. **Silicon to wafers to dies** — grow and polish silicon into wafers, run them through coating, exposure, etch, implant and plating, then cut logic, memory, photonic, quantum and accelerator dies and PCBs.
3. **Board generations** — for each of the 15 AE2 machine families, build the board Mk.I → Mk.II → Mk.III on the matching benches and lithography machines.
4. **Standalone crafting CPU** — assemble core, parallel and memory arrays in three tiers plus a monitor; build it as a solid cuboid like an AE2 CPU and mix it with native AE2 cells.
5. **Upgrade modules** — six modules tune speed, parallel count, power draw, fluid use, buffer size and yield; combine them into the **Creative Upgrade** (instant processing, zero energy).
6. **End game** — on the T3 EUV line, fuse every Mk.III board, the Creative Upgrade, top-tier parallel and memory arrays, late-game dies and components into the **Crafting Element**, the ultimate goal of the mod. The included guide book opens with a full hierarchy tree of this crafting route.

**中文**

1. **开采矿石**——主世界、深板岩、下界、深渊、末地共 5 种稀有晶石矿；粗矿经破碎 → 精矿 → 精炼 → 锭 → 精密构件的长链处理。
2. **硅料到晶圆到裸片**——硅料生长抛光成晶圆，依次过匀胶、曝光、刻蚀、注入、电镀，切出逻辑、存储、光子、量子、加速裸片与电路板。
3. **主板升级**——15 类 AE2 机器家族各自在对应工艺站与光刻机上把主板从 Mk.I 做到 Mk.II、Mk.III。
4. **独立合成 CPU**——核心、并行阵列、存储阵列各三代加监视器，像 AE2 合成 CPU 一样摆成长方体，可与原生 AE2 单元混搭。
5. **升级模块**——六种模块调节速度、并行数、耗电、节流、扩容与富集；集齐合成**创造升级**（瞬间完成、耗电归零）。
6. **终局**——在 T3 EUV 产线上，用全部 Mk.III 主板、创造升级、顶级并行/存储阵列、高阶裸片与构件合成**创造元件**，即本模组的终极目标；自带引导书首页就是这棵合成路线层级树。

## Machine Behaviour / 机器行为

**English**

- **13 process benches**, one per step (crystal growth, CMP, diffusion, spin coating, plasma etch, ion implantation, plating, metrology, PCB line, board placement, laminating, sealing, assembly); each only runs recipes from its own step.
- **4 multiblocks** must be built to the blueprint — a standalone controller does nothing: Chemical Synthesizer, I-LINE, DUV and EUV lithography machines. The optical line sits inside an open chamber sealed by observation windows and a roof skylight.
- **GUI**: manual slots, fluid tanks, an FE buffer, progress and energy bars; AE2 terminals can insert and extract directly.
- **Mekanism-style side config**: each of the six faces is Off / Input / Output / Both, honoured by items, fluids and energy.
- **Native auto-eject switch** — no upgrade required; faces and automation follow the config.
- **AE2 cards** (speed, energy, capacity, redstone) plus the six mod modules and the Creative Upgrade.

**中文**

- **13 台工序工艺站**，一站一道工序（单晶生长、CMP 抛光、扩散、匀胶、等离子刻蚀、离子注入、电镀、量测、PCB 线、贴片、层压、封测、装配），各站只跑自己工序的配方。
- **4 台多方块机器**必须按图纸搭建，单独放控制器不工作：化学品合成机、I-LINE、DUV、EUV 光刻机；光学产线在封闭腔体内，靠观察窗与屋顶天窗透光可见。
- **GUI**：手动槽位、流体罐、FE 缓冲、进度条与能量条，AE2 终端可直接抽插。
- **Mek 式面配置**：六个面各自独立设为关 / 输入 / 输出 / 双向，物品、流体、能量都按此拦截。
- **原生自动弹出开关**，无需升级；各面与自动化均遵循面配置。
- 支持 AE2 卡（速度、能量、容量、红石）以及六种本模组模块与创造升级。

## Independent Crafting CPU / 独立合成 CPU

**English** A standalone upper-tier replacement for the AE2 crafting CPU, built from its own blocks, without modifying or depending on AE2 blocks:

| Block / 方块 | Role / 作用 | Values / 数值 |
|---|---|---|
| Crafting Core Mk.I/II/III / 合成核心 | Task controller, global speed multiplier / 任务主控、全局加速 | 64K / 256K / 1M bytes; 4 / 8 / 12 threads; ×2 / ×3 / ×4 |
| Parallel Array Mk.I/II/III / 并行阵列 | Co-processor threads / 协处理线程 | 10 / 13 / 16 threads per block (native AE2 = 1) |
| Memory Array Mk.I/II/III / 存储阵列 | Crafting buffer / 合成缓存 | 4M / 16M / 64M bytes per block |
| Process Monitor / 工艺监视器 | Shows the running job / 显示当前任务 | — |

Multipliers only apply to CPUs containing a lithography core; native AE2 CPU numbers are unchanged. Mk.II / III can be upgraded in the lithography machine from the lower tier, no rebuild needed.

**中文** 一套独立于 AE2 原生 CPU 的上位方块，不改动、不依附 AE2 方块：核心提供全局加速，并行阵列提供协处理线程，存储阵列做合成缓存，监视器显示任务。加速倍率只对含光刻核心的 CPU 生效，原生 AE2 CPU 数值不变；Mk.II/III 可用低一级方块在光刻机升级，无需拆机重建。

## Tools / 工具

**English** A full lithonite tool set — pickaxe, axe, shovel, hoe, sword — built from refined lithonite; the pickaxe breaks obsidian in one hit.

**中文** 一整套光刻晶石工具：镐、斧、锹、锄、剑，由精炼晶石制成；镐子可一敲碎黑曜石。

## Compatibility / 兼容

- Standard NeoForge capabilities (`IItemHandler`, `IFluidHandler`, `IEnergyStorage`): AE2 buses and Mekanism pipes / cables / tanks attach directly.
- Mekanism fluid pipes and tanks work; Mek chemical pipes cannot move our fluids — use fluid pipes.
- JEI optional: recipes grouped per bench and lithography machine; the mod runs fine without JEI.

## Requirements / 环境要求

- Minecraft **1.21.1**
- NeoForge **21.1.169+**
- Applied Energistics 2 **19.2.0+** (required)
- Drop the jar into `mods/` on both client and server. JEI is optional (client-side).

## License / 许可

Source code and original artwork are released under the **MIT License**. Textures / models reused or recolored from Applied Energistics 2 remain under AE2's own license (CC BY-NC-SA 4.0). NeoForge, Minecraft, AE2 and JEI are dependencies; their binaries are not redistributed here.
