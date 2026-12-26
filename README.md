# AE2 Lithography / AE2 光刻工艺

**English:** An Applied Energistics 2 add-on for Minecraft 1.21.1 / NeoForge: assemble a full multi-block photolithography production line from pure chemicals, build board generations step by step, and upgrade AE2 machines with lithography boards that lower their AE power draw.

**中文:** 一个面向 Minecraft 1.21.1 / NeoForge 的 AE2 附属模组：搭建真正需要组装的纯白横向多方块光刻产线，从超纯化学品开始逐代制造电路板，并用光刻主板升级 AE2 机器、降低其 AE 能耗。

---

## Requirements / 环境与安装

**English**
- Minecraft 1.21.1
- NeoForge 21.1.169 or newer
- Applied Energistics 2 19.2.0 or newer (required)
- Drop `ae2lithography-<version>.jar` into your `mods/` folder.
- JEI is optional (client-side only); the mod runs without it.

**中文**
- Minecraft 1.21.1
- NeoForge 21.1.169 或更高
- Applied Energistics 2 19.2.0 或更高（必需）
- 把 `ae2lithography-<version>.jar` 放进 `mods/` 文件夹即可。
- JEI 为可选前置（仅客户端），不装也能正常运行。

## Content at a Glance / 内容规模

| Item / 项目 | Count / 数量 |
|---|---|
| Items / 物品 | **214** regular + **51** block items / 214 常规 + 51 方块物品 |
| Custom fluids / 自定义流体 | **30** |
| Recipes / 配方 | **266** (123 lithography · 30 chemical · 113 crafting) / 123 光刻 · 30 化学品合成 · 113 工作台 |
| Process benches / 工序工艺站 | **13** single-block / 13 台单方块 |
| Multi-block machines / 多方块机器 | **4** |
| AE2 lithography boards / 光刻主板 | **45** (15 families × Mk.I/II/III) / 15 家族 × Mk.I/II/III |
| Ores / 矿石 **5** · Tools / 工具 **5** · CPU blocks / 合成 CPU 方块 **10** |

Except for base resources (water, ores, AE2 basics), every item and fluid has a crafting recipe. The full list is in `docs/RECIPE_BOOK.md`.

除水、矿石、AE2 基础材料等基础资源外，所有物品与流体都有产出配方；完整清单见 `docs/RECIPE_BOOK.md`。

## Machine Shape / 机器造型

**English:** All four machines must be built to the blueprint — a standalone controller does nothing. Each machine is a pure-white horizontal cuboid: 5 or 7 long, 3 wide, 4 tall. All six sides are the same matte white shell, with no protruding hardware; the outer silhouette is a complete box.

The interior is an open process chamber (not counted toward the shell requirement). Along the long axis runs an optical line: optical platform on the lower level, light source / projection barrel / wafer stage on the upper level. The chamber is sealed with two kinds of dedicated glass — a row of observation windows on the front at the optical height, and a skylight on the roof — so the working mechanism stays visible from outside without opening the block.

The controller's facing at placement time sets the machine's facing; once formed, shell, windows, ports and optics rotate together to that facing (ports always point outward).

**中文:** 四台机器都必须按图纸搭建，**控制器单独放置不会工作**。整机是一个**纯白的横放长方体**：长 5 或 7 格、宽 3 格、高 4 格，六个面都是同一种哑光白色外壳，没有凸出的机件，外形就是一个完整的方块盒子。

盒子内部是**空的工艺腔体**（不算在外壳要求里），腔体中间沿长轴排着一条光学产线：下层是 `光学平台`，上层是光源 / 投影镜筒 / 载片台。腔体用两处专用玻璃封住——正面一排 `光刻观察窗`（与光学件同高）和屋顶一条天窗——站在机器外面就能直接看到里面运转的机械，不用拆机。

放下控制器时的正面朝向决定整机朝向；结构成型时白色外壳、观察窗、接口、光学件会一起转到该朝向（接口一律朝机体外侧）。

Front cutaway (`W` window, `C` controller, `L` wafer loader, `#` white shell) / 正面剖视：

```
  y=3    #     #     #     #     #
  y=2    #     W     W     W     #      ← observation windows, aligned with the optics
  y=1    #     C     #     #     #
  y=0    L     #     #     #     #
```

Mid cutaway along the long axis (`M` optics, `T` optical platform, `W` skylight) / 中排剖视：

```
  y=3    #     W     W     W     #      ← roof skylight
  y=2    #     M     M     M     #      ← optics inside the chamber
  y=1    #     T     T     T     #      ← optical platform
  y=0    #     #     #     #     #
```

Top view (`C` controller, `L` loader, `E` energy in, `I` chemical in, `O` output, `W` skylight; front = −Z) / 俯视：

```
        x=0   x=1   x=2   x=3   x=4
 z=-1  [ C]  [ W]  [ W]  [ W]   #
 z= 0  [ E]   W     W     W    [ I]
 z=+1   #     #     #     #    [ O]
```

| Machine / 机器 | Size (L×H×W) / 尺寸 | Blocks / 方块数 | Chamber optics (along +X) / 腔体内光学产线 |
|---|---|---|---|
| Chemical Synthesizer (T1) / 超纯化学品合成机 | 5×4×3 | 60 | Reaction chamber ×3 / 反应腔 ×3 |
| Lithography Machine (T1) / 光刻机 | 5×4×3 | 60 | Mercury lamp, i-line projection barrel, wafer stage / 汞灯模块、i-line 投影镜筒、承片台 |
| DUV Lithography Machine (T2) / 深紫外光刻机 | 7×4×3 | 84 | Optical platform, DUV excimer module, DUV projection barrel, reticle stage, wafer stage / 光学平台、DUV 准分子模块、DUV 投影镜筒、掩模台、承片台 |
| EUV Lithography Machine (T3) / 极紫外光刻机 | 7×4×3 | 84 | EUV source chamber, EUV collector, EUV projection barrel, reticle stage, wafer stage / EUV 光源腔、EUV 收集镜组件、EUV 投影镜筒、掩模台、承片台 |

## Ports / 专用接口方块

**English:** The controller itself exposes no item, fluid or energy interface. Automation goes through the four structure ports:

- **Wafer Loader** — front bottom edge; items in (right-click to insert; hoppers/pipes/buses reach slots 0–11).
- **Observation Window** — dedicated glass on the white shell: transparent, lets you see inside; adjacent panes merge automatically with no z-fighting flicker.
- **Chemical Injector** — one side of the body; fluid in (right-click with bucket/fluid container, or attach a fluid pipe).
- **Energy Input** — the other side; FE in (cables, energy pipes); right-click to check stored power.
- **Output Port** — side of the body; take products and output fluids; sneak-right-click to empty in one go.

Each port exposes one standard NeoForge capability (`IItemHandler` / `IFluidHandler` / `IEnergyStorage`), so AE2 input/output buses and Mekanism pipes/cables can attach directly. Ports face the outward side the structure requires. While the structure is incomplete the port reports "not connected"; once formed it binds to the controller. Removing any structure block shuts the machine down and detaches the ports; adding the block back re-forms it automatically.

**中文:** 控制器**不暴露任何物品、流体或能量接口**，自动化必须走结构上的四个接口：

- `晶圆装载口`：正面底层，输入物品（右键放入，漏斗/管道/总线访问输入槽 0–11）。
- `光刻观察窗`：白色外壳上的专用玻璃，不遮挡、透光、可透视为腔体内部；相邻窗格自动合并，不会出现重面闪烁。
- `化学品注入口`：机身一端侧面，输入流体（右键用桶或流体容器，或接流体管道）。
- `能量输入口`：机身另一端侧面，输入 FE（线缆、能量管道），右键查看电量。
- `成品输出口`：机身侧面，取出产物与输出流体，潜行右键一次性取空。

四个接口各自暴露一个标准 NeoForge 能力面（`IItemHandler` / `IFluidHandler` / `IEnergyStorage`），因此 AE2 的输入/输出总线、Mekanism 的物流管道与线缆都能直接贴上去抽注；接口自身按"朝外"的那一面朝向机体外侧。结构未完成时接口提示"未连接"；成型后自动绑定控制器。拆掉任意结构方块，机器立即停机并断开接口；补回方块会自动重新成型。

## Progression / 进阶路线

**English**
1. Craft frames, shells, the four ports and the reaction chamber on the crafting table; build the **Chemical Synthesizer (T1)** to turn water, ingots and chemicals into the 30 pure fluids.
2. Build the **Lithography Machine (T1)**: "multiple items + multiple fluids → one item" recipes produce wafers, bare dies, PCBs and Mk.I boards.
3. Print the `DUV excimer module` and `DUV projection barrel` on the T1 machine, craft the controller, and build the **DUV (T2)**: HDI boards, Mk.II boards and EUV optics.
4. Print the three EUV optics on the DUV machine and build the **EUV (T3)**: quantum dies and Mk.III boards.
5. Right-click a board onto the matching AE2 machine to install it: Mk.I / II / III cut that machine's AE energy draw to **25% / 40% / 55%**. A machine can only be upgraded to a higher tier; the upgrade clears when the board is removed.

AE2 machines that can be upgraded: controllers, drives and ME chests, crafting storage and crafting cells, pattern providers, terminals, molecular assemblers, imprinters, chargers, energy cells, IO ports, space IO ports, wireless access points, growth accelerators, condensers, crystal growth accelerators.

**中文**
1. 工作台制作机架、外壳、四种接口与 `反应腔`，搭起 **超纯化学品合成机**，把水、钢瓶与化学原料加工成 30 种超纯流体。
2. 搭 **光刻机（T1）**，用"多物品 + 多流体 → 1 个物品"的光刻配方制作晶圆、裸片、PCB 与 Mk.I 主板。
3. 在 T1 光刻机上打印 `DUV 准分子模块`、`DUV 投影镜筒`，再合成控制器并搭 **DUV（T2）**，产出 HDI 板、Mk.II 主板与 EUV 光学件。
4. 用 DUV 打印三种 EUV 光学方块，搭 **EUV（T3）**，产出量子裸片与 Mk.III 主板。
5. 手持主板右键对应 AE2 机器安装升级：Mk.I / Mk.II / Mk.III 把该机器 AE 能耗降到 **25% / 40% / 55%**；同一台机器只能升级到更高等级，拆掉方块后升级清除。

可升级的 AE2 机器家族：控制器、驱动器与 ME 箱、合成存储与合成单元、样板供应器、接口、分子装配室、压印器、充能器、能量元件、IO 端口、空间 IO 端口、无线访问点、生长加速器、冷凝器、水晶共振发生器。

## Helper Tools / 助手工具

- **Lithography Album / 光刻工艺图册** — right-click a machine or use directly: opens the recipe overview (item icons, counts, fluids and mB, machine tier, time and energy).
- **Lithography Calibrator / 光刻校准仪** — right-click a machine to inspect its running state, structure and upgrade tier.

## Recipe Design / 配方设计

**English:** Core recipes are "multiple items + multiple fluids → one product". For example, substrate lithography needs copper clad plate, logic processor, copper dust, gold dust, amethyst shards, organics, positive resist, developer, buffer HF and rinse — eight inputs. Chemical synthesis turns raw materials and fluids into a new fluid, closing the loop.

To force the production line to collect a wider variety of materials, recipes cover: the four cobble/rock variants, amethyst shards, organics (new item, crafted from leaves + kelp), nether alloy scrap, nether star and end crystal; the 1.8.0 expansion adds 27 vanilla materials (nether, end, overworld underground/ocean, and trial chamber items), and machines hold 12 item slots + 6 fluid tanks, so top recipes ask for up to 11 items and 6 fluids. From 1.8.0, diamond and diamond block are a hard requirement across the whole line (155 recipe entries, 69 of them also requiring diamond block).

**中文:** 核心配方全部是"多种物品 + 多种流体 → 一个产物"，例如基板光刻需要覆铜板、逻辑处理器、铜粉、金粉、紫水晶碎片、有机物与正性光刻胶、显影液、缓冲氢氟酸、清洗液八种输入。化学品合成则把原料与流体合成为一种新流体，形成完整的闭环产线。

为了让产线必须收集**更多种类的材料**，配方门槛覆盖四种废石、紫水晶碎片、有机物（新物品，树叶 + 海带无序合成）、下界合金碎片、下界之星与末影水晶；1.8.0 再新增 **27 种原版材料**，机器扩容到 **12 个物品输入槽 + 6 个流体输入罐**，配方最高要求 **11 种物品 + 6 种流体**；**钻石与钻石块**成为全产线硬门槛（155 处配方，其中 69 条高阶配方额外要求钻石块）。

## JEI Integration / JEI 配方显示

**English:** With JEI installed (1.21.1 NeoForge build):
- Crafting-table recipes (88) show natively, no add-on needed.
- The built-in JEI plugin adds two categories:
  - **Lithography Machine** — all 88 lithography recipes; the three T1/T2/T3 lithography machines appear as catalysts.
  - **Chemical Synthesizer** — all 30 chemical recipes; the synthesizer appears as catalyst.
- Each category lays out input items + input fluids → output, and marks the required machine tier, processing time and energy.
- Without JEI the mod still runs; JEI is optional (CLIENT, marked optional in `neoforge.mods.toml`).

**中文:** 安装 JEI（Just Enough Items，1.21.1 NeoFor 版）后：工作台配方（88 条）原生显示；内置插件新增两个分类——**光刻机**（88 条光刻配方，三台光刻机作催化剂）和 **化学品合成机**（30 条化学品配方）。每个分类按"输入物品 + 输入流体 → 输出"布局，标注机器等级、耗时与能耗；未装 JEI 模组照常运行。

## Independent Crafting CPU / 独立合成 CPU

**English:** AE2's native crafting CPU is a crafting cell + co-processors (1 thread each) + storage. This mod adds a set of **standalone blocks** that replace the native CPU without modifying or depending on AE2 blocks:

| Block / 方块 | Role / 作用 | Values / 数值 |
|---|---|---|
| Lithography Core Mk.I/II/III / 光刻合成核心 | Task controller, global speed multiplier / 任务主控，全局加速倍率 | 64K / 256K / 1M bytes; 4 / 8 / 12 base threads; ×2.0 / ×3.0 / ×4.0 |
| Parallel Processing Array Mk.I/II/III / 并行处理阵列 | Co-processor threads / 协处理单元 | 10 / 13 / 16 threads per block (AE2 native = 1) |
| Crafting Storage Array Mk.I/II/III / 合成存储阵列 | Crafting buffer / 合成缓存 | 4M / 16M / 64M bytes per block |
| Crafting Monitor / 工艺监视器 | Shows current task / 显示当前合成任务 | — |

- Built like an AE2 crafting CPU: any cuboid (e.g. 2×2×1, 3×2×1) forms; same `formed` state, mixable with AE2 native cells.
- The multiplier hooks into `CraftingCPUCluster#getCoProcessors` and only affects CPUs containing a lithography core; native AE2 CPU numbers are unchanged.
- All 10 blocks come from the lithography machines (T2/T3), recipes visible in the JEI Lithography category.
- Blocks carry tooltips: threads, storage, core multiplier.
- Powered blocks show the lit model with glowing stripes, matching AE2 machines.
- Mk.II/III can be upgraded on the lithography machine from the lower tier + materials (6 upgrade recipes), no rebuild needed.
- The monitor registers AE2's `CraftingMonitorRenderer`; facing follows placement (24 blockstate variants).
- The album's first page documents the CPU: rules, array values, multiplier scope.

**中文:** AE2 原生合成 CPU 由合成单元 + 并行处理单元（每块 1 线程）+ 存储组成。本模组提供一套**独立方块**的光刻合成 CPU，直接替代原生 CPU，不改动、不依附 AE2 方块：核心提供全局加速倍率，并行阵列提供协处理线程，存储阵列做合成缓存，监视器显示当前任务。搭建方式与 AE2 合成 CPU 相同，任意长方体即可成形，可与原生单元混搭；加速倍率只对含光刻核心的 CPU 生效。10 个方块由光刻机产出（T2/T3），自带 tooltip，通电后转为发光外观；Mk.II/III 可用低一级方块 + 材料在光刻机升级。

## One-Click Build / 一键搭建

**English:** Place a controller, keep your hand empty (or a non-block item), and right-click it: the machine uses blocks from your inventory to erect the whole multi-block.
- Only missing positions are filled; already placed slots don't consume materials, so half-finished structures can be completed.
- If materials are insufficient, nothing in the world changes; the chat lists what is still missing (e.g. `lithography shell ×12`).
- If target positions are occupied, nothing is built and the occupied coordinates are reported.
- Creative mode (`hasInfiniteMaterials`) places blocks without consuming items.
- Facing follows vanilla placement semantics: shell/optics follow the controller, four ports point outward.
- After placement the controller validates on the next tick and sets `formed=true`; no second right-click needed.

**中文:** 放一个控制器，手里空着（或拿非方块物品）右键它，机器会用背包里缺的方块直接把整个多方块立起来：只补"还没摆对"的位置，已放好的格子不再收材料；材料不够时不动世界，只在聊天栏列出缺什么；目标位置被占时整次不搭建并报告坐标；创造模式只放方块不扣物品；摆好后下一个 tick 自行校验并置 `formed=true`，不用再右键。

## Build (Developers) / 构建（开发者）

**English:** The project uses ModDevGradle 2.0.150. Content, recipes, textures, models and multi-block layouts are generated by scripts. After editing `tools/define_content.py`, run:

```bash
python3 tools/generate_mod_data.py     # regenerate all resources and registries
gradle --no-daemon -I .research/mirror.init.gradle build
# output: build/libs/ae2lithography-<version>.jar
```

`tools/define_content.py` includes recipe reachability checks: if any item, fluid or machine can't be obtained because of a recipe loop, the generator errors out.

**中文:** 工程使用 ModDevGradle 2.0.150。内容、配方、贴图、模型与多方块布局都由脚本生成，改完 `tools/define_content.py` 后执行 `python3 tools/generate_mod_data.py` 重新生成资源与注册表，再 `gradle --no-daemon -I .research/mirror.init.gradle build` 打包。`define_content.py` 自带配方可达性校验：若任何物品、流体或机器因配方循环而无法获得，生成步骤会直接报错。

## Changelog / 更新日志（中文）

## 1.13.13 图标改为彩色渐变满幅

- 去掉圆角透明遮罩，**四个角完整**填满，图标是一整块满幅渐变。
- 底色改成**斜向彩色渐变**：靛紫 → 蓝 → 青绿，不再是单一深藏青。
- 镜头后加一层青色柔光（高斯），让中心自然提亮。
- 描边全部改成方角细线框（内缩 30px），四角刻线加长到 64px、更亮。
- 仪表化线稿保留：渐变镜圈、虹膜切线叶片、单点光源、细边光锥、线框晶圆。

## 1.13.12 图标改为仪表化极简

上一版元素堆太多（网格、刻度环、泛光、实心光锥），像插画。这一版全部换成一像素级的仪表：

- 深藏青渐变底 + 一条极淡十字准线，没有网格。
- 镜圈改成**渐变描边**（顶部亮青、底部近墨），线条本身有光。
- 六片光圈改成**真实虹膜结构**：从 R146 到 r46 的切线，形成风车状叶片，不再是实心扇形。
- 光源只有一个**发光焦点**（高斯泛光 + 实心核），没有大圆盘。
- 光锥只留**两条细边线 + 极淡填充**，像激光而不是手电筒。
- 晶圆改成**线框**：外圈细描边、内圈参考圆、四条分区街道、底部缺口、左上边缘有一道高光弧。
- 四角刻线压细到 2.6px。

## 1.13.11 图标增强科技感

- 底板加**工程网格**（36px 单元、每四格加亮）+ 径向暗角，像一张制图台。
- 镜头外圈加 **72 格对焦刻度环**，每 6 格加长加亮。
- 镜筒内加**六边形光圈环**，和六片叶片呼应。
- 焦点与光锥顶端加**泛光（bloom）**，光源感更强。
- 四角刻线改成**双层瞄准括号**。
- 晶圆保留分区街道与缺口，光锥仍是三段式从亮到淡。

## 1.13.10 模组图标改为光学镜头造型

方块贴图保持不变（1.13.9 的白壳 + 青色观察窗 + 镜环），只换了模组图标：

- 不再画等轴立方体（"方块形状"）。
- 主体是**投影镜头**：深藏青镜筒 + 六片光圈叶片 + 青色镜圈 + 发光焦点。
- 镜头下方投出**青色光锥**，落在**晶圆**上；晶圆带分区街道与缺口（notch），一眼能认出是硅片。
- 底板仍是深藏青圆角方 + 青色描边 + 四角刻线，和整套 UI 配色一致。

## 1.13.9 贴图重制为模组图标造型

整套方块贴图改为与模组图标同一套设计语言，不再是此前的极简白板：

- **外壳**：纯白哑光壳体 + 极淡横向拉丝，用**圆角板边 + 切角楔形**代替方框和直角标（方框会在墙面上连成网格，切角不会）；每个面只有一处很小的青色切角作点缀。
- **观察窗**：不再是方形窗格，改成**圆形舷窗**——白壳上开一圈深藏青环形窗框，中间是青色玻璃与同心圆芯，带一道楔形高光；与外壳同为整块立方体，无缝隙。
- **多方块控制器顶面**：加青色投影镜环（椭圆环 + 中心光点 + 两侧刻线），对应图标顶面。
- **控制器正面**：白壳面板 + 圆角下凹读出台（深藏青底 + 青色扫描线），不再是大片纯黑矩形。
- **光学筒壁**：深藏青竖向渐变 + 上下青色反光条 + 淡竖纹。
- **顺带修掉底色缺陷**：之前所有 alpha<255 的描边/高光/角标都被写成了半透明像素（PIL 在 RGBA 画布上不混合 alpha），机器方块真的会透光，这也是"贴图一闪一闪"的来源之一；现在白壳类贴图全部改成不透明绘制。

## 1.11.0 渲染修复

- 观察窗后的机器（汞灯、投影镜筒、承片台、反应腔、DUV/EUV 光源与收集镜、光学平台）全部改成**封闭仪表舱**模型：2 格金属边框 + 深色舱内腔 + 舱内真实机构（筒体/环/卡盘/加热带）+ 舱口 LED 条。此前它们是开放式摆件，筒体、透镜条纹、发光带直接贴在外壳平面上，透过玻璃看就是一片乱码条纹。
- 舱体四面封闭，不会再从玻璃里看到「白底 + 黑斜杠」；同一套模型在光刻机 / DUV / EUV / 化学品合成机上表现一致。
- JEI 两个分类页重做：左上「机器」槽（催化剂）、「材料」4×3 槽位、 「流体」4×2 槽位、「产物」槽位，全部带 JEI 标准槽框；时间与能耗放在页脚。
- 自定义流体补上客户端贴图（水贴图 + 各自染色），桶、流体方块与 JEI 流体罐现在都能正常显示颜色；此前 30 种流体在 JEI 里是空白。

## 1.11.3 纯白外壳 / 无缝观察窗 / 原版桶贴图 / 流体接口

- 外壳（`lithography_casing`、`cleanroom_casing`、`lithography_frame`）改用独立生成的 `pure_panel` 贴图：底色 252/255/243 三档纯白，只保留 1px、alpha 30~110 的极淡棱线，去掉了原来的内凹面板缝、盖板框和散热格栅，整体是一整块白长方体。
- `observation_window` 的贴图 `flat_viewport` 重写：删掉 alpha 215 的深色整圈窗框和白色内框，只剩 alpha 38 的浅青色玻璃面 + 1px 白色玻缘 + 两道 alpha 24 斜反光，与纯白外壳同一平面、无可见窗框，透过玻璃直接看到内部仪表舱。
- 30 种桶（`<fluid>_bucket`）不再手绘：直接从原版 `minecraft:textures/item/water_bucket.png` 取桶身与手柄像素，只把顶部水带按流体色重着色（按原水带的亮度做比例缩放，保留高光与暗部），和原版水桶同一材质语言。
- 成品输出口（`product_outlet_port`）在 `useItemOn` 里接上 `FluidUtil.interactWithFluidHandler`：手持空桶右键即可把输出罐里的成品流体装进桶里。
- 流体侧接口说明：四个接口方块都注册了 `Capabilities.FluidHandler.BLOCK`，化学品注入口只进不出（6×16000 mB），成品输出口只出不进（16000 mB），可直接接 Mekanism 的流体储罐 / 加压管道 / 电解分离机，桶物品由 NeoForge 的 `FluidBucketWrapper` 提供 `Capabilities.FluidHandler.ITEM`，因此也能在 Mek 储罐里灌装、倾倒在世界上形成流体方块。

## 1.11.4 贴图闪烁（共面 Z-fighting）修复

- 现象：多方块外墙 / 接口方块表面出现整片点状噪点，镜头一动就闪。
- 原因一：接口方块正面由「外壳整块 + 面板 + 凹槽 + 发光条」四层几何叠成，全部从 `z = 0` 起，四层正面的深度完全一样。GPU 逐像素重新判定谁在前，谁近就画谁，于是同一片区域在两个材质间来回跳。
- 原因二：所有方块模型都没有 `cullface`，相邻两块贴在方块边界上的内部面被重复绘制（例如三格并排的观察窗，接缝处两层玻璃都画了一遍）。
- 修法：
  - `tools/block_assets.py` 新增 `resolve_coplanar()`：生成模型后扫描所有同方向、同深度、投影重叠的面，把后出现的细节层沿法线各推出 0.04 格（`0.04 / 16`，16px 贴图上看不出来），外壳主体保持原样。81 个模型复检后同向共面 0 处。
  - 新增 `apply_cullface()`：贴在 0 / 16 边界上的面自动写 `cullface`，相邻实心方块之间的内部面交给游戏剔除。`WindowBlock.skipRendering` 也因此生效，并排的玻璃不再双层叠色。
  - 观察窗模型加 `"ambientocclusion": false`，避免环境光遮蔽在玻璃四周压出一圈暗边（看起来像窗框）。

## 1.11.5 倒出的流体不可见 / 碰到闪退 / 外壳补成完整方块

- 崩溃原文：`Encountered exception while building chunk meshes` → `java.lang.NullPointerException: Cannot invoke "Object.hashCode()" because "pk" is null` → `neoforge FluidSpriteCache.getFluidSprites` → `sodium FluidRendererImpl.render`，正在渲染的方块是 `ae2lithography:underlayer_coat[level=4]`。
- 原因：30 种流体只注册了 `FluidType`，**没有注册 `IClientFluidTypeExtensions`**。`FluidType` 默认的 still / flowing 贴图是 `null`，NeoForge 去贴图缓存里按 `null` 查表直接空指针；由于这个异常发生在 Sodium 的区块网格构建线程里，所以表现成「倒出来看不见 + 一接触就闪退」。
- 修法：新增 `client/FluidClientExtensions`（`@EventBusSubscriber(bus = MOD, value = Dist.CLIENT)`），在 `RegisterClientExtensionsEvent` 里给 30 个 `FluidType` 逐个注册客户端扩展：still = `minecraft:block/water_still`、flowing = `minecraft:block/water_flow`、tint = 该流体颜色，并打印 `Client fluid sprites registered for 30 process fluids` 便于核对。
- 外壳：`geom_shell` 从「15.2 高主体 + 内缩 0.7 的顶盖板」改成**一个 0..16 的完整立方体**，六面全部带 `cullface`，顶面不再有内缩的凹槽和缺角，相邻外壳直接拼接。

## 1.11.6 敲外壳时的黑紫方块（缺失贴图粒子）

- 现象：打掉光刻机外壳，方块不消失，而是炸出一大片黑紫棋盘格粒子。
- 原因：破坏方块时客户端会取「模型里的 `particle` 贴图槽」来生成碎块粒子。1.11.3 给纯白外壳单独写的 `pure=True` 快速分支只写了 side/top/bottom/plate/glow/lens/cavity/face/front 九个槽，**漏了 `particle`**；父模型 `block/block` 的 `particle` 指向 `#all`，而我们没有 `all`，于是解析成 missing texture，粒子全部变成黑紫格子。其余 78 个模型走通用分支，末尾有 `model_textures['particle'] = texture_refs['side']`，所以只有 `lithography_casing`、`cleanroom_casing`、`lithography_frame` 三块犯病。
- 修法：
  - `pure` 分支补 `texture_refs['particle'] = texture_refs['side']`。
  - `model()` 里加兜底：任何模型只要没有 `particle` 槽，自动回落到 `side`（或第一个贴图），以后新增方块不可能再犯。
  - 观察窗单独生成 `observation_window_particle.png`（alpha 132 的白蓝玻片），否则玻璃的 alpha 38 粒子几乎看不见。
- 复检：81 个方块模型 `particle` 槽 0 处缺失，全部指向磁盘上真实存在的 png。

## 1.13.8 新模组图标

- 重做图标：纯白等轴立方体 + 右侧青色观察窗（两格）+ 顶面青色投影镜环，深藏青圆角底板 + 四角青色刻线，全部为纯几何平涂，无渐变、无投影、无噪点。
- 元素来源：立方体对应机器外壳，观察窗对应 `observation_window`，镜环对应光刻机顶部的投影镜头，青色沿用 `FluidColors` 的主色 `#34D6E8`。
- 生成脚本 `tools/logo_new.py`（PIL 绘制，2048 超采样后缩到 512/400），产物 `docs/logo_new_512.png`、`docs/logo_new_400.png`；400×400 版本已内置为 `src/main/resources/ae2lithography_logo.png`，由 `neoforge.mods.toml` 的 `logoFile` 引用。

## 1.13.7 深层缺陷：吞电 / 端口串味 / 性能

- **重载区块会吞电**（最严重）：`loadAdditional` 先 `setEnergy` 再 `refreshCapacity`。带扩容升级的机器存了 25,600,000 FE，重进世界时电量被基础容量 100,000 夹掉，扩容之后容量回来了，电已经没了。现在先恢复容量再写入电量。
- **桶和管道看不到扩容**：`automationFluids.getTankCapacity` 还是写死的 `TANK_CAPACITY`，装扩容后管道填到旧上限就停、桶也灌不进去。改为按罐返回实时容量。
- **潜行空手「取全部」漏掉升级卡**：`extractAllTo` 只取材料与产物槽，8 个升级槽的东西留在机器里；此前要拆机器才会掉出来。现在一并取出，并在取出后立刻收缩储罐与电量上限。
- **端口串味**：手摇桶走的是控制器级流体接口，结果「流体输入口」能把成品从输出罐抽走，「成品输出口」能把桶里的液体灌进输入罐。现在端口交互一律走端口自己的单向视图（输入口只进、输出口只出）。
- **空闲机器每刻全表扫描**：每台机器空闲时每 tick 遍历全部 104 条光刻配方 + 30 条化学品配方，机器一多就掉 TPS。`tryStart` 增加「输入槽与输入罐全空则直接返回」的短路，响应速度不变（管子插进去下一 tick 就开工），空转开销归零。
- **补上模组图标**：`neoforge.mods.toml` 之前没有 `logoFile`，模组列表和 CurseForge 都显示空白。现内置 `ae2lithography_logo.png`（白立方 + 青窗极简版，400×400）。

## 1.13.6 缺陷排查

- **扩容升级对管道不生效**：接口方块上报的储罐容量是写死的 `TANK_CAPACITY`，装了扩容升级后外部管道填到旧容量就停。现在 `getTankCapacity` 读主板对应储罐的实时容量，输出口读输出罐。
- **Shift+左键漏最后一个输入槽**：`moveItemStackTo(stack, 0, MACHINE_SLOTS - 1, false)` 的结束下标是开区间，第 12 个输入槽永远收不到快捷转移。改为 `0, MACHINE_SLOTS`。
- **满电显示 -31072 FE**：原版容器数据槽是 16 位 short，100000 FE 溢出成负数。发送前夹到 short 范围，精确值继续走 `MachineSyncPayload`。
- **反应釜可能套配方**：化学品分支原来「取第一条匹配的配方」，现在和光刻台一致：按材料特异性打分选配方，同分按配方 id 字典序兜底。
- **反应釜大批量永不开工**：并行数按输入算满后，若产物罐放不下就整条配方跳过。新增 `clampToTank`，把批次裁剪到输出罐剩余空间，能开工就先开工。
- **富集模块产出被静默销毁**：化学品产出的第二次 `fill` 是空操作，超出罐容的部分直接消失。改为先算剩余空间，只填 `min(量, 空间)`。
- **自动输出无视面配置**：`tickAutoExport` 原来向六个方向全部弹出。现在只向配置为 `输出 / 双向` 的面推送，物品与流体一致。
- **0 时长配方空转**：`tickActive` 增加 `activeTime()` 下限 1 刻的保护。
- **GUI 缓存不释放**：客户端 `MachineClientCache` 关界面时清除快照，长时间游戏不再堆积旧数据。

## 1.13.5 英文完整化 + CurseForge 上架文案


- **英文语言文件补齐到 0 残留中文**：7 条升级模块 tooltip 之前只有中文（`en_us.json` 里直接写着中文），现在有正式英文；接
口方块名（物品输入口/流体输入口/能量输入口/成品输出口）从硬编码中文改成 `port.ae2lithography.*` 语言键；多方块缺件提示里的「控制器」和方块名也改走 `block.ae2lithography.*`，不再有硬编码中文。
- 新增 `docs/CURSEFORGE.md`：可直接粘贴到 CurseForge 的英文介绍（内容规模、产线流程、机器行为、升级、AE2/Mekanism 兼容、安装要求、上手步骤）。
- `neoforge.mods.toml` 的 description 换成带规模的英文一句话简介，模组列表里显示更完整。

## 1.13.4 自动弹出改为机器自带

- **删掉「自动输出模块」这个升级**：物品、配方、升级注册、创造升级配方里的这一味材料全部移除（创造升级现在是 6 个模块 + 速度卡 + 下界之星）。
- **每台机器原生就能自动弹出**：`tickAutoExport` 不再检查升级，只看每台机器自己的「弹出」开关；配置页那条「弹出：开/关」就是总开关，默认关，开启后每 20 刻把产物槽里的东西推进相邻容器、把成品流体推进相邻储罐（会遵守各面的输入/输出配置）。
- 升级槽位从此是 4 张 AE2 卡 + 6 个本模组模块 + 创造升级。

## 1.13.3 配方归属修正 / 能量数值修正 / Mek 式物品配置页

- **修复：三方块光刻机（I-LINE / DUV / EUV）此前根本跑不了配方**。控制器的 `station` 是空的，而配方筛选条件是 `stationId().equals(recipe.station())`，所以 8 条 `station: litho` 的配方一台机器都接不住。现在控制器 BE 在构造时回落到 `LITHO` 站，只有对应等级（1/2/3）的控制器会跑对应等级的配方。
- **配方选择改成“最具体者优先 + id 排序兜底”**：同一台机器如果同时满足多条配方，以前按配方表顺序取第一条，材料一旦有重叠就可能做出不是你想要的那个产物；现在按配方原料条数/数量打分，原料更复杂的那条胜出，同分按注册 id 字典序，结果完全确定，不会随注册顺序漂移。
- **修复 GUI 显示 `-31072` 的问题**：这不是数值算错，是**原版容器数据包把数值按 16 位有符号短整型发送**——`100000 FE` 截成 16 位正好是 `34464`，按有符号读就是 `-31072`。所以只有“充满电”时才露馅。现在能量、储罐容量、流体量全部改走本模组自己的 varint 数据包，`100000 / 100000 FE` 会显示成 `100,000 / 100,000 FE`。
- **物品配置页按 Mekanism 的形态重做**：顶部标题「物品配置」，其下一条深色「弹出：开/关」自动弹出开关条（配合「自动输出」升级使用，点一下切换），中间是 3×3 的方块面网格（上 / 西·北·东 / 南·下），每格按模式染色（关=暗红、输入=绿、输出=蓝、双向=紫），左键点格子直接循环切换，鼠标悬停有方位+模式提示。
- 机器新增 `AutoEject` 状态（NBT 持久化、随 GUI 同步），关掉后即使装了「自动输出」升级也不会往外推产物。

## 1.13.2 Mek 形态面配置页 + 能量接入修复

- **面配置页重做**：单方块机器 GUI 右上角新增「配置 / 返回」页签，切换进独立配置页——等距立方体预览（用立方体左上/右上两面实时染成该面当前模式色）、左右两列共 6 个方位按钮（上/北/西｜下/南/东），下方 4 个模式按钮 `关 / 输入 / 输出 / 双向`，先点方位再点模式即写回服务端；配置页会吞掉覆盖区内的点击，避免误触被遮住的槽位。布局、交互顺序与配色按 Mekanism 的侧配置面板复刻（不含 Mek 自身贴图资源）。
- **鼠标提示修复**：历史版本 `isHovering` 传了绝对坐标导致所有 tooltip 永不触发，现在按 GUI 相对坐标判定，方位/模式/流体柱/页签提示都能正常弹出。
- **能量 capability 放宽**：`IEnergyStorage` 现在对**所有**机器方块暴露（含多方块外壳与控制器），并且 `side == null` 的边缘查询回落到 `双向` 而不是返回 null。之前 Mek 创造能量立方贴到机器上不供电，就是这两道门拦掉的：外壳/控制器根本没有能量 capability；部分查询带 `null` 面直接被打回。
- **Mek 创造能量立方仍然要设输出面**：Mekanism 的能量立方只从自己配置为「输出」的那一面推能量，贴着机器的那一面如果在立方体自己的配置里是「输入/无」，无论对面模组怎么写都不供电。

## 1.13.1 多方块控制器去掉配置界面

- 4 台多方块光刻 / 化学品控制器不再有 GUI：空手或持物右键只提示「请使用端口」，不与结构自动搭建、校准器、桶的既有交互冲突；输入输出一律走接口方块与面 capability。
- 13 台 1×1×1 工序机器保留完整 GUI（材料槽、流体柱、升级轨、六面配置）。
- 多方块控制器的 `shifts` 取产物行为不变。

## 1.13.0 机器 GUI / 面配置 / 升级体系 / 创造升级

- **每台机器都有 GUI**：4 台多方块控制器 + 13 台单方块机器统一用 `ProcessMachineMenu`，空手右键直接打开，13 个材料槽 + 1 个产物槽 + 8 个升级槽 + 7 根流体柱 + 能量条 + 进度条 + 6 个面开关，槽位可手动拖放，AE2 终端也能抽插。
- **面配置**：每台机器 6 个面独立配置 `关 / 输入 / 输出 / 双向`，点击右侧方位按钮循环切换，服务端校验 64 格后写回，且 Item / Fluid / Energy 三类 capability 都按配置拦截（漏斗、管道、线缆一律受控）。
- **AE2 升级卡联动**：`Upgrades.add` 为全部 17 台机器登记 `speed / energy / capacity / redstone` 四张 AE2 卡；速度卡 0→4 级把耗时压到 25%，能量卡把耗电压到 60%，容量卡让内部缓冲 ×4，红石卡无信号停机。
- **自研 8 种升级**：超频（+速度、+耗电）、并行（×份数）、节能（−耗电）、节流（省流体）、扩容（储罐与电量翻倍）、自动输出（推入相邻容器）、富集（25% 多产一份）、创造。
- **创造升级**：6 个模块 + 速度卡 + 下界之星合成；装上后所有机器 1 刻完成、耗电归零（材料照常消耗），可与其它升级叠加。
- **Mekanism 联动结论**：本模组 30 种流体是标准 `Fluid`，能量走 `IEnergyStorage`，所以接 **Mek 流体管道 / 机械管道** 即可（化学品管道只搬 Mek 自己的 `ChemicalStack`，接不了本模组的流体）。
- **交付验证**：dev 服务端 `Loaded 2024 recipes`、`Done (0.7s)`；实机进服打开 GUI、注入升级卡与材料后确认进度在带创造升级时 1 刻走完、`Energy` 保持 0。

## 1.12.0 工序拆机：13 台单方块机器 / 光刻机放大 / 产物槽错位修复

- **配方不再全塞在一台机器里**：104 条光刻配方按工序拆到 13 台 1×1×1 单方块机器上，每台机器只跑属于自己工序的配方（`station` 字段 + `MachineStation` 枚举 + `runs()` 过滤），没装外壳也能直接用。
  - 单晶生长炉（3）· 化学机械抛光机（2）· 高温扩散炉（4）· 匀胶显影机（3）· 等离子刻蚀机（4）· 离子注入机（1）· 电镀沉积槽（3）· 量测分选台（2）· 线路板制造线（8）· 主板贴片机（15，Mk1）· 主板层压机（15，Mk2）· 主板封测机（15，Mk3）· 精密装配台（21，CPU 方块与 DUV/EUV 光学模块）
  - 图形转移（`photoresist_wafer` / `exposed_wafer` / `developed_wafer` / 逻辑·存储·光子·量子·加速器芯片，共 8 条）仍留在多方块光刻机上，I-LINE / DUV / EUV 的等级差别继续有效。
- **机器正面即接口**：单方块机器注册了 Item / Fluid / Energy capability，漏斗、AE2 接口、Mekanism 储罐与线缆可以直接贴上去插拔；手持桶右键灌/倒流体，空手右键取产物，潜行右键一次清空。
- **JEI 按机器分页**：原来一个「光刻」分类页拆成 14 页（13 台工序机器 + 光刻机），催化剂就是各自的方块物品。
- **光刻机放大**：化学品合成机 7×5×3、I-LINE 9×5×3、DUV 11×5×3、EUV 13×5×**5**（外壳填满、空腔在高处两层，观察窗与天窗按新高度重排，控制器移到侧面中部，四接口仍在底部前缘）。
- **修复 12 输入槽与产物槽重叠**：`OUTPUT_SLOT` 原为 `6` 而输入槽是 0–11，产物槽正好压在 6 号输入槽上——凡是需要 7 种以上材料的配方，第 7 个材料一插进去就会被当成「产物槽已满」，机器停在 `Progress 0` 永远不动。现改为 `OUTPUT_SLOT = INPUT_SLOTS`（产物槽 12），12 个输入槽全部可用。
- 新增 `/docs/station_machines.png` 十三台工序机器预览图，`/docs/machines_preview.png` 按新尺寸重渲染。


## License / 许可

- **English:** Source code and original artwork are released under the **MIT License** — see [LICENSE](LICENSE). Textures / models reused or recolored from Applied Energistics 2 remain under AE2's own license (CC BY-NC-SA 4.0) and are not relicensed by this notice. NeoForge, Minecraft, AE2 and JEI are dependencies; their binaries are not redistributed in this repository.
- **中文:** 源代码与原创美术以 **MIT 协议**发布，见 [LICENSE](LICENSE)。复用或改色自 Applied Energistics 2 的贴图/模型仍归 AE2 原有协议（CC BY-NC-SA 4.0），不因本仓库声明而改授权。NeoForge、Minecraft、AE2、JEI 为依赖，其二进制不在本仓库内分发。
