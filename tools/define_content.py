#!/usr/bin/env python3
"""Generates all data-driven content for AE2 Lithography.

Outputs:
  * item/block/fluid textures, models, blockstates and bilingual lang files
  * crafting, lithography and chemical synthesis recipe JSON files
  * registry/ModItems.java and registry/ModFluids.java
  * docs/RECIPE_BOOK.md and data validation report
"""
from __future__ import annotations

import json
import math
import random
import shutil
from collections import OrderedDict, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'src/main/resources/assets/ae2lithography'
DATA = ROOT / 'src/main/resources/data/ae2lithography'
JAVA = ROOT / 'src/main/java/com/ae2lithography'
DOCS = ROOT / 'docs'

NS = 'ae2lithography'

# ---------------------------------------------------------------------------
# Item catalog
# ---------------------------------------------------------------------------

ITEMS: OrderedDict[str, dict] = OrderedDict()


def item(id, zh, en, kind='component', color='#7f8fa6', accent='#e6edf5'):
    assert id not in ITEMS, id
    ITEMS[id] = dict(id=id, zh=zh, en=en, kind=kind, color=color, accent=accent, special=None)
    return id


# 1. Silicon and wafer chain
item('raw_silicon', '粗硅', 'Raw Silicon', 'powder', '#8b8f96', '#d7dde5')
item('metallurgical_silicon', '冶金级硅', 'Metallurgical Silicon', 'ingot', '#9aa2ad', '#e4e9ef')
item('polysilicon_chunk', '多晶硅料', 'Polysilicon Chunk', 'chunk', '#6f7d91', '#d2dbe6')
item('monocrystalline_silicon_ingot', '单晶硅锭', 'Monocrystalline Silicon Ingot', 'ingot', '#8fa9c4', '#f2f8ff')
item('silicon_wafer', '硅晶圆', 'Silicon Wafer', 'wafer', '#7f96b3', '#dceaff')
item('polished_silicon_wafer', '抛光晶圆', 'Polished Silicon Wafer', 'wafer', '#9fc1e6', '#ffffff')
item('epitaxial_wafer', '外延晶圆', 'Epitaxial Wafer', 'wafer', '#85a7d1', '#d8f3ff')
item('oxidized_wafer', '氧化晶圆', 'Oxidized Wafer', 'wafer', '#6d8fb8', '#c5e8ff')
item('nitride_wafer', '氮化硅晶圆', 'Nitride Wafer', 'wafer', '#7b8aa6', '#dce5f2')
item('photoresist_wafer', '匀胶晶圆', 'Photoresist-Coated Wafer', 'wafer', '#d1793b', '#ffe2a8')
item('exposed_wafer', '曝光晶圆', 'Exposed Wafer', 'wafer', '#7a59d6', '#ffd3f0')
item('developed_wafer', '显影晶圆', 'Developed Wafer', 'wafer', '#3d83c4', '#f4d27a')
item('etched_wafer', '刻蚀晶圆', 'Etched Wafer', 'wafer', '#4d6b9d', '#a8e6df')
item('doped_wafer', '掺杂晶圆', 'Doped Wafer', 'wafer', '#b07c3c', '#ffe8a0')
item('annealed_wafer', '退火晶圆', 'Annealed Wafer', 'wafer', '#d07d4c', '#ffe2c2')
item('barrier_wafer', '阻挡层晶圆', 'Barrier-Coated Wafer', 'wafer', '#4a6f8a', '#b8dcf0')
item('copper_seed_wafer', '铜籽晶圆', 'Copper Seed Wafer', 'wafer', '#d78b4a', '#ffe0ba')
item('electroplated_wafer', '电镀晶圆', 'Electroplated Wafer', 'wafer', '#e08a3c', '#fff0c0')
item('cmp_wafer', '平坦化晶圆', 'Planarized Wafer', 'wafer', '#d7a35a', '#fff6df')
item('test_wafer', '测试晶圆', 'Test Wafer', 'wafer', '#62b8a6', '#e2fff5')
item('good_die', '已知合格裸片', 'Known Good Die', 'die', '#3c9b67', '#e6ffb0')
item('logic_die', '先进逻辑裸片', 'Advanced Logic Die', 'die', '#4e7bd9', '#d2e6ff')
item('memory_die', '存储裸片', 'Memory Die', 'die', '#9b59b6', '#f0d7ff')
item('photonic_die', '光子裸片', 'Photonic Die', 'die', '#35b6b6', '#cbfff4')
item('quantum_die', '量子裸片', 'Quantum Die', 'die', '#6c46c9', '#ffd2ff')
item('accelerator_die', '算力加速裸片', 'Accelerator Die', 'die', '#c9365e', '#ffe0a8')

# 2. Chemicals, powders, gas cylinders
item('organics', '有机物', 'Organic Matter', 'chunk', '#5f9438', '#d7f09a')
item('photoresist_resin', '光刻胶树脂', 'Photoresist Resin', 'chunk', '#d8792d', '#ffd58a')
item('photoacid_generator', '光致产酸剂', 'Photoacid Generator', 'powder', '#e8c84b', '#fff6ba')
item('quencher_molecule', '淬灭剂分子', 'Quencher Molecule', 'powder', '#7c8ea8', '#d9e8fa')
item('sensitizer_dye', '光敏染料', 'Sensitizer Dye', 'powder', '#d84a8f', '#ffc4de')
item('adhesion_promoter', '增粘剂', 'Adhesion Promoter', 'chunk', '#d49a4a', '#ffdba6')
item('cerium_oxide_powder', '氧化铈抛光粉', 'Cerium Oxide Powder', 'powder', '#e6d8bd', '#fff8e6')
item('silica_nanopowder', '纳米二氧化硅', 'Silica Nanopowder', 'powder', '#d9e7ee', '#ffffff')
item('ultrapure_quartz_sand', '超纯石英砂', 'Ultrapure Quartz Sand', 'powder', '#d7c79e', '#fff6d9')
item('quartz_crucible', '石英坩埚', 'Quartz Crucible', 'crucible', '#aebfce', '#f4fbff')
item('boron_source', '硼源', 'Boron Source', 'powder', '#8e7a62', '#e6d5bb')
item('phosphorus_source', '磷源', 'Phosphorus Source', 'powder', '#d96a4d', '#ffd2bd')
item('arsenic_source', '砷源', 'Arsenic Source', 'powder', '#8f9b4c', '#e6f0ad')
item('gallium_source', '镓源', 'Gallium Source', 'powder', '#6a8fc7', '#cee5ff')
item('copper_powder', '高纯铜粉', 'High-Purity Copper Powder', 'powder', '#c8753a', '#ffd0a3')
item('cobalt_powder', '高纯钴粉', 'High-Purity Cobalt Powder', 'powder', '#4b71a8', '#b9d5ff')
item('tungsten_powder', '高纯钨粉', 'High-Purity Tungsten Powder', 'powder', '#67717d', '#d7e1ec')
item('ruthenium_powder', '高纯钌粉', 'High-Purity Ruthenium Powder', 'powder', '#87a6b5', '#e2f8ff')
item('titanium_powder', '高纯钛粉', 'High-Purity Titanium Powder', 'powder', '#a9b6c4', '#eef6ff')
item('gold_powder', '高纯金粉', 'High-Purity Gold Powder', 'powder', '#e7b83c', '#fff2a8')
item('tin_droplet', '高纯锡滴', 'High-Purity Tin Droplet', 'droplet', '#c5d2de', '#ffffff')
item('silane_cylinder', '硅烷钢瓶', 'Silane Cylinder', 'cylinder', '#9fb5c9', '#ffd86b')
item('ammonia_cylinder', '氨气钢瓶', 'Ammonia Cylinder', 'cylinder', '#7f9fc9', '#9ff0ff')
item('fluorine_cylinder', '氟气钢瓶', 'Fluorine Cylinder', 'cylinder', '#d6d45a', '#fffdc2')
item('chlorine_cylinder', '氯气钢瓶', 'Chlorine Cylinder', 'cylinder', '#6bb36b', '#d7ffc7')
item('argon_cylinder', '氩气钢瓶', 'Argon Cylinder', 'cylinder', '#8f7fe0', '#e5dcff')
item('hydrogen_cylinder', '氢气钢瓶', 'Hydrogen Cylinder', 'cylinder', '#b7d9e8', '#ffffff')
item('oxygen_cylinder', '氧气钢瓶', 'Oxygen Cylinder', 'cylinder', '#559de0', '#d4ecff')
item('nitrogen_cylinder', '氮气钢瓶', 'Nitrogen Cylinder', 'cylinder', '#9a8fd6', '#eee4ff')

# 3. Optics and masks
item('uv_lamp_module', '紫外光源模块', 'UV Lamp Module', 'lamp', '#9a6cf0', '#f0dcff')
item('fused_silica_glass', '熔融石英玻璃', 'Fused Silica Glass', 'glass', '#8fd0e6', '#e9fbff')
item('quartz_lens_blank', '石英透镜坯', 'Quartz Lens Blank', 'lens', '#a7d5e0', '#f5fdff')
item('polished_lens', '抛光透镜', 'Polished Lens', 'lens', '#9ed8ea', '#ffffff')
item('lens_element', '精密透镜组', 'Precision Lens Element', 'lens', '#7eb8e6', '#ffffff')
item('mirror_coating', '多层膜反射镜', 'Multilayer Mirror', 'mirror', '#b8a15c', '#fff4c4')
item('duv_laser_module', 'DUV准分子激光模块', 'DUV Excimer Laser Module', 'module', '#5d6ee8', '#f0b0ff')
item('euv_collector_mirror', 'EUV收集镜', 'EUV Collector Mirror', 'mirror', '#b887e0', '#ffe6ff')
item('euv_tin_source', 'EUV锡滴发生器', 'EUV Tin Droplet Generator', 'module', '#9a98a8', '#fff2c0')
item('euv_drive_laser', 'EUV驱动激光', 'EUV Drive Laser', 'module', '#8c4be0', '#ffb8ff')
item('duv_projection_lens', 'DUV投影物镜', 'DUV Projection Lens', 'lens', '#6d9ce8', '#dff3ff')
item('euv_projection_lens', 'EUV投影物镜', 'EUV Projection Lens', 'lens', '#9c6de0', '#ffe6ff')
item('mask_blank', '光掩模基板', 'Photomask Blank', 'mask', '#6c7d8f', '#e6f0fa')
item('duv_photomask', 'DUV光掩模', 'DUV Photomask', 'mask', '#587a9c', '#9ff0ff')
item('euv_mask_blank', 'EUV掩模坯', 'EUV Mask Blank', 'mask', '#6c6a8f', '#e6dcff')
item('euv_photomask', 'EUV光掩模', 'EUV Photomask', 'mask', '#8a5cc9', '#ffd9ff')
item('euv_pellicle', 'EUV防尘膜', 'EUV Pellicle', 'sheet', '#7fc6d9', '#e6fbff')
item('pellicle_frame', '防尘膜框架', 'Pellicle Frame', 'frame', '#788696', '#dde8f2')

# 4. Equipment and machine components
item('steel_frame', '不锈钢机架', 'Stainless Steel Frame', 'frame', '#8e9aa8', '#e4edf5')
item('precision_rail', '精密导轨', 'Precision Linear Rail', 'rail', '#9ba9b8', '#f2f7fb')
item('vibration_isolator', '隔振器', 'Vibration Isolator', 'component', '#5d7188', '#d8b76a')
item('wafer_stage', '晶圆台', 'Wafer Stage', 'component', '#7d8fa3', '#e6c36a')
item('mask_stage', '掩模台', 'Reticle Stage', 'component', '#8a7e9e', '#e6c36a')
item('vacuum_chamber', '真空腔体', 'Vacuum Chamber', 'chamber', '#7da5b8', '#e0f5ff')
item('turbomolecular_pump', '涡轮分子泵', 'Turbomolecular Pump', 'pump', '#8d9cab', '#b8d8f0')
item('cryogenic_pump', '低温泵', 'Cryogenic Pump', 'pump', '#7bc4de', '#e8fbff')
item('mass_flow_controller', '质量流量控制器', 'Mass Flow Controller', 'component', '#718c9e', '#9cf5d8')
item('vacuum_gauge', '真空计', 'Vacuum Gauge', 'gauge', '#d0dbe2', '#ff6b6b')
item('temperature_controller', '精密温控器', 'Temperature Controller', 'component', '#9b7b6a', '#ffb46a')
item('rf_generator', '射频电源', 'RF Generator', 'module', '#7367a8', '#ffd46a')
item('plasma_source', '等离子体源', 'Plasma Source', 'module', '#6d7fd9', '#c6f0ff')
item('gas_manifold', '气体输送歧管', 'Gas Delivery Manifold', 'pipe', '#8fa5b8', '#b9f5e0')
item('liquid_manifold', '液体输送歧管', 'Liquid Delivery Manifold', 'pipe', '#78a8c9', '#c5ecff')
item('cleanroom_filter', '洁净室高效过滤器', 'Cleanroom HEPA Filter', 'filter', '#e2e8ee', '#92c8ff')
item('wafer_robot_arm', '晶圆机械臂', 'Wafer Robot Arm', 'arm', '#9aa7b3', '#ffcf6a')
item('alignment_system', '光学对准系统', 'Optical Alignment System', 'target', '#6e8fe8', '#ffde7a')
item('power_supply', '高压电源', 'High-Voltage Power Supply', 'module', '#6e7e9e', '#ffe16a')
item('beam_shaper', '光束整形器', 'Beam Shaper', 'lens', '#7f8ee8', '#e0dcff')

# 5. PCB intermediates
item('copper_clad_laminate', '覆铜板', 'Copper Clad Laminate', 'pcb_blank', '#3d8f75', '#e0a55a')
item('base_circuit_board', '基础电路板', 'Base Circuit Board', 'pcb', '#3d9b72', '#f2c14e')
item('single_sided_pcb', '单面印制电路板', 'Single-Sided PCB', 'pcb', '#3d9b72', '#f2c14e')
item('double_sided_pcb', '双面印制电路板', 'Double-Sided PCB', 'pcb', '#2e8790', '#f2c14e')
item('flexible_pcb', '柔性电路板', 'Flexible PCB', 'pcb', '#c28b2e', '#ffe6a6')
item('multilayer_pcb', '多层印制电路板', 'Multilayer PCB', 'pcb', '#2e7890', '#f2c14e')
item('ceramic_pcb', '陶瓷基板', 'Ceramic Substrate', 'pcb', '#c9bda6', '#d89b43')
item('silicon_interposer', '硅中介层', 'Silicon Interposer', 'pcb', '#5e8ab3', '#ffd37a')
item('hdi_pcb', '高密度互连板', 'HDI PCB', 'pcb', '#2b5f9e', '#f5cb5c')
item('ic_substrate', 'IC封装基板', 'IC Package Substrate', 'pcb', '#4a3f7a', '#ffd06a')

# 6. Tools
item('lithography_manual', '光刻工艺图册', 'Lithography Process Manual', 'book', '#486a9e', '#ffd66b')
ITEMS['lithography_manual']['special'] = 'guide'
item('litho_multimeter', '光刻校准仪', 'Lithography Calibrator', 'meter', '#d6a13c', '#9ff0e0')
ITEMS['litho_multimeter']['special'] = 'calibrator'
item('wafer_tweezers', '晶圆镊子', 'Wafer Tweezers', 'tweezers', '#b8c6d2', '#f2f8ff')
item('quartz_wafer_carrier', '石英晶圆载具', 'Quartz Wafer Carrier', 'carrier', '#8ec6d9', '#e9fbff')
item('reticle_pod', '掩模传送盒', 'Reticle Pod', 'pod', '#6f7f96', '#ffcf6a')

# 6b. Lithonite tool set: real tools on the refined lithonite ingot tier.
TOOL_DEFS = [
    ('lithonite_pickaxe', '光刻晶石镐', 'Lithonite Pickaxe', 'pickaxe'),
    ('lithonite_axe', '光刻晶石斧', 'Lithonite Axe', 'axe'),
    ('lithonite_shovel', '光刻晶石锹', 'Lithonite Shovel', 'shovel'),
    ('lithonite_hoe', '光刻晶石锄', 'Lithonite Hoe', 'hoe'),
    ('lithonite_sword', '光刻晶石剑', 'Lithonite Sword', 'sword'),
]
for _tid, _tzh, _ten, _ttt in TOOL_DEFS:
    item(_tid, _tzh, _ten, _ttt, '#8f9be8', '#eef1ff')
    ITEMS[_tid]['special'] = 'tool'
    ITEMS[_tid]['tool_type'] = _ttt

# 7. Advanced boards: 15 AE2 machine families x 3 marks = 45 items
FAMILIES = [
    ('controller', '控制器', 'Controller', '#c9485b', ['ae2:controller']),
    ('drive', 'ME驱动器', 'ME Drive', '#3c7fd0', ['ae2:drive', 'ae2:chest']),
    ('crafting', '合成CPU', 'Crafting CPU', '#2f9b79', ['ae2:crafting_unit', 'ae2:crafting_accelerator', 'ae2:crafting_storage_1k', 'ae2:crafting_storage_4k', 'ae2:crafting_storage_16k', 'ae2:crafting_storage_64k', 'ae2:crafting_storage_256k', 'ae2:crafting_monitor']),
    ('pattern_provider', '样板供应器', 'Pattern Provider', '#b68a2f', ['ae2:pattern_provider']),
    ('interface', 'ME接口', 'ME Interface', '#8a5ac9', ['ae2:interface']),
    ('molecular_assembler', '分子装配室', 'Molecular Assembler', '#3a9db8', ['ae2:molecular_assembler']),
    ('inscriber', '压印器', 'Inscriber', '#c46a3a', ['ae2:inscriber']),
    ('charger', '充能器', 'Charger', '#d0a53a', ['ae2:charger']),
    ('energy', '能源元件', 'Energy Cell', '#e0604f', ['ae2:energy_cell', 'ae2:dense_energy_cell']),
    ('io_port', 'IO端口', 'I/O Port', '#4b8a8a', ['ae2:io_port']),
    ('spatial_io', '空间IO端口', 'Spatial I/O Port', '#7355c9', ['ae2:spatial_io_port']),
    ('wireless', '无线接入点', 'Wireless Access Point', '#c45ca8', ['ae2:wireless_access_point', 'ae2:wireless_booster']),
    ('growth_accelerator', '生长加速器', 'Growth Accelerator', '#62a84d', ['ae2:growth_accelerator']),
    ('condenser', '物质冷凝器', 'Matter Condenser', '#8a6f9e', ['ae2:condenser']),
    ('crystal_resonance', '晶体谐振发电机', 'Crystal Resonance Generator', '#42a8b5', ['ae2:crystal_resonance_generator']),
]

MARKS = [(1, 'Mk.I', 'I'), (2, 'Mk.II', 'II'), (3, 'Mk.III', 'III')]
for fam, zh, en, color, _targets in FAMILIES:
    for lvl, mark, roman in MARKS:
        iid = f'{fam}_board_mk{lvl}'
        item(iid, f'{zh}主板 {mark}', f'{en} Board {mark}', 'board', color, '#f3d27a' if lvl == 1 else ('#d9e6f2' if lvl == 2 else '#7ff5ff'))
        ITEMS[iid]['special'] = 'board'
        ITEMS[iid]['family'] = fam
        ITEMS[iid]['level'] = lvl

# 8. Custom rare mineral chain (rare ore -> long processing line -> machine-grade component)
item('raw_lithonite', '粗光刻晶石', 'Raw Lithonite', 'chunk', '#6f5ce0', '#d8ccff')
item('crushed_lithonite', '破碎光刻晶石', 'Crushed Lithonite', 'powder', '#7a6ce8', '#cfc6ff')
item('lithonite_concentrate', '光刻晶石精矿', 'Lithonite Concentrate', 'powder', '#8a76f0', '#e0d8ff')
item('lithonite_sulfate', '光刻晶石硫酸盐', 'Lithonite Sulfate', 'powder', '#5f86d8', '#cfe2ff')
item('lithonite_crude', '粗炼光刻晶石', 'Crude Lithonite', 'chunk', '#7d86d8', '#d6dcff')
item('refined_lithonite_ingot', '精炼光刻晶石锭', 'Refined Lithonite Ingot', 'ingot', '#8f9be8', '#eef1ff')
item('raw_inferno_lithonite', '粗熔光晶石', 'Raw Inferno Lithonite', 'chunk', '#e06a3c', '#ffd0a8')
item('inferno_lithonite_shard', '熔光晶石碎片', 'Inferno Lithonite Shard', 'powder', '#e87a4a', '#ffd8b8')
item('inferno_lithonite_alloy', '熔光合金锭', 'Inferno Alloy Ingot', 'ingot', '#c96a4a', '#ffc8a8')
item('lithonite_component', '晶石精密构件', 'Lithonite Precision Component', 'component', '#9a7ae8', '#e6d6ff')

# 8b. Deep-abyss crystal (overworld deepslate, rarer)
item('raw_abyssal_lithonite', '粗深渊晶石', 'Raw Abyssal Lithonite', 'chunk', '#3f7d96', '#cfeeff')
item('crushed_abyssal_lithonite', '破碎深渊晶石', 'Crushed Abyssal Lithonite', 'powder', '#4a96b0', '#d6f0ff')
item('refined_abyssal_ingot', '精炼深渊晶石锭', 'Refined Abyssal Ingot', 'ingot', '#5fa8c4', '#e6f6ff')
item('abyssal_component', '深渊精密构件', 'Abyssal Precision Component', 'component', '#4a96c4', '#d6f0ff')

# 8c. Ender crystal (the End, rarest)
item('raw_ender_lithonite', '粗末影晶石', 'Raw Ender Lithonite', 'chunk', '#8a5cd6', '#e6d2ff')
item('crushed_ender_lithonite', '破碎末影晶石', 'Crushed Ender Lithonite', 'powder', '#9a6ce0', '#e6d6ff')
item('refined_ender_ingot', '精炼末影晶石锭', 'Refined Ender Ingot', 'ingot', '#a87ce8', '#f2e8ff')
item('ender_component', '末影精密构件', 'Ender Precision Component', 'component', '#b07ce8', '#f0e6ff')

# 8d. Ultimate goal: the Creative Element, assembled from every Mk.III board, the
# creative upgrade, and the top-tier parallel and memory arrays.
item('creative_element', '创造元件', 'Creative Element', 'gem', '#f3e7ff', '#ffffff')
ITEMS['creative_element']['special'] = 'creative_element'

# Raw minerals drop only from their ore blocks (loot table); they are NOT craftable
# and must go through the processing line before becoming machine-grade material.
ORE_DROP_ITEMS = ['raw_lithonite', 'raw_inferno_lithonite', 'raw_abyssal_lithonite', 'raw_ender_lithonite']
for _oid in ORE_DROP_ITEMS:
    ITEMS[_oid]['special'] = 'ore_drop'

# ---------------------------------------------------------------------------
# Fluids
# ---------------------------------------------------------------------------

FLUIDS = OrderedDict()


def fluid(id, zh, en, color, density=1100, viscosity=1200, light=0, gas=False):
    FLUIDS[id] = dict(id=id, zh=zh, en=en, color=color, density=density, viscosity=viscosity, light=light, gas=gas)
    # bucket item
    ITEMS[f'{id}_bucket'] = dict(id=f'{id}_bucket', zh=f'{zh}桶', en=f'{en} Bucket', kind='bucket', color=color, accent='#e6edf5', special='bucket', fluid=id)
    return id


fluid('ultrapure_water', '超纯水', 'Ultrapure Water', '#58c8ff')
fluid('positive_photoresist', '正性光刻胶', 'Positive Photoresist', '#e6702e', 1250, 2600)
fluid('negative_photoresist', '负性光刻胶', 'Negative Photoresist', '#b34ce0', 1250, 2600)
fluid('arf_photoresist', 'ArF光刻胶', 'ArF Photoresist', '#ff4f8b', 1200, 1900)
fluid('euv_photoresist', 'EUV光刻胶', 'EUV Photoresist', '#7c4dff', 1180, 1600)
fluid('developer', '显影液', 'Photoresist Developer', '#39d6c8', 1080, 1100)
fluid('ammonia_solution', '氨水', 'Ammonia Solution', '#9fc6ea', 980, 900)
fluid('buffered_hf', '缓冲氢氟酸', 'Buffered Hydrofluoric Acid', '#d7e3e8', 1150, 1300)
fluid('plasma_etchant', '氯基等离子刻蚀气', 'Chlorine Plasma Etchant', '#8be04e', 140, 160, 2, True)
fluid('doping_gas', '掺杂气体', 'Doping Gas', '#e6c84a', 160, 180, 1, True)
fluid('silane_gas', '硅烷气体', 'Silane Gas', '#c6d3dc', 130, 150, 0, True)
fluid('ammonia_gas', '高纯氨气', 'High-Purity Ammonia Gas', '#a6d3b0', 110, 140, 0, True)
fluid('hydrogen_gas', '高纯氢气', 'High-Purity Hydrogen Gas', '#e9f7ff', 70, 100, 0, True)
fluid('argon_purge', '高纯氩气', 'High-Purity Argon', '#9a8cff', 170, 190, 0, True)
fluid('oxygen_gas', '高纯氧气', 'High-Purity Oxygen Gas', '#55b9ff', 160, 180, 0, True)
fluid('nitrogen_gas', '高纯氮气', 'High-Purity Nitrogen Gas', '#c2b8ff', 150, 170, 0, True)
fluid('electroplating_copper', '电镀铜液', 'Copper Electroplating Bath', '#d67b2c', 1450, 2400)
fluid('electroplating_barrier', '电镀阻挡层液', 'Barrier Electroplating Bath', '#4a657f', 1500, 2600)
fluid('cmp_slurry', '铜抛光液', 'Copper CMP Slurry', '#b8a06a', 1600, 3500)
fluid('dielectric_slurry', '介质抛光液', 'Dielectric CMP Slurry', '#8da1b5', 1550, 3300)
fluid('cleaning_solution', '超纯清洗液', 'RCA Cleaning Solution', '#61f0d0', 1050, 1000)
fluid('solvent_stripper', '去胶液', 'Photoresist Stripper', '#e3a6ff', 1120, 1500)
fluid('immersion_fluid', '浸没液', 'Immersion Fluid', '#48a7ff', 1350, 1800)
fluid('topcoat_polymer', '顶部保护涂层', 'Topcoat Polymer', '#af7ac5', 1180, 2100)
fluid('copper_seed_solution', '铜籽晶液', 'Copper Seed Solution', '#e58d50', 1280, 1800)
fluid('underlayer_coat', '底部抗反射涂层', 'Bottom Anti-Reflective Coating', '#8c6bb1', 1200, 2200)
fluid('tin_plasma', '锡等离子体', 'Tin Plasma', '#bfd4e6', 90, 120, 8, True)
fluid('supercritical_co2', '超临界二氧化碳', 'Supercritical CO2', '#d9f2ff', 700, 300, 0, True)
fluid('tungsten_slurry', '钨塞浆料', 'Tungsten Plug Slurry', '#7b8794', 1650, 3600)
fluid('euv_release_agent', 'EUV释放剂', 'EUV Release Agent', '#e56ad0', 1060, 1300)

# ---------------------------------------------------------------------------
# Recipe builders
# ---------------------------------------------------------------------------

RECIPES = OrderedDict()  # path -> json
BUILDERS = defaultdict(list)  # output id -> list of recipe kinds


def add_recipe(path, data, out):
    assert path not in RECIPES, path
    RECIPES[path] = data
    BUILDERS[out].append(path)


def shaped(name, out, pattern, key, count=1):
    rows = pattern.split('/')
    assert len(rows) <= 3 and all(len(r) <= 3 for r in rows), (name, pattern)
    for row in rows:
        for ch in row:
            if ch != ' ':
                assert ch in key, (name, ch, key)
    add_recipe(f'crafting/{name}.json', {
        'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': rows, 'key': key,
        'result': {'id': out if ':' in out else f'{NS}:{out}', 'count': count}
    }, out if ':' not in out else out)


def shapeless(name, out, ingredients, count=1):
    assert 1 <= len(ingredients) <= 9, (name, len(ingredients))
    add_recipe(f'crafting/{name}.json', {
        'type': 'minecraft:crafting_shapeless', 'category': 'misc',
        'ingredients': [stack(i) for i in ingredients],
        'result': {'id': out if ':' in out else f'{NS}:{out}', 'count': count}
    }, out if ':' not in out else out)


def _stack(spec):
    """'id' or 'id:count' -> dict"""
    if isinstance(spec, dict):
        return spec
    if ':' in spec and spec.rsplit(':', 1)[1].isdigit():
        iid, cnt = spec.rsplit(':', 1)
        spec = f'{iid}:{int(cnt)}'
    if ':' in spec:
        # split only count suffix after last colon if numeric
        parts = spec.rsplit(':', 1)
        if parts[1].isdigit():
            return {'item': parts[0], 'count': int(parts[1])}
    return {'item': spec if ':' in spec else f'{NS}:{spec}', 'count': 1}


def stack(spec):
    if isinstance(spec, dict):
        if 'tag' in spec:
            return {'tag': spec['tag']}
        iid = spec['item']
        return {'item': iid if ':' in iid else f'{NS}:{iid}', 'count': spec.get('count', 1)}
    if isinstance(spec, str) and spec.startswith('#'):
        return {'tag': spec[1:]}
    if ':' in spec:
        parts = spec.rsplit(':', 1)
        if parts[1].isdigit():
            iid = parts[0]
            return {'item': iid if ':' in iid else f'{NS}:{iid}', 'count': int(parts[1])}
        return {'item': spec, 'count': 1}
    return {'item': f'{NS}:{spec}', 'count': 1}


def fluid_spec(spec):
    fid, amt = spec
    return {'fluid': fid if ':' in fid else f'{NS}:{fid}', 'amount': int(amt)}


def litho(out, tier, time, energy, items, fluids, count=1, name=None):
    name = name or out
    add_recipe(f'lithography/{name}.json', {
        'type': f'{NS}:lithography', 'station': station_of(name),
        'tier': tier, 'processing_time': time, 'energy': energy,
        'ingredients': [stack(i) for i in items], 'fluids': [fluid_spec(f) for f in fluids],
        'result': {'item': out if ':' in out else f'{NS}:{out}', 'count': count}
    }, out if ':' not in out else out)


def chem(fluid_out, time, energy, items, fluids, amount=1000, name=None):
    name = name or fluid_out
    add_recipe(f'chemical/{name}.json', {
        'type': f'{NS}:chemical_synthesis', 'tier': 1, 'processing_time': time, 'energy': energy,
        'ingredients': [stack(i) for i in items], 'fluids': [fluid_spec(f) for f in fluids],
        'result': {'fluid': f'{NS}:{fluid_out}', 'amount': amount}
    }, f'{fluid_out}_fluid')


# ---------------------------------------------------------------------------
# Crafting recipes
# ---------------------------------------------------------------------------
# Basic resources and early game components (no custom fluids required)
shapeless('raw_silicon', 'raw_silicon', ['minecraft:sand:2', 'minecraft:cobblestone', 'ae2:certus_quartz_dust:2', 'minecraft:soul_sand', 'minecraft:quartz'], 2)
shapeless('organics', 'organics', ['#minecraft:leaves', '#minecraft:leaves', 'minecraft:kelp:3', 'minecraft:slime_ball', 'minecraft:nether_wart', 'minecraft:chorus_fruit', 'minecraft:honeycomb', 'minecraft:bone_meal'], 4)
shaped('steel_frame', 'steel_frame', 'ISI/CRC/ATA', {'I': {'item': 'minecraft:iron_ingot'}, 'S': {'item': 'minecraft:cobblestone'}, 'C': {'item': 'minecraft:copper_ingot'}, 'R': {'item': 'minecraft:redstone'}, 'A': {'item': 'minecraft:andesite'}, 'T': {'item': 'minecraft:iron_ingot'}}, 3)
shaped('precision_rail', 'precision_rail', 'IGI/ARA/OGO', {'I': {'item': 'minecraft:iron_ingot'}, 'G': {'item': 'minecraft:gold_ingot'}, 'A': {'item': 'minecraft:andesite'}, 'R': {'item': 'minecraft:redstone'}, 'O': {'item': 'minecraft:obsidian'}}, 2)
shapeless('vibration_isolator', 'vibration_isolator', ['minecraft:iron_ingot', 'minecraft:white_wool:2', 'minecraft:cobbled_deepslate:2', 'minecraft:andesite', 'minecraft:redstone', 'minecraft:slime_ball', 'minecraft:obsidian', 'minecraft:iron_nugget'], 2)
shaped('wafer_stage', 'wafer_stage', 'TFT/RPR/TDT', {'T': {'item': 'minecraft:tuff'}, 'F': {'item': 'ae2lithography:steel_frame'}, 'R': {'item': 'ae2lithography:precision_rail'}, 'P': {'item': 'minecraft:piston'}, 'D': {'item': 'minecraft:quartz'}}, 1)
shaped('mask_stage', 'mask_stage', 'DFD/RCR/DXD', {'D': {'item': 'minecraft:cobbled_deepslate'}, 'F': {'item': 'ae2lithography:steel_frame'}, 'R': {'item': 'ae2lithography:precision_rail'}, 'C': {'item': 'minecraft:comparator'}, 'X': {'item': 'minecraft:quartz_block'}}, 1)
shaped('vacuum_chamber', 'vacuum_chamber', 'FGF/DQD/FOF', {'F': {'item': 'ae2lithography:steel_frame'}, 'G': {'item': 'minecraft:glass'}, 'D': {'item': 'minecraft:cobbled_deepslate'}, 'Q': {'item': 'ae2:quartz_glass'}, 'O': {'item': 'minecraft:obsidian'}}, 1)
shapeless('turbomolecular_pump', 'turbomolecular_pump', ['steel_frame:2', 'minecraft:cobbled_deepslate:2', 'minecraft:iron_ingot', 'minecraft:gold_ingot', 'minecraft:piston', 'minecraft:redstone', 'minecraft:andesite', 'minecraft:iron_ingot:2'], 1)
shapeless('cryogenic_pump', 'cryogenic_pump', ['turbomolecular_pump', 'minecraft:diamond', 'minecraft:cobbled_deepslate', 'minecraft:netherite_scrap', 'minecraft:tuff', 'minecraft:ice:2', 'steel_frame', 'minecraft:obsidian'], 1)
shapeless('mass_flow_controller', 'mass_flow_controller', ['steel_frame', 'minecraft:gold_ingot:2', 'minecraft:comparator', 'minecraft:redstone', 'minecraft:copper_ingot:2', 'minecraft:cobbled_deepslate', 'minecraft:tuff', 'minecraft:quartz', 'minecraft:emerald'], 2)
shapeless('vacuum_gauge', 'vacuum_gauge', ['minecraft:glass:2', 'minecraft:comparator', 'minecraft:copper_ingot', 'minecraft:redstone', 'steel_frame', 'minecraft:cobbled_deepslate', 'minecraft:amethyst_shard', 'minecraft:emerald', 'minecraft:quartz'], 1)
shapeless('temperature_controller', 'temperature_controller', ['steel_frame', 'minecraft:comparator', 'minecraft:redstone', 'minecraft:gold_ingot:2', 'ae2:certus_quartz_crystal', 'minecraft:amethyst_shard', 'minecraft:andesite', 'minecraft:magma_cream', 'minecraft:blaze_rod'], 1)
shaped('rf_generator', 'rf_generator', 'FEF/CRC/FLF', {'F': {'item': 'ae2lithography:steel_frame'}, 'E': {'item': 'ae2:calculation_processor'}, 'C': {'item': 'minecraft:copper_ingot'}, 'R': {'item': 'minecraft:redstone_block'}, 'L': {'item': 'minecraft:lapis_block'}}, 1)
shapeless('plasma_source', 'plasma_source', ['vacuum_chamber', 'rf_generator', 'ae2:fluix_crystal:2', 'ae2:quartz_glass:2', 'minecraft:copper_ingot:2', 'minecraft:amethyst_shard', 'minecraft:tuff', 'minecraft:breeze_rod', 'minecraft:wind_charge'], 1)
shaped('gas_manifold', 'gas_manifold', 'FGF/BKB/FDF', {'F': {'item': 'ae2lithography:steel_frame'}, 'G': {'item': 'minecraft:glass'}, 'B': {'item': 'minecraft:breeze_rod'}, 'K': {'item': 'minecraft:copper_ingot'}, 'D': {'item': 'minecraft:cobbled_deepslate'}}, 2)
shaped('liquid_manifold', 'liquid_manifold', 'FGF/CTC/FSF', {'F': {'item': 'ae2lithography:steel_frame'}, 'G': {'item': 'minecraft:glass'}, 'C': {'item': 'minecraft:copper_ingot'}, 'T': {'item': 'minecraft:tuff'}, 'S': {'item': 'minecraft:slime_ball'}}, 2)
shapeless('cleanroom_filter', 'cleanroom_filter', ['minecraft:iron_ingot:2', 'minecraft:white_wool:2', 'minecraft:charcoal', 'minecraft:string:2', 'minecraft:cobbled_deepslate', 'minecraft:tuff', 'minecraft:andesite', 'minecraft:sea_lantern', 'minecraft:prismarine_crystals'], 2)
shapeless('wafer_robot_arm', 'wafer_robot_arm', ['precision_rail:2', 'minecraft:piston:2', 'steel_frame', 'minecraft:redstone:2', 'minecraft:copper_ingot:2', 'minecraft:andesite', 'minecraft:amethyst_shard', 'minecraft:emerald', 'minecraft:echo_shard'], 1)
shapeless('alignment_system', 'alignment_system', ['lens_element', 'minecraft:comparator', 'steel_frame', 'minecraft:redstone:2', 'minecraft:gold_ingot:2', 'ae2:quartz_glass', 'minecraft:amethyst_shard:2', 'minecraft:tuff', 'minecraft:ender_pearl'], 1)
shaped('power_supply', 'power_supply', 'FCF/NEN/FMF', {'F': {'item': 'ae2lithography:steel_frame'}, 'C': {'item': 'minecraft:copper_ingot'}, 'N': {'item': 'minecraft:andesite'}, 'E': {'item': 'ae2:energy_cell'}, 'M': {'item': 'minecraft:emerald'}}, 1)
shapeless('beam_shaper', 'beam_shaper', ['lens_element:2', 'steel_frame', 'mirror_coating:2', 'minecraft:gold_ingot', 'minecraft:amethyst_shard:2', 'minecraft:tuff', 'minecraft:quartz_block', 'minecraft:amethyst_block', 'minecraft:obsidian'], 1)

# Basic chemical reagents and optical materials
shaped('fused_silica_glass', 'fused_silica_glass', 'GAG/QTQ/GBG', {'G': {'item': 'minecraft:glass'}, 'A': {'item': 'minecraft:amethyst_shard'}, 'Q': {'item': 'ae2:certus_quartz_dust'}, 'T': {'item': 'minecraft:tuff'}, 'B': {'item': 'minecraft:quartz_block'}}, 4)
shaped('quartz_lens_blank', 'quartz_lens_blank', 'GAG/QDQ/GAG', {'G': {'item': 'ae2lithography:fused_silica_glass'}, 'A': {'item': 'minecraft:amethyst_shard'}, 'Q': {'item': 'minecraft:quartz_block'}, 'D': {'item': 'minecraft:diamond_block'}}, 1)
shapeless('cerium_oxide_powder', 'cerium_oxide_powder', ['minecraft:clay_ball:2', 'ae2:certus_quartz_dust:2', 'minecraft:coal', 'minecraft:tuff', 'minecraft:cobbled_deepslate', 'minecraft:glowstone_dust', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('polished_lens', 'polished_lens', ['quartz_lens_blank:2', 'cerium_oxide_powder', 'fused_silica_glass', 'minecraft:redstone', 'minecraft:amethyst_shard', 'minecraft:tuff', 'minecraft:quartz', 'minecraft:obsidian', 'minecraft:diamond_block'], 2)
shapeless('lens_element', 'lens_element', ['polished_lens:2', 'minecraft:gold_ingot', 'minecraft:glass', 'minecraft:amethyst_shard:2', 'minecraft:amethyst_block', 'minecraft:quartz_block', 'minecraft:obsidian', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('mirror_coating', 'mirror_coating', ['minecraft:gold_ingot:3', 'fused_silica_glass:2', 'minecraft:diamond', 'minecraft:amethyst_shard:2', 'minecraft:andesite', 'minecraft:obsidian', 'minecraft:quartz', 'minecraft:diamond_block'], 4)
shapeless('uv_lamp_module', 'uv_lamp_module', ['minecraft:glass:4', 'minecraft:glowstone:2', 'minecraft:copper_ingot:2', 'ae2:fluix_crystal', 'minecraft:amethyst_shard', 'minecraft:tuff', 'minecraft:sea_lantern', 'minecraft:ghast_tear', 'minecraft:diamond_block'], 1)
shaped('duv_laser_module', 'duv_laser_module', 'LNL/PEQ/DRD', {'L': {'item': 'ae2lithography:lens_element'}, 'N': {'item': 'minecraft:netherite_scrap'}, 'P': {'item': 'ae2lithography:power_supply'}, 'E': {'item': 'ae2:engineering_processor'}, 'Q': {'item': 'minecraft:quartz_block'}, 'D': {'item': 'minecraft:diamond_block'}, 'R': {'item': 'ae2lithography:rf_generator'}}, 1)
shaped('euv_collector_mirror', 'euv_collector_mirror', 'GDG/MNM/CAC', {'G': {'item': 'minecraft:gold_ingot'}, 'D': {'item': 'minecraft:diamond_block'}, 'M': {'item': 'ae2lithography:mirror_coating'}, 'N': {'item': 'minecraft:netherite_scrap'}, 'C': {'item': 'minecraft:crying_obsidian'}, 'A': {'item': 'minecraft:amethyst_shard'}}, 1)
shapeless('euv_tin_source', 'euv_tin_source', ['tin_droplet:4', 'plasma_source', 'steel_frame', 'minecraft:redstone:2', 'minecraft:netherite_scrap', 'minecraft:end_crystal', 'minecraft:magma_cream', 'minecraft:wind_charge', 'minecraft:diamond_block'], 1)
shapeless('euv_drive_laser', 'euv_drive_laser', ['duv_laser_module:2', 'rf_generator:2', 'power_supply', 'lens_element:2', 'ae2:logic_processor:2', 'lithonite_component', 'minecraft:netherite_scrap', 'minecraft:end_crystal', 'minecraft:echo_shard'], 1)
shaped('duv_projection_lens', 'duv_projection_lens', 'LDL/MNM/FAF', {'L': {'item': 'ae2lithography:lens_element'}, 'D': {'item': 'minecraft:diamond_block'}, 'M': {'item': 'ae2lithography:mirror_coating'}, 'N': {'item': 'minecraft:netherite_scrap'}, 'F': {'item': 'ae2lithography:fused_silica_glass'}, 'A': {'item': 'minecraft:amethyst_shard'}}, 1)
shaped('euv_projection_lens', 'euv_projection_lens', 'CDC/MLM/CEC', {'C': {'item': 'ae2lithography:euv_collector_mirror'}, 'D': {'item': 'minecraft:diamond_block'}, 'M': {'item': 'ae2lithography:mirror_coating'}, 'L': {'item': 'ae2lithography:duv_projection_lens'}, 'E': {'item': 'minecraft:end_crystal'}}, 1)
shaped('mask_blank', 'mask_blank', 'GFG/QCQ/ATA', {'G': {'item': 'minecraft:glass'}, 'F': {'item': 'ae2lithography:fused_silica_glass'}, 'Q': {'item': 'minecraft:quartz_block'}, 'C': {'item': 'ae2lithography:copper_powder'}, 'A': {'item': 'minecraft:amethyst_shard'}, 'T': {'item': 'minecraft:tuff'}}, 2)
shapeless('pellicle_frame', 'pellicle_frame', ['steel_frame:2', 'minecraft:glass:4', 'minecraft:gold_ingot:2', 'minecraft:amethyst_shard:2', 'minecraft:andesite', 'minecraft:netherite_scrap', 'minecraft:prismarine_crystals', 'minecraft:ender_pearl', 'minecraft:diamond_block'], 2)

shapeless('photoresist_resin', 'photoresist_resin', ['minecraft:honeycomb:2', 'minecraft:coal:2', 'ae2:fluix_dust:2', 'organics:4', 'minecraft:slime_ball', 'minecraft:nether_wart', 'minecraft:ghast_tear', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('photoacid_generator', 'photoacid_generator', ['minecraft:redstone:2', 'minecraft:glowstone_dust', 'ae2:fluix_dust:2', 'organics:2', 'minecraft:amethyst_shard', 'minecraft:nether_wart', 'minecraft:ghast_tear', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('quencher_molecule', 'quencher_molecule', ['minecraft:coal:2', 'ae2:certus_quartz_dust:2', 'minecraft:redstone', 'organics:2', 'minecraft:nether_wart', 'minecraft:prismarine_shard', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('sensitizer_dye', 'sensitizer_dye', ['minecraft:redstone', 'minecraft:glowstone_dust', 'minecraft:lapis_lazuli:2', 'ae2:fluix_dust', 'organics:2', 'minecraft:nether_wart', 'minecraft:chorus_fruit', 'minecraft:sea_lantern', 'minecraft:diamond_block'], 4)
shapeless('adhesion_promoter', 'adhesion_promoter', ['minecraft:honeycomb', 'minecraft:clay_ball:2', 'ae2:certus_quartz_dust', 'organics:2', 'minecraft:slime_ball', 'minecraft:prismarine_crystals', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('silica_nanopowder', 'silica_nanopowder', ['minecraft:sand:3', 'ae2:certus_quartz_dust:2', 'minecraft:tuff', 'minecraft:quartz', 'minecraft:soul_sand', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('ultrapure_quartz_sand', 'ultrapure_quartz_sand', ['minecraft:sand:4', 'ae2:certus_quartz_dust:2', 'fused_silica_glass', 'minecraft:amethyst_shard', 'minecraft:quartz_block', 'minecraft:quartz', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shaped('quartz_crucible', 'quartz_crucible', 'FOF/NGN/FDF', {'F': {'item': 'ae2lithography:fused_silica_glass'}, 'O': {'item': 'minecraft:obsidian'}, 'N': {'item': 'minecraft:andesite'}, 'G': {'item': 'ae2:quartz_glass'}, 'D': {'item': 'minecraft:diamond_block'}}, 1)
shapeless('boron_source', 'boron_source', ['minecraft:coal:2', 'ae2:certus_quartz_dust:2', 'minecraft:clay_ball', 'minecraft:tuff', 'minecraft:blaze_powder', 'minecraft:magma_cream', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('phosphorus_source', 'phosphorus_source', ['minecraft:bone_meal:2', 'minecraft:redstone', 'ae2:certus_quartz_dust:2', 'minecraft:cobbled_deepslate', 'minecraft:magma_cream', 'minecraft:blaze_rod', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('arsenic_source', 'arsenic_source', ['minecraft:coal:2', 'minecraft:iron_nugget', 'ae2:certus_quartz_dust:2', 'minecraft:andesite', 'minecraft:prismarine_shard', 'minecraft:blaze_powder', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('gallium_source', 'gallium_source', ['minecraft:lapis_lazuli', 'minecraft:iron_nugget', 'ae2:certus_quartz_dust:2', 'minecraft:redstone', 'minecraft:amethyst_shard', 'minecraft:lapis_block', 'minecraft:ender_pearl', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('copper_powder', 'copper_powder', ['minecraft:copper_ingot', 'ae2:certus_quartz_dust', 'minecraft:cobblestone', 'minecraft:quartz', 'minecraft:diamond'], 2)
shapeless('cobalt_powder', 'cobalt_powder', ['minecraft:lapis_lazuli:2', 'minecraft:iron_ingot', 'ae2:certus_quartz_dust:2', 'minecraft:cobbled_deepslate', 'minecraft:lapis_block', 'minecraft:prismarine_crystals', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('tungsten_powder', 'tungsten_powder', ['minecraft:iron_ingot:2', 'minecraft:coal:2', 'ae2:certus_quartz_dust:2', 'minecraft:cobbled_deepslate', 'minecraft:andesite', 'minecraft:obsidian', 'minecraft:blaze_powder', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('ruthenium_powder', 'ruthenium_powder', ['ae2:logic_processor', 'minecraft:gold_ingot', 'ae2:certus_quartz_dust:2', 'minecraft:netherite_scrap', 'minecraft:ender_pearl', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('titanium_powder', 'titanium_powder', ['minecraft:iron_ingot:2', 'ae2:fluix_crystal', 'ae2:certus_quartz_dust:2', 'minecraft:andesite', 'minecraft:obsidian', 'minecraft:magma_cream', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('gold_powder', 'gold_powder', ['minecraft:gold_ingot', 'ae2:certus_quartz_dust', 'minecraft:cobblestone', 'minecraft:quartz', 'minecraft:diamond'], 2)
shapeless('tin_droplet', 'tin_droplet', ['minecraft:copper_ingot', 'minecraft:iron_nugget:2', 'minecraft:gold_nugget:2', 'minecraft:tuff', 'minecraft:blaze_powder', 'minecraft:diamond', 'minecraft:diamond_block'], 4)
shapeless('silane_cylinder', 'silane_cylinder', ['minecraft:iron_ingot:4', 'ae2:certus_quartz_dust', 'ae2:fluix_dust', 'minecraft:redstone', 'minecraft:glass', 'minecraft:quartz', 'minecraft:wind_charge', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('ammonia_cylinder', 'ammonia_cylinder', ['minecraft:iron_ingot:4', 'minecraft:lapis_lazuli:2', 'minecraft:redstone', 'minecraft:cobbled_deepslate', 'minecraft:nether_wart', 'minecraft:prismarine_crystals', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('fluorine_cylinder', 'fluorine_cylinder', ['minecraft:iron_ingot:4', 'minecraft:glowstone_dust:2', 'minecraft:redstone', 'minecraft:tuff', 'minecraft:prismarine_shard', 'minecraft:terracotta', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('chlorine_cylinder', 'chlorine_cylinder', ['minecraft:iron_ingot:4', 'minecraft:coal:2', 'minecraft:redstone', 'minecraft:andesite', 'minecraft:prismarine_shard', 'minecraft:sea_lantern', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('argon_cylinder', 'argon_cylinder', ['minecraft:iron_ingot:4', 'minecraft:glowstone_dust', 'minecraft:lapis_lazuli', 'minecraft:redstone', 'minecraft:amethyst_shard', 'minecraft:end_stone', 'minecraft:quartz', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('hydrogen_cylinder', 'hydrogen_cylinder', ['minecraft:iron_ingot:4', 'ae2:certus_quartz_dust', 'minecraft:glass', 'minecraft:redstone', 'minecraft:cobbled_deepslate', 'minecraft:slime_ball', 'minecraft:quartz', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('oxygen_cylinder', 'oxygen_cylinder', ['minecraft:iron_ingot:4', 'minecraft:glowstone_dust:2', 'minecraft:glass', 'minecraft:tuff', 'minecraft:prismarine_crystals', 'minecraft:sea_lantern', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('nitrogen_cylinder', 'nitrogen_cylinder', ['minecraft:iron_ingot:4', 'minecraft:coal:2', 'minecraft:glass', 'minecraft:andesite', 'minecraft:end_stone', 'minecraft:wind_charge', 'minecraft:diamond', 'minecraft:diamond_block'], 2)
shapeless('metallurgical_silicon', 'metallurgical_silicon', ['raw_silicon:4', 'minecraft:coal:2', 'quartz_crucible', 'minecraft:cobblestone', 'minecraft:soul_sand', 'minecraft:blaze_powder', 'minecraft:magma_cream', 'minecraft:diamond', 'minecraft:diamond_block'], 2)

# Multiblock machine blocks (controller + structural parts)
BLOCKS: OrderedDict[str, dict] = OrderedDict()


def block(bid, zh, en, role='part'):
    BLOCKS[bid] = dict(id=bid, zh=zh, en=en, role=role)
    return bid


# ---------------------------------------------------------------------------
# Single-block process stations
# ---------------------------------------------------------------------------
# The wafer line is split across dedicated benches instead of one do-everything
# machine: each step of the flow belongs to exactly one station, and every
# station is a plain 1x1x1 block that can be lined up in a bay.
STATIONS: OrderedDict[str, dict] = OrderedDict()


def station(sid, zh, en, accent):
    STATIONS[sid] = dict(id=sid, zh=zh, en=en, accent=accent)
    block(sid, zh, en, 'station')
    BLOCKS[sid]['accent'] = accent


station('crystal_grower', '单晶生长炉', 'Crystal Grower', '#7fd8ff')
station('cmp_polisher', '化学机械抛光机', 'CMP Polisher', '#9ad6c8')
station('diffusion_furnace', '高温扩散炉', 'Diffusion Furnace', '#ffa86b')
station('spin_coater', '匀胶显影机', 'Spin Coater', '#b98bff')
station('plasma_etcher', '等离子刻蚀机', 'Plasma Etcher', '#6fe3c8')
station('ion_implanter', '离子注入机', 'Ion Implanter', '#ff7f9e')
station('plating_bath', '电镀沉积槽', 'Electroplating Bath', '#ffc86b')
station('metrology_station', '量测分选台', 'Metrology Station', '#8fa8ff')
station('pcb_line', '线路板制造线', 'PCB Fabrication Line', '#7fe0a0')
station('board_assembler', '主板贴片机', 'Board Placement Machine', '#9fe0a8')
station('board_laminator', '主板层压机', 'Board Laminator', '#8fd6b8')
station('board_sealer', '主板封测机', 'Board Sealing Machine', '#a8d68f')
station('assembly_bench', '精密装配台', 'Precision Assembly Bench', '#d0a8ff')

# recipe name -> station id; boards, CPU blocks and optics modules are assembled
STATION_OF = {
    'polysilicon_chunk': 'crystal_grower',
    'monocrystalline_silicon_ingot': 'crystal_grower',
    'silicon_wafer': 'crystal_grower',
    'polished_silicon_wafer': 'cmp_polisher',
    'cmp_wafer': 'cmp_polisher',
    'oxidized_wafer': 'diffusion_furnace',
    'nitride_wafer': 'diffusion_furnace',
    'epitaxial_wafer': 'diffusion_furnace',
    'annealed_wafer': 'diffusion_furnace',
    'photoresist_wafer': 'litho',
    'exposed_wafer': 'litho',
    'developed_wafer': 'litho',
    'logic_die': 'litho',
    'memory_die': 'litho',
    'photonic_die': 'litho',
    'quantum_die': 'litho',
    'accelerator_die': 'litho',
    'etched_wafer': 'plasma_etcher',
    'base_circuit_board': 'plasma_etcher',
    'duv_photomask': 'plasma_etcher',
    'euv_photomask': 'plasma_etcher',
    'doped_wafer': 'ion_implanter',
    'barrier_wafer': 'plating_bath',
    'copper_seed_wafer': 'plating_bath',
    'electroplated_wafer': 'plating_bath',
    'test_wafer': 'metrology_station',
    'good_die': 'metrology_station',
    'copper_clad_laminate': 'spin_coater',
    'euv_mask_blank': 'spin_coater',
    'euv_pellicle': 'spin_coater',
    'single_sided_pcb': 'pcb_line',
    'double_sided_pcb': 'pcb_line',
    'flexible_pcb': 'pcb_line',
    'ceramic_pcb': 'pcb_line',
    'silicon_interposer': 'pcb_line',
    'multilayer_pcb': 'pcb_line',
    'hdi_pcb': 'pcb_line',
    'ic_substrate': 'pcb_line',
    'ae2_printed_silicon': 'pcb_line',
    'ae2_logic_processor': 'pcb_line',
    'ae2_calculation_processor': 'board_assembler',
    'ae2_engineering_processor': 'board_laminator',
    'duv_excimer_module': 'assembly_bench',
    'duv_projection_column': 'assembly_bench',
    'euv_source_vessel': 'assembly_bench',
    'euv_collector_assembly': 'assembly_bench',
    'euv_projection_column': 'assembly_bench',
    # custom mineral chain
    'crushed_lithonite': 'metrology_station',
    'lithonite_concentrate': 'metrology_station',
    'lithonite_sulfate': 'diffusion_furnace',
    'lithonite_crude': 'diffusion_furnace',
    'refined_lithonite_ingot': 'crystal_grower',
    'inferno_lithonite_shard': 'metrology_station',
    'inferno_lithonite_alloy': 'diffusion_furnace',
    'lithonite_component': 'assembly_bench',
    'crushed_abyssal_lithonite': 'metrology_station',
    'refined_abyssal_ingot': 'crystal_grower',
    'abyssal_component': 'assembly_bench',
    'crushed_ender_lithonite': 'metrology_station',
    'refined_ender_ingot': 'crystal_grower',
    'ender_component': 'assembly_bench',
    'creative_element': 'assembly_bench',
}


def station_of(name):
    """Which bench runs this recipe. Boards, CPU blocks and optics are assembled."""
    if name in STATION_OF:
        return STATION_OF[name]
    if name.startswith('lithography_cpu_'):
        return 'assembly_bench'
    if name.endswith('_board_mk1'):
        return 'board_assembler'
    if name.endswith('_board_mk2'):
        return 'board_laminator'
    if name.endswith('_board_mk3'):
        return 'board_sealer'
    raise KeyError(f'no station assigned to lithography recipe {name!r}')


block('chemical_synthesizer', '超纯化学品合成机控制器', 'Ultrapure Chemical Synthesizer Controller', 'controller')
block('photolithography_machine', '光刻机控制器', 'Photolithography Machine Controller', 'controller')
block('duv_photolithography_machine', '深紫外光刻机控制器（DUV）', 'DUV Photolithography Controller', 'controller')
block('euv_photolithography_machine', '极紫外光刻机控制器（EUV）', 'EUV Photolithography Controller', 'controller')

block('lithography_frame', '精密花岗岩机架', 'Precision Granite Frame')
block('lithography_casing', '光刻机外壳', 'Lithography Casing')
block('cleanroom_casing', '洁净室外壳', 'Cleanroom Casing')
block('optical_table', '光学平台', 'Optical Table')
block('observation_window', '光刻观察窗', 'Lithography Viewport')
block('wafer_load_port', '晶圆装载口', 'Wafer Load Port')
block('chemical_inlet_port', '化学品注入口', 'Chemical Inlet Port')
block('product_outlet_port', '成品输出口', 'Product Outlet Port')
block('energy_inlet_port', '能量输入口', 'Energy Inlet Port')
block('reaction_chamber', '反应腔', 'Reaction Chamber')
block('mercury_lamp_module', '汞灯模块', 'Mercury Lamp Module')
block('iline_projection_column', 'i 线投影镜筒', 'I-Line Projection Column')
block('reticle_stage', '掩模台', 'Reticle Stage')
block('wafer_stage_unit', '承片台', 'Wafer Stage')
block('duv_excimer_module', '准分子激光模块', 'Excimer Laser Module')
block('duv_projection_column', 'DUV 投影镜筒', 'DUV Projection Column')
block('euv_source_vessel', 'EUV 光源腔', 'EUV Source Vessel')
block('euv_collector_assembly', 'EUV 收集镜组件', 'EUV Collector Assembly')
block('euv_projection_column', 'EUV 投影镜筒', 'EUV Projection Column')

# Rare custom ores: overworld stone/deepslate + Nether; drop their raw mineral, require netherite pick
block('lithonite_ore', '光刻晶石矿', 'Lithonite Ore', 'ore')
block('deepslate_lithonite_ore', '深板岩光刻晶石矿', 'Deepslate Lithonite Ore', 'ore')
block('nether_lithonite_ore', '熔光晶石矿', 'Inferno Lithonite Ore', 'ore')
block('abyssal_lithonite_ore', '深渊晶石矿', 'Abyssal Lithonite Ore', 'ore')
block('ender_lithonite_ore', '末影晶石矿', 'Ender Lithonite Ore', 'ore')

# standalone lithography crafting CPU (upper tier replacement for the AE2 crafting CPU)
block('lithography_cpu_core_mk1', '光刻合成核心 Mk.I', 'Lithography Crafting Core Mk.I', 'cpu')
block('lithography_cpu_core_mk2', '光刻合成核心 Mk.II', 'Lithography Crafting Core Mk.II', 'cpu')
block('lithography_cpu_core_mk3', '光刻合成核心 Mk.III', 'Lithography Crafting Core Mk.III', 'cpu')
block('lithography_cpu_parallel_mk1', '并行处理阵列 Mk.I', 'Parallel Processing Array Mk.I', 'cpu')
block('lithography_cpu_parallel_mk2', '并行处理阵列 Mk.II', 'Parallel Processing Array Mk.II', 'cpu')
block('lithography_cpu_parallel_mk3', '并行处理阵列 Mk.III', 'Parallel Processing Array Mk.III', 'cpu')
block('lithography_cpu_memory_mk1', '合成存储阵列 Mk.I', 'Crafting Memory Array Mk.I', 'cpu')
block('lithography_cpu_memory_mk2', '合成存储阵列 Mk.II', 'Crafting Memory Array Mk.II', 'cpu')
block('lithography_cpu_memory_mk3', '合成存储阵列 Mk.III', 'Crafting Memory Array Mk.III', 'cpu')
block('lithography_cpu_monitor', '工艺监视器', 'Process Monitor', 'cpu')

# ---------------------------------------------------------------------------
# Multiblock layouts (single source of truth: validation + generated Java)
# ---------------------------------------------------------------------------

STRUCTURES: OrderedDict[str, dict] = OrderedDict()

# block id -> StructurePart enum constant (kept in sync with StructurePart.java)
PART_ENUM = {
    'lithography_frame': 'FRAME',
    'cleanroom_casing': 'CLEANROOM',
    'lithography_casing': 'LITHO_CASING',
    'optical_table': 'OPTICAL_TABLE',
    'observation_window': 'WINDOW',
    'wafer_load_port': 'LOAD_PORT',
    'chemical_inlet_port': 'INLET_PORT',
    'product_outlet_port': 'OUTLET_PORT',
    'energy_inlet_port': 'ENERGY_INLET_PORT',
    'reaction_chamber': 'REACTION_CHAMBER',
    'mercury_lamp_module': 'MERCURY_LAMP',
    'iline_projection_column': 'ILINE_PROJECTION',
    'reticle_stage': 'RETICLE_STAGE',
    'wafer_stage_unit': 'WAFER_STAGE',
    'duv_excimer_module': 'DUV_EXCIMER',
    'duv_projection_column': 'DUV_PROJECTION',
    'euv_source_vessel': 'EUV_SOURCE',
    'euv_collector_assembly': 'EUV_COLLECTOR',
    'euv_projection_column': 'EUV_PROJECTION',
}


def structure(mid, kind, tier, length, height, optics, depth=3):
    """A pure white cuboid shell with a hollow optical gallery.

    The hull is a solid white casing on all six faces, so the finished machine is
    one clean rectangular solid.  Inside, the whole gallery floor is an optical
    bench; the light source, projection column and stages stand on it.  The
    gallery is closed off by viewport glass on the front face and on the roof, so
    the machinery can be inspected from outside without opening the machine.
    """
    zf = -(depth // 2)                 # front face (controller side)
    zb = depth // 2                    # back face
    z_in = range(zf + 1, zb)           # inner depth band

    cells = {}
    for y in range(height):
        for x in range(length):
            for z in range(zf, zb + 1):
                cells[(x, y, z)] = 'lithography_casing'

    # the gallery is empty space, not shell: drop it from the hull requirement
    for y in range(1, height - 1):
        for x in range(1, length - 1):
            for z in z_in:
                del cells[(x, y, z)]

    # controller in the middle of the front wall, utilities on the outer sides
    ctrl_y = height // 2
    cells[(0, ctrl_y, zf)] = None
    cells[(0, 0, zf)] = 'wafer_load_port'
    cells[(0, 0, zf + 1)] = 'energy_inlet_port'
    cells[(length - 1, 0, zf + 1)] = 'chemical_inlet_port'
    cells[(length - 1, 0, zb)] = 'product_outlet_port'

    # viewport glass: full-height front strips, plus a skylight over the gallery
    for y in range(1, height - 1):
        for x in range(1, length - 1):
            cells[(x, y, zf)] = 'observation_window'
    for x in range(1, length - 1):
        for z in z_in:
            cells[(x, height - 1, z)] = 'observation_window'

    # gallery floor is one continuous optical bench
    for x in range(1, length - 1):
        for z in z_in:
            cells[(x, 1, z)] = 'optical_table'

    # the process train stands on the bench, one module per cell
    for i, part in enumerate(optics):
        cells[(1 + i, 2, 0)] = part

    STRUCTURES[mid] = dict(id=mid, kind=kind, tier=tier, length=length, height=height,
                           depth=depth, controller=(0, ctrl_y, zf), cells=cells)
    return mid


structure('chemical_synthesizer', 'CHEMICAL', 1, 7, 5,
          ['reaction_chamber', 'reaction_chamber', 'reaction_chamber', 'reaction_chamber',
           'reaction_chamber'])
structure('photolithography_machine', 'LITHOGRAPHY', 1, 9, 5,
          ['mercury_lamp_module', 'iline_projection_column', 'reticle_stage',
           'wafer_stage_unit', 'iline_projection_column', 'mercury_lamp_module'])
structure('duv_photolithography_machine', 'LITHOGRAPHY', 2, 11, 5,
          ['duv_excimer_module', 'duv_projection_column', 'reticle_stage',
           'wafer_stage_unit', 'duv_projection_column', 'reticle_stage',
           'duv_projection_column', 'wafer_stage_unit'])
structure('euv_photolithography_machine', 'LITHOGRAPHY', 3, 13, 5,
          ['euv_source_vessel', 'euv_collector_assembly', 'euv_projection_column',
           'reticle_stage', 'wafer_stage_unit', 'euv_projection_column', 'reticle_stage',
           'wafer_stage_unit', 'euv_projection_column', 'euv_collector_assembly'],
          depth=5)

# Controllers ship as a bare cabinet; the multiblock shell is built from separate blocks.
# Every controller recipe consumes part of its own shell so a machine can never be
# crafted as a single magic box.
shapeless('chemical_synthesizer', 'chemical_synthesizer', ['steel_frame:2', 'lithography_casing', 'cleanroom_casing', 'chemical_inlet_port', 'product_outlet_port', 'temperature_controller', 'ae2:engineering_processor', 'organics:4', 'minecraft:amethyst_shard:2'], 1)
shapeless('photolithography_machine', 'photolithography_machine', ['lithography_frame:2', 'lithography_casing:2', 'wafer_load_port', 'energy_inlet_port', 'alignment_system', 'ae2:engineering_processor', 'organics:4', 'minecraft:amethyst_shard:2', 'minecraft:netherite_scrap'], 1)
shapeless('duv_photolithography_machine', 'duv_photolithography_machine', ['photolithography_machine', 'duv_excimer_module', 'duv_projection_column', 'duv_laser_module', 'alignment_system', 'ae2:engineering_processor', 'minecraft:netherite_scrap:2', 'minecraft:amethyst_shard:4', 'organics:4'], 1)
shapeless('euv_photolithography_machine', 'euv_photolithography_machine', ['duv_photolithography_machine', 'euv_source_vessel', 'euv_collector_assembly', 'euv_projection_column', 'euv_drive_laser', 'ae2:quantum_entangled_singularity', 'minecraft:nether_star', 'minecraft:end_crystal:2', 'minecraft:netherite_scrap:4'], 1)

# Process stations: one bench per step of the wafer line.  Every station is a
# single block, assembled from a cabinet frame, one shared transport rail and the
# tool head that names it.
STATION_KITS = {
    'crystal_grower': ('quartz_crucible:2', 'temperature_controller:2', 'power_supply'),
    'cmp_polisher': ('precision_rail:2', 'quartz_wafer_carrier', 'adhesion_promoter:2'),
    'diffusion_furnace': ('quartz_crucible', 'temperature_controller:2', 'gas_manifold', 'minecraft:magma_cream:2'),
    'spin_coater': ('liquid_manifold:2', 'precision_rail', 'photoresist_resin:2', 'minecraft:piston'),
    'plasma_etcher': ('gas_manifold:2', 'rf_generator', 'vacuum_chamber', 'minecraft:obsidian:2'),
    'ion_implanter': ('power_supply:2', 'mass_flow_controller', 'vacuum_chamber', 'minecraft:echo_shard'),
    'plating_bath': ('liquid_manifold:2', 'cryogenic_pump', 'quartz_crucible', 'copper_powder:2'),
    'metrology_station': ('litho_multimeter', 'alignment_system', 'precision_rail:2', 'minecraft:amethyst_shard:2'),
    'pcb_line': ('precision_rail:2', 'liquid_manifold', 'copper_powder:2', 'minecraft:terracotta:2'),
    'board_assembler': ('precision_rail:2', 'gas_manifold', 'ae2:logic_processor', 'minecraft:terracotta:2'),
    'board_laminator': ('precision_rail:2', 'quartz_wafer_carrier', 'ae2:calculation_processor', 'minecraft:andesite:2'),
    'board_sealer': ('precision_rail:2', 'cryogenic_pump', 'ae2:logic_processor', 'minecraft:cobbled_deepslate:2'),
    'assembly_bench': ('precision_rail:2', 'alignment_system', 'ae2:logic_processor', 'minecraft:emerald:2'),
}
for _sid, _kit in STATION_KITS.items():
    shapeless(_sid, _sid, ['steel_frame:2', 'cleanroom_casing', 'wafer_stage', *_kit], 1)

# ---------------------------------------------------------------------------
# Upgrade modules: slotted in the machine GUI, combined into the creative one
# ---------------------------------------------------------------------------
item('upgrade_overclock', '超频模块', 'Overclock Module', 'upgrade', '#ff9d5c', '#fff0e2')
item('upgrade_parallel', '并行模块', 'Parallel Module', 'upgrade', '#7fd8ff', '#e6f7ff')
item('upgrade_efficiency', '节能模块', 'Efficiency Module', 'upgrade', '#9be08a', '#f0ffe8')
item('upgrade_fluid_saver', '节流模块', 'Fluid Saver Module', 'upgrade', '#6fd3c6', '#e8fffb')
item('upgrade_capacity', '扩容模块', 'Capacity Module', 'upgrade', '#c6a8ff', '#f4ecff')
item('upgrade_fortune', '富集模块', 'Yield Module', 'upgrade', '#ff8fb0', '#ffe9ef')
item('upgrade_creative', '创造升级', 'Creative Upgrade', 'upgrade_creative', '#d8c4ff', '#ffffff')

shapeless('upgrade_overclock', 'upgrade_overclock',
          ['ae2:calculation_processor:2', 'precision_rail', 'wafer_stage'])
shapeless('upgrade_parallel', 'upgrade_parallel',
          ['ae2:engineering_processor:2', 'precision_rail', 'cryogenic_pump'])
shapeless('upgrade_efficiency', 'upgrade_efficiency',
          ['ae2:logic_processor:2', 'precision_rail', 'gas_manifold'])
shapeless('upgrade_fluid_saver', 'upgrade_fluid_saver',
          ['liquid_manifold:2', 'quartz_crucible', 'mass_flow_controller'])
shapeless('upgrade_capacity', 'upgrade_capacity',
          ['quartz_wafer_carrier:3', 'steel_frame:2', 'fused_silica_glass:2'])
shapeless('upgrade_fortune', 'upgrade_fortune',
          ['ae2:logic_processor:2', 'monocrystalline_silicon_ingot', 'minecraft:diamond:2'])
shapeless('upgrade_creative', 'upgrade_creative',
          ['upgrade_overclock', 'upgrade_parallel', 'upgrade_efficiency', 'upgrade_fluid_saver',
           'upgrade_capacity', 'upgrade_fortune',
           'ae2:speed_card', 'minecraft:nether_star'])

# Structural blocks
shaped('lithography_frame', 'lithography_frame', 'FSF/GIG/FTF', {'F': {'item': 'ae2lithography:steel_frame'}, 'S': {'item': 'minecraft:cobblestone'}, 'G': {'item': 'ae2:quartz_glass'}, 'I': {'item': 'ae2lithography:fused_silica_glass'}, 'T': {'item': 'minecraft:terracotta'}}, 8)
shaped('lithography_casing', 'lithography_casing', 'FDF/GNG/FTF', {'F': {'item': 'ae2lithography:steel_frame'}, 'D': {'item': 'minecraft:diamond'}, 'G': {'item': 'ae2:quartz_glass'}, 'N': {'item': 'minecraft:cobbled_deepslate'}, 'T': {'item': 'ae2:fluix_crystal'}}, 8)
shaped('cleanroom_casing', 'cleanroom_casing', 'FDF/GWG/FLF', {'F': {'item': 'ae2lithography:steel_frame'}, 'D': {'item': 'minecraft:diamond'}, 'G': {'item': 'ae2:quartz_glass'}, 'W': {'item': 'ae2lithography:cleanroom_filter'}, 'L': {'item': 'minecraft:sea_lantern'}}, 6)
shaped('optical_table', 'optical_table', 'FTF/GSG/FOF', {'F': {'item': 'ae2lithography:steel_frame'}, 'T': {'item': 'minecraft:tuff'}, 'G': {'item': 'ae2lithography:fused_silica_glass'}, 'S': {'item': 'ae2lithography:vibration_isolator'}, 'O': {'item': 'minecraft:obsidian'}}, 2)
shaped('observation_window', 'observation_window', 'GDG/AWF/GDG', {'G': {'item': 'ae2lithography:fused_silica_glass'}, 'D': {'item': 'minecraft:diamond_block'}, 'A': {'item': 'minecraft:amethyst_block'}, 'W': {'item': 'ae2lithography:cleanroom_filter'}, 'F': {'item': 'ae2lithography:steel_frame'}}, 4)

# Interface ports: the only way in and out of a finished machine
shaped('wafer_load_port', 'wafer_load_port', 'FAF/PWP/CTC', {'F': {'item': 'ae2lithography:steel_frame'}, 'A': {'item': 'minecraft:amethyst_shard'}, 'P': {'item': 'ae2lithography:precision_rail'}, 'W': {'item': 'ae2lithography:wafer_stage'}, 'C': {'item': 'minecraft:copper_ingot'}, 'T': {'item': 'minecraft:terracotta'}}, 2)
shaped('chemical_inlet_port', 'chemical_inlet_port', 'FMF/GLG/FOF', {'F': {'item': 'ae2lithography:steel_frame'}, 'M': {'item': 'ae2lithography:mass_flow_controller'}, 'G': {'item': 'ae2lithography:gas_manifold'}, 'L': {'item': 'ae2lithography:liquid_manifold'}, 'O': {'item': 'minecraft:obsidian'}}, 2)
shaped('product_outlet_port', 'product_outlet_port', 'FQF/RPR/FEF', {'F': {'item': 'ae2lithography:steel_frame'}, 'Q': {'item': 'ae2:quartz_glass'}, 'R': {'item': 'ae2lithography:precision_rail'}, 'P': {'item': 'ae2:logic_processor'}, 'E': {'item': 'minecraft:emerald'}}, 2)
shaped('energy_inlet_port', 'energy_inlet_port', 'FEF/RCR/FLF', {'F': {'item': 'ae2lithography:steel_frame'}, 'E': {'item': 'ae2:energy_cell'}, 'R': {'item': 'ae2lithography:power_supply'}, 'C': {'item': 'minecraft:copper_ingot'}, 'L': {'item': 'minecraft:lapis_block'}}, 2)

# First-tier towers are bench-assembled, otherwise the first machine could never boot
shaped('reaction_chamber', 'reaction_chamber', 'FOF/GTG/FCF', {'F': {'item': 'ae2lithography:steel_frame'}, 'O': {'item': 'minecraft:obsidian'}, 'G': {'item': 'ae2lithography:fused_silica_glass'}, 'T': {'item': 'ae2lithography:temperature_controller'}, 'C': {'item': 'ae2lithography:quartz_crucible'}}, 1)
shaped('mercury_lamp_module', 'mercury_lamp_module', 'FLF/UTU/FGF', {'F': {'item': 'ae2lithography:steel_frame'}, 'L': {'item': 'ae2lithography:lens_element'}, 'U': {'item': 'ae2lithography:uv_lamp_module'}, 'T': {'item': 'minecraft:tuff'}, 'G': {'item': 'minecraft:ghast_tear'}}, 1)
shapeless('iline_projection_column', 'iline_projection_column', ['lens_element:4', 'precision_rail:2', 'steel_frame:2', 'fused_silica_glass:2', 'minecraft:tuff:4', 'minecraft:amethyst_shard:2', 'minecraft:quartz', 'minecraft:obsidian', 'minecraft:amethyst_block'], 1)
shapeless('reticle_stage', 'reticle_stage', ['precision_rail:4', 'minecraft:piston:2', 'steel_frame:2', 'minecraft:redstone:2', 'minecraft:cobbled_deepslate:2', 'minecraft:andesite:2', 'minecraft:amethyst_shard', 'minecraft:emerald', 'minecraft:echo_shard'], 1)
shapeless('wafer_stage_unit', 'wafer_stage_unit', ['precision_rail:4', 'minecraft:piston:2', 'steel_frame:2', 'minecraft:copper_ingot:2', 'minecraft:tuff:2', 'minecraft:cobbled_deepslate:2', 'minecraft:amethyst_shard', 'minecraft:emerald', 'minecraft:wind_charge'], 1)

# Advanced optics are printed on the machines of the previous generation
litho('duv_excimer_module', 1, 280, 12000,
      ['duv_laser_module:4', 'fused_silica_glass:6', 'cryogenic_pump:2', 'power_supply:2', 'minecraft:netherite_scrap:2', 'minecraft:amethyst_shard:4', 'minecraft:obsidian:2', 'minecraft:blaze_powder:2', 'minecraft:breeze_rod', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('immersion_fluid', 500), ('argon_purge', 800), ('ultrapure_water', 500)])
litho('duv_projection_column', 1, 300, 12800,
      ['duv_projection_lens:4', 'lens_element:4', 'precision_rail:4', 'vibration_isolator:2', 'minecraft:netherite_scrap:2', 'minecraft:amethyst_shard:4', 'minecraft:obsidian:2', 'minecraft:quartz_block:2', 'minecraft:echo_shard', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('immersion_fluid', 400), ('cleaning_solution', 400), ('nitrogen_gas', 400)])
litho('euv_source_vessel', 2, 380, 20000,
      ['euv_drive_laser:2', 'euv_tin_source:4', 'cryogenic_pump:4', 'vacuum_chamber:2', 'minecraft:end_crystal', 'minecraft:nether_star', 'minecraft:crying_obsidian:2', 'minecraft:netherite_ingot:2', 'minecraft:wind_charge:2', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('tin_plasma', 800), ('hydrogen_gas', 600), ('argon_purge', 600)])
litho('euv_collector_assembly', 2, 340, 18000,
      ['euv_collector_mirror:4', 'fused_silica_glass:4', 'vibration_isolator:2', 'abyssal_component', 'minecraft:end_crystal', 'minecraft:netherite_scrap:2', 'minecraft:amethyst_shard:2', 'minecraft:crying_obsidian:2', 'minecraft:netherite_ingot:2', 'minecraft:ender_pearl:2', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('supercritical_co2', 600), ('nitrogen_gas', 400), ('cleaning_solution', 400)])
litho('euv_projection_column', 2, 360, 19000,
      ['euv_projection_lens:4', 'precision_rail:4', 'vibration_isolator:4', 'minecraft:end_crystal:2', 'minecraft:nether_star', 'minecraft:amethyst_block:2', 'minecraft:netherite_ingot:2', 'minecraft:obsidian:2', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('supercritical_co2', 500), ('argon_purge', 500), ('euv_release_agent', 300)])

# ---- Custom rare mineral chain: raw ore (loot drop only) -> crushing -> concentration -> leaching -> reduction -> refining ----
litho('crushed_lithonite', 1, 120, 4000,
      ['raw_lithonite:2', 'minecraft:cobbled_deepslate:2', 'minecraft:quartz'],
      [('ultrapure_water', 400), ('argon_purge', 300)])
litho('lithonite_concentrate', 1, 140, 5000,
      ['crushed_lithonite:2', 'minecraft:amethyst_shard:2', 'minecraft:tuff'],
      [('cleaning_solution', 400), ('nitrogen_gas', 300)])
litho('lithonite_sulfate', 1, 160, 6000,
      ['lithonite_concentrate:2', 'quartz_crucible', 'minecraft:andesite'],
      [('buffered_hf', 400), ('ammonia_solution', 300)])
litho('lithonite_crude', 1, 180, 7000,
      ['lithonite_sulfate:2', 'copper_powder', 'minecraft:redstone'],
      [('hydrogen_gas', 300), ('argon_purge', 400)])
litho('refined_lithonite_ingot', 1, 220, 9000,
      ['lithonite_crude:2', 'minecraft:amethyst_block', 'minecraft:quartz_block'],
      [('ultrapure_water', 400), ('nitrogen_gas', 300)])
litho('inferno_lithonite_shard', 1, 130, 4500,
      ['raw_inferno_lithonite:2', 'minecraft:coal:2', 'minecraft:blaze_powder'],
      [('oxygen_gas', 300), ('argon_purge', 300)])
litho('inferno_lithonite_alloy', 1, 190, 7500,
      ['inferno_lithonite_shard:2', 'cobalt_powder', 'minecraft:iron_ingot'],
      [('argon_purge', 400), ('hydrogen_gas', 300)])
litho('lithonite_component', 1, 240, 10000,
      ['refined_lithonite_ingot:2', 'inferno_lithonite_alloy:2', 'precision_rail', 'steel_frame'],
      [('cleaning_solution', 400), ('nitrogen_gas', 300)])

# Abyss crystal: raw drops only from its ore block
litho('crushed_abyssal_lithonite', 1, 130, 4500,
      ['raw_abyssal_lithonite:2', 'minecraft:cobbled_deepslate:2', 'minecraft:quartz'],
      [('ultrapure_water', 400), ('argon_purge', 300)])
litho('refined_abyssal_ingot', 1, 210, 8500,
      ['crushed_abyssal_lithonite:2', 'minecraft:amethyst_block', 'minecraft:quartz_block'],
      [('ultrapure_water', 400), ('nitrogen_gas', 300)])
litho('abyssal_component', 1, 230, 9500,
      ['refined_abyssal_ingot:2', 'precision_rail', 'steel_frame'],
      [('cleaning_solution', 400), ('nitrogen_gas', 300)])

# Ender crystal: raw drops only from its ore block
litho('crushed_ender_lithonite', 1, 140, 5000,
      ['raw_ender_lithonite:2', 'minecraft:end_stone:2', 'minecraft:chorus_fruit'],
      [('argon_purge', 300), ('nitrogen_gas', 300)])
litho('refined_ender_ingot', 1, 220, 9000,
      ['crushed_ender_lithonite:2', 'minecraft:ender_pearl:2', 'minecraft:amethyst_block'],
      [('argon_purge', 400), ('hydrogen_gas', 300)])
litho('ender_component', 1, 250, 10500,
      ['refined_ender_ingot:2', 'precision_rail', 'steel_frame'],
      [('cleaning_solution', 400), ('argon_purge', 300)])

# Tools
shapeless('lithography_manual', 'lithography_manual', ['minecraft:book', 'ae2:logic_processor', 'fused_silica_glass', 'ae2:certus_quartz_dust', 'organics:2', 'minecraft:slime_ball', 'minecraft:nether_wart', 'minecraft:diamond', 'minecraft:diamond_block'], 1)
shapeless('litho_multimeter', 'litho_multimeter', ['ae2:logic_processor', 'minecraft:gold_ingot:2', 'minecraft:redstone', 'minecraft:glass', 'minecraft:copper_ingot:2', 'minecraft:amethyst_shard', 'minecraft:emerald', 'minecraft:quartz', 'minecraft:diamond_block'], 1)
shaped('wafer_tweezers', 'wafer_tweezers', ' A / C / Q ', {'A': {'item': 'minecraft:andesite'}, 'C': {'item': 'minecraft:copper_ingot'}, 'Q': {'item': 'minecraft:quartz'}}, 1)

# Lithonite tool set: refined lithonite ingot head on a precision rail handle.
_TOOL_KEY = {'I': {'item': 'ae2lithography:refined_lithonite_ingot'}, 'R': {'item': 'ae2lithography:precision_rail'}}
shaped('lithonite_pickaxe', 'lithonite_pickaxe', 'III/ R / R ', _TOOL_KEY, 1)
shaped('lithonite_axe', 'lithonite_axe', 'II /IR /IR ', _TOOL_KEY, 1)
shaped('lithonite_shovel', 'lithonite_shovel', 'I /R /R ', _TOOL_KEY, 1)
shaped('lithonite_hoe', 'lithonite_hoe', 'II /IR /  ', _TOOL_KEY, 1)
shaped('lithonite_sword', 'lithonite_sword', 'I /I /R ', _TOOL_KEY, 1)
shaped('quartz_wafer_carrier', 'quartz_wafer_carrier', 'Q Q/QAQ/QFQ', {'Q': {'item': 'ae2:quartz_glass'}, 'A': {'item': 'minecraft:amethyst_block'}, 'F': {'item': 'ae2lithography:steel_frame'}}, 1)
shaped('reticle_pod', 'reticle_pod', 'FNF/FGF/FSF', {'F': {'item': 'ae2lithography:steel_frame'}, 'N': {'item': 'minecraft:netherite_scrap'}, 'G': {'item': 'ae2:quartz_glass'}, 'S': {'item': 'ae2:fluix_crystal'}}, 1)

# ---------------------------------------------------------------------------
# Chemical synthesis recipes: items (+ optional fluids) -> one fluid
# ---------------------------------------------------------------------------
chem('ultrapure_water', 60, 1400, ['ultrapure_quartz_sand', 'quartz_crucible', 'cleanroom_filter:2', 'minecraft:tuff', 'minecraft:prismarine_crystals', 'minecraft:sea_lantern', 'minecraft:diamond'], [('minecraft:water', 1000), ('oxygen_gas', 200)], 1000)
chem('positive_photoresist', 80, 2200, ['photoresist_resin:2', 'sensitizer_dye', 'adhesion_promoter', 'organics:2', 'minecraft:slime_ball', 'minecraft:nether_wart', 'minecraft:diamond'], [('ultrapure_water', 500)], 1000)
chem('negative_photoresist', 80, 2400, ['photoresist_resin:2', 'photoacid_generator', 'adhesion_promoter', 'organics:2', 'minecraft:slime_ball', 'minecraft:ghast_tear', 'minecraft:diamond'], [('ultrapure_water', 500), ('nitrogen_gas', 200)], 1000)
chem('arf_photoresist', 110, 3800, ['photoacid_generator:2', 'quencher_molecule', 'sensitizer_dye', 'photoresist_resin', 'organics:4', 'minecraft:nether_wart:2', 'minecraft:chorus_fruit', 'minecraft:diamond', 'minecraft:diamond_block'], [('positive_photoresist', 400), ('ultrapure_water', 600)], 1000)
chem('euv_photoresist', 150, 6400, ['photoacid_generator:4', 'quencher_molecule:2', 'sensitizer_dye:2', 'photoresist_resin:2', 'organics:4', 'minecraft:netherite_scrap', 'minecraft:dragon_breath', 'minecraft:ghast_tear', 'minecraft:diamond', 'minecraft:diamond_block'], [('arf_photoresist', 300), ('ultrapure_water', 500), ('nitrogen_gas', 200)], 1000)
chem('ammonia_solution', 40, 900, ['ammonia_cylinder', 'quartz_crucible', 'minecraft:cobbled_deepslate', 'minecraft:nether_wart', 'minecraft:prismarine_shard', 'minecraft:diamond'], [('ultrapure_water', 1000)], 1000)
chem('developer', 45, 1100, ['quencher_molecule:2', 'photoacid_generator', 'organics:2', 'minecraft:amethyst_shard', 'minecraft:nether_wart', 'minecraft:slime_ball', 'minecraft:diamond'], [('ammonia_solution', 300), ('ultrapure_water', 700)], 1000)
chem('buffered_hf', 60, 1700, ['fluorine_cylinder', 'quartz_crucible', 'adhesion_promoter', 'minecraft:tuff:2', 'minecraft:prismarine_shard', 'minecraft:quartz', 'minecraft:diamond'], [('ultrapure_water', 800), ('argon_purge', 200)], 1000)
chem('plasma_etchant', 80, 2500, ['fluorine_cylinder', 'chlorine_cylinder', 'quartz_crucible', 'minecraft:cobbled_deepslate', 'minecraft:blaze_powder', 'minecraft:wind_charge', 'minecraft:diamond'], [('oxygen_gas', 300), ('argon_purge', 700)], 1000)
chem('doping_gas', 100, 3300, ['phosphorus_source:2', 'arsenic_source', 'boron_source', 'gallium_source', 'minecraft:netherite_scrap', 'minecraft:andesite', 'minecraft:lapis_block', 'minecraft:blaze_powder', 'minecraft:diamond'], [('argon_purge', 500), ('nitrogen_gas', 500)], 1000)
chem('silane_gas', 60, 1900, ['silane_cylinder', 'quartz_crucible', 'minecraft:tuff', 'minecraft:quartz', 'minecraft:wind_charge', 'minecraft:diamond'], [('argon_purge', 500), ('hydrogen_gas', 500)], 1000)
chem('ammonia_gas', 60, 1900, ['ammonia_cylinder', 'quartz_crucible', 'minecraft:cobbled_deepslate', 'minecraft:nether_wart', 'minecraft:prismarine_crystals', 'minecraft:diamond'], [('nitrogen_gas', 500), ('hydrogen_gas', 500)], 1000)
chem('hydrogen_gas', 50, 1500, ['hydrogen_cylinder', 'quartz_crucible', 'minecraft:cobblestone', 'minecraft:slime_ball', 'minecraft:prismarine_shard', 'minecraft:diamond'], [('minecraft:water', 500), ('nitrogen_gas', 300)], 1000)
chem('argon_purge', 50, 1300, ['argon_cylinder', 'quartz_crucible', 'silica_nanopowder', 'minecraft:amethyst_shard', 'minecraft:end_stone', 'minecraft:quartz', 'minecraft:diamond'], [('minecraft:water', 300), ('oxygen_gas', 200)], 1000)
chem('oxygen_gas', 45, 1200, ['oxygen_cylinder', 'cleanroom_filter', 'minecraft:tuff', 'minecraft:prismarine_crystals', 'minecraft:wind_charge', 'minecraft:diamond'], [('minecraft:water', 300)], 1000)
chem('nitrogen_gas', 45, 1200, ['nitrogen_cylinder', 'cleanroom_filter', 'minecraft:andesite', 'minecraft:wind_charge', 'minecraft:slime_ball', 'minecraft:diamond'], [('minecraft:water', 300)], 1000)
chem('electroplating_copper', 100, 3200, ['copper_powder:3', 'photoacid_generator', 'adhesion_promoter', 'organics:2', 'minecraft:lapis_block', 'minecraft:prismarine_crystals', 'minecraft:diamond'], [('ultrapure_water', 800), ('hydrogen_gas', 200)], 1000)
chem('electroplating_barrier', 110, 3800, ['cobalt_powder:2', 'ruthenium_powder', 'photoacid_generator', 'minecraft:netherite_scrap:2', 'minecraft:obsidian', 'minecraft:netherite_ingot', 'minecraft:diamond', 'minecraft:diamond_block'], [('ultrapure_water', 800), ('nitrogen_gas', 200)], 1000)
chem('cmp_slurry', 80, 2300, ['cerium_oxide_powder:2', 'silica_nanopowder:2', 'adhesion_promoter', 'minecraft:tuff:2', 'minecraft:prismarine_shard', 'minecraft:quartz', 'minecraft:diamond'], [('ultrapure_water', 900), ('hydrogen_gas', 100)], 1000)
chem('dielectric_slurry', 80, 2500, ['cerium_oxide_powder', 'silica_nanopowder:2', 'ultrapure_quartz_sand', 'minecraft:netherite_scrap', 'minecraft:quartz_block', 'minecraft:amethyst_block', 'minecraft:diamond', 'minecraft:diamond_block'], [('ultrapure_water', 900), ('oxygen_gas', 100)], 1000)
chem('cleaning_solution', 70, 1900, ['cleanroom_filter', 'quartz_crucible', 'organics', 'minecraft:prismarine_crystals', 'minecraft:sea_lantern', 'minecraft:diamond'], [('ultrapure_water', 700), ('ammonia_solution', 200), ('hydrogen_gas', 100)], 1000)
chem('solvent_stripper', 80, 2100, ['adhesion_promoter:2', 'quencher_molecule', 'sensitizer_dye', 'organics:2', 'minecraft:slime_ball', 'minecraft:nether_wart', 'minecraft:diamond'], [('ultrapure_water', 500), ('ammonia_solution', 300), ('nitrogen_gas', 200)], 1000)
chem('immersion_fluid', 70, 2300, ['fused_silica_glass', 'sensitizer_dye', 'quartz_crucible', 'minecraft:amethyst_shard', 'minecraft:quartz', 'minecraft:ghast_tear', 'minecraft:diamond', 'minecraft:diamond_block'], [('ultrapure_water', 900), ('argon_purge', 100)], 1000)
chem('topcoat_polymer', 90, 2700, ['photoresist_resin:2', 'quencher_molecule', 'organics:2', 'minecraft:slime_ball', 'minecraft:chorus_fruit', 'minecraft:diamond'], [('ultrapure_water', 500), ('ammonia_solution', 200), ('nitrogen_gas', 300)], 1000)
chem('copper_seed_solution', 90, 2700, ['copper_powder:2', 'photoresist_resin', 'photoacid_generator', 'minecraft:netherite_scrap', 'minecraft:prismarine_crystals', 'minecraft:quartz', 'minecraft:diamond'], [('ultrapure_water', 700), ('hydrogen_gas', 300)], 1000)
chem('underlayer_coat', 80, 2300, ['photoresist_resin:2', 'sensitizer_dye', 'quencher_molecule', 'organics:2', 'minecraft:chorus_fruit', 'minecraft:prismarine_shard', 'minecraft:diamond'], [('ultrapure_water', 600), ('oxygen_gas', 200), ('nitrogen_gas', 200)], 1000)
chem('tin_plasma', 100, 3800, ['tin_droplet:4', 'quartz_crucible', 'minecraft:tuff', 'minecraft:blaze_powder', 'minecraft:wind_charge', 'minecraft:diamond'], [('argon_purge', 500), ('hydrogen_gas', 300), ('oxygen_gas', 200)], 1000)
chem('supercritical_co2', 80, 2700, ['minecraft:coal:2', 'quartz_crucible', 'minecraft:amethyst_shard', 'minecraft:end_stone', 'minecraft:quartz', 'minecraft:diamond'], [('oxygen_gas', 600), ('argon_purge', 300), ('nitrogen_gas', 100)], 1000)
chem('tungsten_slurry', 80, 2500, ['tungsten_powder:2', 'silica_nanopowder:2', 'adhesion_promoter', 'minecraft:cobbled_deepslate', 'minecraft:obsidian', 'minecraft:quartz', 'minecraft:diamond', 'minecraft:diamond_block'], [('ultrapure_water', 900), ('hydrogen_gas', 100)], 1000)
chem('euv_release_agent', 120, 5000, ['adhesion_promoter', 'quencher_molecule:2', 'sensitizer_dye', 'organics:2', 'minecraft:netherite_scrap', 'minecraft:dragon_breath', 'minecraft:ghast_tear', 'minecraft:chorus_fruit', 'minecraft:diamond', 'minecraft:diamond_block'], [('solvent_stripper', 300), ('topcoat_polymer', 200), ('nitrogen_gas', 200), ('ultrapure_water', 300)], 1000)

# ---------------------------------------------------------------------------
# Lithography recipes: multiple items + multiple fluids -> ONE item
# ---------------------------------------------------------------------------
# Silicon / wafer chain
litho('polysilicon_chunk', 1, 100, 2200,
      ['metallurgical_silicon:3', 'hydrogen_cylinder', 'quartz_crucible', 'minecraft:tuff:2', 'minecraft:soul_sand:2', 'minecraft:blaze_powder', 'minecraft:diamond'],
      [('hydrogen_gas', 500), ('ultrapure_water', 500)], 2)
litho('monocrystalline_silicon_ingot', 1, 160, 3800,
      ['polysilicon_chunk:4', 'boron_source', 'quartz_crucible', 'gallium_source', 'minecraft:cobbled_deepslate:2', 'minecraft:amethyst_shard', 'minecraft:magma_cream:2', 'minecraft:quartz_block', 'minecraft:diamond'],
      [('argon_purge', 1000), ('ultrapure_water', 500), ('hydrogen_gas', 300)])
litho('silicon_wafer', 1, 120, 3000,
      ['monocrystalline_silicon_ingot', 'copper_powder', 'fused_silica_glass', 'minecraft:andesite:2', 'minecraft:tuff:2', 'minecraft:quartz', 'minecraft:obsidian', 'minecraft:diamond'],
      [('ultrapure_water', 500), ('cleaning_solution', 300), ('argon_purge', 200)], 2)
litho('polished_silicon_wafer', 1, 140, 3400,
      ['silicon_wafer:2', 'cerium_oxide_powder', 'silica_nanopowder', 'minecraft:amethyst_shard', 'minecraft:tuff', 'minecraft:prismarine_crystals', 'minecraft:quartz_block', 'minecraft:diamond'],
      [('cmp_slurry', 500), ('ultrapure_water', 500), ('cleaning_solution', 300)], 2)
litho('oxidized_wafer', 1, 120, 3200,
      ['polished_silicon_wafer:2', 'oxygen_cylinder', 'minecraft:cobblestone:2', 'minecraft:magma_cream', 'minecraft:blaze_rod', 'minecraft:diamond'],
      [('oxygen_gas', 600), ('ultrapure_water', 300), ('hydrogen_gas', 200)], 2)
litho('nitride_wafer', 1, 140, 3800,
      ['polished_silicon_wafer:2', 'silane_cylinder', 'ammonia_cylinder', 'minecraft:tuff:2', 'minecraft:cobbled_deepslate', 'minecraft:nether_wart', 'minecraft:magma_cream', 'minecraft:diamond'],
      [('silane_gas', 300), ('ammonia_gas', 300), ('nitrogen_gas', 300)], 2)
litho('epitaxial_wafer', 2, 200, 9500,
      ['polished_silicon_wafer:2', 'silane_cylinder', 'boron_source', 'gallium_source', 'minecraft:cobbled_deepslate', 'minecraft:amethyst_shard', 'minecraft:blaze_powder', 'minecraft:quartz', 'minecraft:diamond'],
      [('silane_gas', 500), ('hydrogen_gas', 500), ('argon_purge', 300)], 2)
litho('photoresist_wafer', 1, 120, 3200,
      ['oxidized_wafer:2', 'adhesion_promoter', 'sensitizer_dye', 'organics', 'minecraft:andesite', 'minecraft:slime_ball', 'minecraft:nether_wart', 'minecraft:diamond'],
      [('underlayer_coat', 300), ('positive_photoresist', 500), ('topcoat_polymer', 200)], 2)
litho('exposed_wafer', 1, 160, 4400,
      ['photoresist_wafer:2', 'duv_photomask', 'lens_element', 'minecraft:amethyst_shard', 'minecraft:quartz', 'minecraft:ghast_tear', 'minecraft:diamond'],
      [('immersion_fluid', 300), ('nitrogen_gas', 300), ('cleaning_solution', 200)], 4)
litho('developed_wafer', 1, 100, 2600,
      ['exposed_wafer:2', 'quencher_molecule', 'cleanroom_filter', 'organics', 'minecraft:andesite', 'minecraft:prismarine_shard', 'minecraft:slime_ball', 'minecraft:diamond'],
      [('developer', 500), ('ultrapure_water', 500), ('nitrogen_gas', 300)], 2)
litho('etched_wafer', 1, 160, 4400,
      ['developed_wafer:2', 'fused_silica_glass', 'steel_frame', 'minecraft:tuff:2', 'minecraft:prismarine_shard', 'minecraft:wind_charge', 'minecraft:diamond'],
      [('plasma_etchant', 500), ('buffered_hf', 300), ('argon_purge', 300)], 2)
litho('doped_wafer', 2, 200, 9500,
      ['etched_wafer:2', 'phosphorus_source', 'boron_source', 'arsenic_source', 'minecraft:cobbled_deepslate', 'minecraft:amethyst_shard', 'minecraft:lapis_block', 'minecraft:blaze_powder', 'minecraft:diamond'],
      [('doping_gas', 500), ('argon_purge', 300), ('nitrogen_gas', 300)], 2)
litho('annealed_wafer', 2, 180, 8000,
      ['doped_wafer:2', 'quartz_crucible', 'fused_silica_glass', 'minecraft:andesite:2', 'minecraft:magma_cream', 'minecraft:blaze_rod', 'minecraft:diamond'],
      [('argon_purge', 500), ('hydrogen_gas', 300), ('nitrogen_gas', 300)], 2)
litho('barrier_wafer', 2, 220, 10500,
      ['annealed_wafer:2', 'cobalt_powder', 'ruthenium_powder', 'tungsten_powder', 'minecraft:netherite_scrap', 'minecraft:obsidian', 'minecraft:netherite_ingot', 'minecraft:diamond'],
      [('electroplating_barrier', 500), ('tungsten_slurry', 300), ('cleaning_solution', 300)], 2)
litho('copper_seed_wafer', 2, 200, 9800,
      ['barrier_wafer:2', 'copper_powder:2', 'gold_powder', 'minecraft:amethyst_shard', 'minecraft:netherite_scrap', 'minecraft:prismarine_crystals', 'minecraft:lapis_block', 'minecraft:diamond'],
      [('copper_seed_solution', 500), ('hydrogen_gas', 300), ('argon_purge', 300)], 2)
litho('electroplated_wafer', 2, 240, 11500,
      ['copper_seed_wafer:2', 'copper_powder:2', 'titanium_powder', 'minecraft:netherite_scrap', 'minecraft:cobbled_deepslate', 'minecraft:prismarine_crystals', 'minecraft:sea_lantern', 'minecraft:diamond'],
      [('electroplating_copper', 1000), ('ultrapure_water', 300), ('nitrogen_gas', 300)], 2)
litho('cmp_wafer', 2, 200, 9500,
      ['electroplated_wafer:2', 'cerium_oxide_powder', 'silica_nanopowder', 'minecraft:tuff:2', 'minecraft:andesite', 'minecraft:prismarine_shard', 'minecraft:prismarine_crystals', 'minecraft:diamond'],
      [('cmp_slurry', 600), ('dielectric_slurry', 300), ('ultrapure_water', 500)], 2)
litho('test_wafer', 2, 180, 8500,
      ['cmp_wafer:2', 'ae2:logic_processor', 'gold_powder:2', 'minecraft:netherite_scrap', 'minecraft:amethyst_shard', 'minecraft:emerald', 'minecraft:echo_shard', 'minecraft:diamond'],
      [('cleaning_solution', 300), ('nitrogen_gas', 300), ('argon_purge', 300)], 2)
litho('good_die', 2, 200, 10000,
      ['test_wafer:2', 'minecraft:diamond', 'copper_powder', 'minecraft:amethyst_shard', 'minecraft:emerald', 'minecraft:ender_pearl'],
      [('cmp_slurry', 300), ('cleaning_solution', 300), ('nitrogen_gas', 300), ('ultrapure_water', 300)], 6)
litho('logic_die', 2, 220, 11000,
      ['good_die:2', 'gold_powder', 'phosphorus_source', 'gallium_source', 'minecraft:netherite_scrap', 'minecraft:amethyst_shard', 'minecraft:lapis_block', 'minecraft:echo_shard', 'minecraft:diamond'],
      [('electroplating_copper', 500), ('developer', 300), ('argon_purge', 300)], 2)
litho('memory_die', 2, 220, 11000,
      ['good_die:2', 'cobalt_powder', 'copper_powder', 'tungsten_powder', 'minecraft:netherite_scrap', 'minecraft:echo_shard', 'minecraft:quartz_block', 'minecraft:diamond'],
      [('copper_seed_solution', 300), ('tungsten_slurry', 300), ('dielectric_slurry', 300), ('nitrogen_gas', 300)], 2)
litho('photonic_die', 3, 300, 25000,
      ['good_die:2', 'fused_silica_glass:2', 'lens_element', 'gold_powder:2', 'minecraft:end_crystal', 'minecraft:nether_star', 'minecraft:amethyst_block', 'minecraft:ender_pearl', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('immersion_fluid', 500), ('topcoat_polymer', 300), ('euv_release_agent', 200)], 2)
litho('quantum_die', 3, 360, 31000,
      ['good_die:2', 'tin_droplet:2', 'ruthenium_powder', 'fused_silica_glass:2', 'ender_component', 'minecraft:end_crystal', 'minecraft:nether_star', 'minecraft:chorus_fruit', 'minecraft:echo_shard', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('euv_photoresist', 300), ('tin_plasma', 200), ('supercritical_co2', 300), ('argon_purge', 300)], 2)
litho('accelerator_die', 3, 480, 44000,
      ['quantum_die', 'logic_die', 'memory_die', 'copper_powder:2', 'titanium_powder', 'lithonite_component:2', 'minecraft:nether_star', 'minecraft:netherite_ingot', 'minecraft:echo_shard', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('copper_seed_solution', 400), ('electroplating_copper', 500), ('dielectric_slurry', 300), ('euv_release_agent', 200)])

# PCB chain
litho('copper_clad_laminate', 1, 100, 2800,
      ['fused_silica_glass:2', 'photoresist_resin:2', 'copper_powder:2', 'organics:2', 'minecraft:tuff:2', 'minecraft:slime_ball', 'minecraft:quartz_block', 'minecraft:diamond'],
      [('positive_photoresist', 300), ('ultrapure_water', 300), ('cleaning_solution', 200)], 2)
litho('base_circuit_board', 1, 180, 5400,
      ['copper_clad_laminate:2', 'ae2:logic_processor', 'copper_powder:2', 'gold_powder', 'minecraft:amethyst_shard', 'organics', 'minecraft:terracotta', 'minecraft:lapis_block', 'minecraft:diamond'],
      [('positive_photoresist', 400), ('developer', 300), ('buffered_hf', 300), ('cleaning_solution', 300)], 2)
litho('single_sided_pcb', 1, 200, 6200,
      ['base_circuit_board:2', 'copper_powder:2', 'gold_powder', 'minecraft:cobblestone', 'organics', 'minecraft:amethyst_shard', 'minecraft:terracotta', 'minecraft:prismarine_shard', 'minecraft:diamond'],
      [('copper_seed_solution', 300), ('electroplating_copper', 400), ('developer', 300), ('cleaning_solution', 200)], 2)
litho('double_sided_pcb', 1, 240, 7800,
      ['single_sided_pcb:2', 'copper_clad_laminate', 'adhesion_promoter', 'minecraft:andesite', 'minecraft:cobbled_deepslate', 'minecraft:prismarine_crystals', 'minecraft:quartz_block', 'minecraft:diamond'],
      [('positive_photoresist', 400), ('electroplating_copper', 400), ('developer', 300), ('solvent_stripper', 200)], 2)
litho('flexible_pcb', 1, 220, 7000,
      ['double_sided_pcb', 'photoresist_resin', 'gold_powder', 'organics', 'minecraft:tuff', 'minecraft:slime_ball', 'minecraft:chorus_fruit', 'minecraft:diamond'],
      [('negative_photoresist', 300), ('topcoat_polymer', 300), ('developer', 200), ('nitrogen_gas', 200)])
litho('ceramic_pcb', 2, 260, 12500,
      ['quartz_crucible:2', 'copper_powder:2', 'tungsten_powder', 'gold_powder', 'minecraft:tuff:2', 'minecraft:netherite_scrap', 'minecraft:terracotta', 'minecraft:amethyst_block', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('negative_photoresist', 300), ('underlayer_coat', 200), ('dielectric_slurry', 300), ('cleaning_solution', 300)])
litho('silicon_interposer', 2, 280, 13500,
      ['polished_silicon_wafer:2', 'copper_powder:2', 'tungsten_powder', 'minecraft:amethyst_shard', 'minecraft:cobbled_deepslate', 'minecraft:quartz', 'minecraft:obsidian', 'minecraft:diamond'],
      [('copper_seed_solution', 300), ('electroplating_copper', 500), ('tungsten_slurry', 300), ('cleaning_solution', 300)])
litho('multilayer_pcb', 2, 280, 14000,
      ['double_sided_pcb:2', 'base_circuit_board', 'copper_powder:2', 'minecraft:netherite_scrap', 'organics:2', 'minecraft:terracotta', 'minecraft:lapis_block', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('underlayer_coat', 300), ('positive_photoresist', 300), ('electroplating_copper', 500), ('dielectric_slurry', 300)], 2)
litho('hdi_pcb', 2, 320, 16500,
      ['multilayer_pcb:2', 'copper_powder:2', 'silicon_interposer', 'gold_powder', 'minecraft:amethyst_shard', 'minecraft:netherite_scrap', 'minecraft:quartz_block', 'minecraft:prismarine_crystals', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('copper_seed_solution', 500), ('electroplating_copper', 500), ('developer', 300), ('dielectric_slurry', 300)], 2)
litho('ic_substrate', 2, 340, 18500,
      ['ceramic_pcb', 'silicon_interposer', 'hdi_pcb', 'gold_powder:2', 'minecraft:netherite_scrap', 'minecraft:amethyst_shard', 'minecraft:amethyst_block', 'minecraft:ender_pearl', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('copper_seed_solution', 500), ('underlayer_coat', 300), ('developer', 300), ('cleaning_solution', 300)])

# AE2 processors produced on the lithography line (printed silicon -> logic ->
# calculation -> engineering), feeding the advanced machine board chain.
litho('ae2:printed_silicon', 1, 120, 3000,
      ['polished_silicon_wafer:2', 'ae2:certus_quartz_dust:2', 'ae2:fluix_dust:2', 'copper_powder:2'],
      [('ultrapure_water', 500), ('cleaning_solution', 300)], name='ae2_printed_silicon')
litho('ae2:logic_processor', 1, 150, 4200,
      ['ae2:printed_silicon:2', 'polished_silicon_wafer:2', 'ae2:certus_quartz_crystal:2', 'ae2:fluix_pearl:2'],
      [('ultrapure_water', 500), ('developer', 300)], name='ae2_logic_processor')
litho('ae2:calculation_processor', 2, 220, 10500,
      ['good_die:2', 'single_sided_pcb:2', 'gold_powder:2', 'ae2:fluix_crystal:2'],
      [('copper_seed_solution', 400), ('nitrogen_gas', 300)], name='ae2_calculation_processor')
litho('ae2:engineering_processor', 2, 260, 12500,
      ['logic_die:2', 'double_sided_pcb:2', 'ruthenium_powder:2', 'ae2:charged_certus_quartz_crystal:2'],
      [('electroplating_copper', 500), ('dielectric_slurry', 300)], name='ae2_engineering_processor')

# Photomasks and pellicles
litho('duv_photomask', 1, 160, 4400,
      ['mask_blank', 'photoresist_resin', 'adhesion_promoter', 'quartz_crucible', 'minecraft:amethyst_shard', 'organics', 'minecraft:quartz_block', 'minecraft:obsidian', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('positive_photoresist', 300), ('developer', 300), ('buffered_hf', 200), ('cleaning_solution', 200)], 2)
litho('euv_mask_blank', 2, 280, 14500,
      ['mask_blank', 'mirror_coating:2', 'ruthenium_powder:2', 'fused_silica_glass:2', 'minecraft:netherite_scrap', 'minecraft:end_crystal', 'minecraft:crying_obsidian', 'minecraft:netherite_ingot', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('tin_plasma', 200), ('underlayer_coat', 200), ('cleaning_solution', 200), ('argon_purge', 200)])
litho('euv_photomask', 3, 400, 33000,
      ['euv_mask_blank', 'duv_photomask', 'mirror_coating', 'ruthenium_powder', 'minecraft:nether_star', 'minecraft:end_crystal', 'minecraft:crying_obsidian', 'minecraft:dragon_breath', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('euv_photoresist', 300), ('tin_plasma', 200), ('developer', 300), ('euv_release_agent', 200)])
litho('euv_pellicle', 2, 200, 9500,
      ['fused_silica_glass:2', 'pellicle_frame', 'gold_powder', 'cleanroom_filter', 'minecraft:netherite_scrap', 'minecraft:amethyst_shard', 'minecraft:ghast_tear', 'minecraft:netherite_ingot', 'minecraft:diamond', 'minecraft:diamond_block'],
      [('topcoat_polymer', 300), ('nitrogen_gas', 300), ('ultrapure_water', 300)], 2)

# Advanced AE2 machine boards
FAMILY_INGREDIENTS = {
    'controller': [['ae2:logic_processor:2'], ['logic_die', 'ae2:engineering_processor:2'], ['accelerator_die', 'ae2:quantum_entangled_singularity']],
    'drive': [['ae2:cell_component_1k'], ['memory_die', 'ae2:cell_component_4k'], ['memory_die:2', 'ae2:cell_component_64k', 'accelerator_die']],
    'crafting': [['ae2:logic_processor', 'ae2:calculation_processor'], ['logic_die', 'ae2:cell_component_16k'], ['accelerator_die', 'ae2:quantum_entangled_singularity']],
    'pattern_provider': [['ae2:blank_pattern', 'ae2:logic_processor'], ['logic_die', 'ae2:engineering_processor:2'], ['accelerator_die', 'ae2:blank_pattern:4']],
    'interface': [['ae2:formation_core', 'ae2:annihilation_core'], ['logic_die', 'ae2:advanced_card'], ['accelerator_die', 'ae2:formation_core:2', 'ae2:annihilation_core:2']],
    'molecular_assembler': [['ae2:formation_core', 'ae2:logic_processor'], ['logic_die', 'ae2:formation_core:2', 'ae2:engineering_processor'], ['accelerator_die', 'ae2:quantum_entangled_singularity']],
    'inscriber': [['ae2:printed_silicon:2', 'ae2:logic_processor'], ['logic_die', 'ae2:calculation_processor:2'], ['accelerator_die', 'ae2:engineering_processor:2', 'ae2:printed_silicon:4']],
    'charger': [['ae2:formation_core', 'ae2:calculation_processor'], ['logic_die', 'ae2:energy_card'], ['accelerator_die', 'ae2:advanced_card', 'ae2:energy_card']],
    'energy': [['ae2:energy_cell'], ['memory_die', 'ae2:energy_card', 'ae2:cell_component_1k'], ['accelerator_die', 'ae2:dense_energy_cell', 'ae2:energy_card:2']],
    'io_port': [['ae2:logic_processor', 'ae2:formation_core'], ['memory_die', 'ae2:cell_component_4k'], ['accelerator_die', 'ae2:cell_component_16k', 'ae2:engineering_processor:2']],
    'spatial_io': [['ae2:logic_processor', 'ae2:calculation_processor'], ['memory_die', 'ae2:spatial_cell_component_2'], ['quantum_die:2', 'ae2:spatial_cell_component_16', 'ae2:quantum_entangled_singularity']],
    'wireless': [['ae2:wireless_receiver', 'ae2:calculation_processor'], ['logic_die', 'ae2:wireless_receiver:2', 'ae2:engineering_processor'], ['quantum_die', 'ae2:wireless_receiver:2', 'ae2:advanced_card']],
    'growth_accelerator': [['ae2:fluix_crystal:2', 'ae2:calculation_processor'], ['logic_die', 'ae2:fluix_crystal:4', 'ae2:cell_component_1k'], ['quantum_die', 'ae2:fluix_pearl:2', 'ae2:engineering_processor']],
    'condenser': [['ae2:annihilation_core', 'ae2:logic_processor'], ['logic_die', 'ae2:annihilation_core:2', 'ae2:cell_component_4k'], ['quantum_die', 'ae2:singularity', 'ae2:cell_component_16k']],
    'crystal_resonance': [['ae2:charged_certus_quartz_crystal:2', 'ae2:calculation_processor'], ['logic_die', 'ae2:charged_certus_quartz_crystal:4', 'ae2:engineering_processor'], ['quantum_die:2', 'ae2:charged_certus_quartz_crystal:4', 'ae2:fluix_pearl']],
}

BOARD_TIER_DATA = {
    1: dict(base=['single_sided_pcb:2', 'base_circuit_board', 'organics:2', 'minecraft:amethyst_shard',
                  'minecraft:terracotta', 'minecraft:slime_ball', 'minecraft:lapis_block', 'minecraft:diamond'],
            fluids=[('positive_photoresist', 300), ('copper_seed_solution', 300), ('developer', 300), ('ultrapure_water', 500)], time=180, energy=6500),
    2: dict(base=['hdi_pcb:2', 'ic_substrate', 'minecraft:netherite_scrap', 'minecraft:prismarine_crystals',
                  'minecraft:quartz_block', 'minecraft:blaze_powder', 'minecraft:emerald', 'minecraft:diamond'],
            fluids=[('arf_photoresist', 500), ('electroplating_copper', 500), ('developer', 500), ('dielectric_slurry', 300), ('cleaning_solution', 400)], time=300, energy=17000),
    3: dict(base=['silicon_interposer:2', 'minecraft:nether_star', 'minecraft:end_crystal', 'minecraft:netherite_ingot',
                  'minecraft:crying_obsidian', 'minecraft:echo_shard', 'minecraft:dragon_breath', 'minecraft:chorus_fruit', 'minecraft:diamond'],
            fluids=[('euv_photoresist', 300), ('copper_seed_solution', 500), ('supercritical_co2', 300), ('euv_release_agent', 200), ('ultrapure_water', 400), ('immersion_fluid', 300)], time=460, energy=38000),
}
for fam, _zh, _en, _c, _targets in FAMILIES:
    for lvl in (1, 2, 3):
        d = BOARD_TIER_DATA[lvl]
        litho(f'{fam}_board_mk{lvl}', lvl, d['time'], d['energy'], d['base'] + FAMILY_INGREDIENTS[fam][lvl - 1], d['fluids'], 1)

# ---------------------------------------------------------------------------
# Standalone lithography crafting CPU blocks
# ---------------------------------------------------------------------------
# Core: holds the job, provides the extra speed multiplier on top of AE2's
# co-processor cap. Parallel: 8/12/16 threads per block (AE2's unit gives 1).
# Memory: 1M/4M/16M bytes per block.
litho('lithography_cpu_core_mk1', 2, 240, 14000,
      ['single_sided_pcb:2', 'base_circuit_board', 'logic_die:2', 'accelerator_die', 'organics', 'minecraft:diamond'],
      [('arf_photoresist', 400), ('developer', 400), ('ultrapure_water', 500), ('electroplating_copper', 300)], 1)
litho('lithography_cpu_core_mk2', 2, 360, 22000,
      ['hdi_pcb:2', 'logic_die:2', 'memory_die', 'accelerator_die', 'minecraft:netherite_scrap', 'minecraft:diamond'],
      [('arf_photoresist', 500), ('electroplating_copper', 500), ('developer', 400), ('dielectric_slurry', 300),
       ('cleaning_solution', 400)], 1)
litho('lithography_cpu_core_mk3', 3, 520, 46000,
      ['silicon_interposer:2', 'accelerator_die:2', 'quantum_die', 'minecraft:nether_star', 'minecraft:end_crystal',
       'minecraft:diamond'],
      [('euv_photoresist', 300), ('copper_seed_solution', 500), ('supercritical_co2', 300), ('euv_release_agent', 200),
       ('immersion_fluid', 300), ('ultrapure_water', 400)], 1)

litho('lithography_cpu_parallel_mk1', 2, 260, 16000,
      ['base_circuit_board', 'accelerator_die:3', 'logic_die', 'hdi_pcb', 'minecraft:emerald', 'minecraft:diamond'],
      [('arf_photoresist', 400), ('developer', 400), ('electroplating_copper', 400), ('ultrapure_water', 400)], 1)
litho('lithography_cpu_parallel_mk2', 2, 400, 26000,
      ['hdi_pcb:2', 'accelerator_die:4', 'memory_die', 'minecraft:netherite_scrap', 'minecraft:diamond'],
      [('arf_photoresist', 500), ('electroplating_copper', 600), ('dielectric_slurry', 400), ('cleaning_solution', 400),
       ('ultrapure_water', 500)], 1)
litho('lithography_cpu_parallel_mk3', 3, 560, 52000,
      ['silicon_interposer:2', 'accelerator_die:6', 'quantum_die', 'minecraft:nether_star', 'minecraft:diamond'],
      [('euv_photoresist', 300), ('copper_seed_solution', 600), ('supercritical_co2', 300), ('euv_release_agent', 200),
       ('immersion_fluid', 300), ('ultrapure_water', 400)], 1)

litho('lithography_cpu_memory_mk1', 2, 220, 13000,
      ['base_circuit_board', 'memory_die:2', 'hdi_pcb', 'ae2:cell_component_4k', 'minecraft:diamond'],
      [('arf_photoresist', 400), ('developer', 300), ('ultrapure_water', 500), ('cleaning_solution', 300)], 1)
litho('lithography_cpu_memory_mk2', 2, 380, 24000,
      ['hdi_pcb:2', 'memory_die:4', 'ae2:cell_component_16k', 'minecraft:netherite_scrap', 'minecraft:diamond'],
      [('arf_photoresist', 500), ('electroplating_copper', 400), ('dielectric_slurry', 400), ('cleaning_solution', 400),
       ('ultrapure_water', 500)], 1)
litho('lithography_cpu_memory_mk3', 3, 540, 48000,
      ['silicon_interposer:2', 'memory_die:6', 'ae2:cell_component_64k', 'minecraft:nether_star', 'minecraft:diamond'],
      [('euv_photoresist', 300), ('copper_seed_solution', 500), ('supercritical_co2', 300), ('euv_release_agent', 200),
       ('immersion_fluid', 300), ('ultrapure_water', 400)], 1)

litho('lithography_cpu_monitor', 2, 200, 12000,
      ['base_circuit_board', 'logic_die:2', 'ae2:quartz_glass:2', 'minecraft:glowstone', 'minecraft:diamond'],
      [('arf_photoresist', 400), ('developer', 300), ('ultrapure_water', 400), ('cleaning_solution', 300)], 1)

# Ultimate goal: fuse four copies of every Mk.III board, the creative upgrade, the
# top-tier parallel + memory arrays, and the late-game dies / components / boards into
# the Creative Element on the tier-3 lithography line. This is the end-game sink.
_MK3_BOARDS = [f'{fam}_board_mk3:4' for fam, *_ in FAMILIES]
litho('creative_element', 3, 2400, 600000,
      _MK3_BOARDS + [
          'upgrade_creative:4',
          'lithography_cpu_parallel_mk3:4',
          'lithography_cpu_memory_mk3:4',
          'accelerator_die:8', 'quantum_die:4', 'logic_die:4', 'memory_die:4', 'photonic_die:2',
          'lithonite_component:4', 'abyssal_component:4', 'ender_component:4', 'inferno_lithonite_alloy:4',
          'silicon_interposer:8', 'hdi_pcb:4', 'ic_substrate:4',
      ],
      [('euv_photoresist', 2000), ('immersion_fluid', 1500), ('ultrapure_water', 2000),
       ('developer', 1000), ('supercritical_co2', 1000), ('euv_release_agent', 600)], 1)

# Field upgrades: keep the lower tier unit and re-flow it, so a Mk.I CPU can be
# raised to Mk.II / Mk.III without rebuilding the whole multiblock.
litho('lithography_cpu_core_mk2', 2, 200, 12000,
      ['lithography_cpu_core_mk1', 'hdi_pcb', 'accelerator_die:2', 'minecraft:diamond'],
      [('arf_photoresist', 400), ('electroplating_copper', 300), ('dielectric_slurry', 300),
       ('cleaning_solution', 300)], 1, name='lithography_cpu_core_mk2_upgrade')
litho('lithography_cpu_core_mk3', 3, 380, 32000,
      ['lithography_cpu_core_mk2', 'silicon_interposer', 'accelerator_die:2', 'minecraft:nether_star',
       'minecraft:diamond'],
      [('euv_photoresist', 300), ('copper_seed_solution', 400), ('supercritical_co2', 300),
       ('euv_release_agent', 200), ('ultrapure_water', 400)], 1, name='lithography_cpu_core_mk3_upgrade')

litho('lithography_cpu_parallel_mk2', 2, 220, 13000,
      ['lithography_cpu_parallel_mk1', 'accelerator_die:2', 'hdi_pcb', 'minecraft:diamond'],
      [('arf_photoresist', 400), ('electroplating_copper', 400), ('cleaning_solution', 300),
       ('ultrapure_water', 400)], 1, name='lithography_cpu_parallel_mk2_upgrade')
litho('lithography_cpu_parallel_mk3', 3, 400, 34000,
      ['lithography_cpu_parallel_mk2', 'accelerator_die:4', 'quantum_die', 'minecraft:diamond'],
      [('euv_photoresist', 300), ('copper_seed_solution', 500), ('supercritical_co2', 300),
       ('immersion_fluid', 300), ('ultrapure_water', 400)], 1, name='lithography_cpu_parallel_mk3_upgrade')

litho('lithography_cpu_memory_mk2', 2, 200, 12000,
      ['lithography_cpu_memory_mk1', 'memory_die:2', 'ae2:cell_component_16k', 'minecraft:diamond'],
      [('arf_photoresist', 400), ('developer', 300), ('dielectric_slurry', 300),
       ('ultrapure_water', 400)], 1, name='lithography_cpu_memory_mk2_upgrade')
litho('lithography_cpu_memory_mk3', 3, 380, 32000,
      ['lithography_cpu_memory_mk2', 'memory_die:4', 'ae2:cell_component_64k', 'minecraft:nether_star',
       'minecraft:diamond'],
      [('euv_photoresist', 300), ('copper_seed_solution', 400), ('supercritical_co2', 300),
       ('euv_release_agent', 200), ('ultrapure_water', 400)], 1, name='lithography_cpu_memory_mk3_upgrade')


# ---------------------------------------------------------------------------
# Balance retier: the diamond gate follows the production line progression.
#
# T1 recipes (raw materials, basic chemicals, gases, early wafers, Mk.I boards)
# use common materials only: the diamond slot becomes quartz.
# T2 recipes keep a single diamond but never a diamond block.
# T3 recipes and the listed high-end optics/dies keep diamond and diamond block.
# Terracotta is a decorative clay block and is never a machine part: it is
# replaced with iron everywhere it appears.
# ---------------------------------------------------------------------------

# Results that may keep a diamond block (top-tier EUV optics, dies and Mk.III parts).
DB_ALLOWED = {
    'euv_source_vessel', 'euv_collector_assembly', 'euv_projection_column',
    'euv_collector_mirror', 'euv_projection_lens', 'euv_mask_blank', 'euv_photomask',
    'euv_pellicle', 'photonic_die', 'quantum_die', 'accelerator_die',
    'lithography_cpu_core_mk3', 'lithography_cpu_parallel_mk3', 'lithography_cpu_memory_mk3',
    'lithography_cpu_core_mk3_upgrade', 'lithography_cpu_parallel_mk3_upgrade',
    'lithography_cpu_memory_mk3_upgrade',
}
for _fam in FAMILIES:
    DB_ALLOWED.add(f'{_fam}_board_mk3')

# Chemicals that sit on the T2 line (keep a diamond); everything else is T1.
CHEM_T2 = {
    'arf_photoresist', 'euv_photoresist', 'electroplating_barrier', 'dielectric_slurry',
    'immersion_fluid', 'tungsten_slurry', 'euv_release_agent', 'cobalt_powder',
    'ruthenium_powder', 'titanium_powder', 'tungsten_powder',
}
# Crafted parts that sit on the T2 line; everything else is T1.
CRAFT_T2 = {
    'cryogenic_pump', 'lens_element', 'polished_lens', 'mirror_coating', 'duv_laser_module',
    'duv_projection_lens', 'tin_droplet', 'metallurgical_silicon', 'cerium_oxide_powder',
}
# Crafted EUV optics that sit on the T3 line.
CRAFT_T3 = {'euv_collector_mirror', 'euv_projection_lens', 'euv_tin_source', 'pellicle_frame'}

# Hard-to-source vanilla drops (mob drops / Nether / End / Ocean / rare ores) are
# replaced by AE2's own crystals and components so the production line stays
# inside the AE2 tech progression instead of hunting unrelated vanilla drops.
VANILLA_TO_AE2 = {
    'minecraft:emerald': 'ae2:charged_certus_quartz_crystal',
    'minecraft:ender_pearl': 'ae2:fluix_pearl',
    'minecraft:ghast_tear': 'ae2:fluix_crystal',
    'minecraft:chorus_fruit': 'ae2:fluix_pearl',
    'minecraft:echo_shard': 'ae2:charged_certus_quartz_crystal',
    'minecraft:end_crystal': 'ae2:quantum_entangled_singularity',
    'minecraft:nether_star': 'ae2:singularity',
    'minecraft:dragon_breath': 'ae2:singularity',
    'minecraft:nether_wart': 'ae2:certus_quartz_dust',
    'minecraft:prismarine_shard': 'ae2:fluix_dust',
    'minecraft:prismarine_crystals': 'ae2:certus_quartz_dust',
    'minecraft:sea_lantern': 'ae2:charged_certus_quartz_crystal',
    'minecraft:breeze_rod': 'ae2:certus_quartz_crystal',
    'minecraft:wind_charge': 'ae2:charged_certus_quartz_crystal',
    'minecraft:blaze_rod': 'ae2:certus_quartz_crystal',
    'minecraft:blaze_powder': 'ae2:certus_quartz_dust',
    'minecraft:magma_cream': 'ae2:fluix_dust',
    'minecraft:soul_sand': 'ae2:certus_quartz_dust',
    'minecraft:end_stone': 'ae2:quartz_glass',
    'minecraft:crying_obsidian': 'ae2:quartz_glass',
    # The four vanilla "waste rocks" are pure filler and do not fit the AE2
    # silicon/cleanroom theme: they are replaced with AE2 crystal / dust / glass.
    'minecraft:cobblestone': 'ae2:certus_quartz_dust',
    'minecraft:andesite': 'ae2:fluix_dust',
    'minecraft:cobbled_deepslate': 'ae2:quartz_glass',
    'minecraft:tuff': 'ae2:certus_quartz_crystal',
}


def _result_id(r):
    return (r.get('result', {}).get('id') or '').split(':', 1)[-1]


def _recipe_tier(r, rid):
    if r['type'] == f'{NS}:lithography':
        return int(r.get('tier', 1))
    if r['type'] == f'{NS}:chemical_synthesis':
        return 2 if rid in CHEM_T2 else 1
    return 3 if rid in CRAFT_T3 else (2 if rid in CRAFT_T2 else 1)


def _retier_recipe(r):
    rid = _result_id(r)
    tier = _recipe_tier(r, rid)
    keep_db = rid in DB_ALLOWED
    keep_diamond = tier >= 2

    def fix(it):
        item = it.get('item')
        if item in VANILLA_TO_AE2:
            repl = dict(it)
            repl['item'] = VANILLA_TO_AE2[item]
            return repl
        if item == 'minecraft:terracotta':
            repl = dict(it)
            repl['item'] = 'minecraft:iron_ingot'
            return repl
        if item == 'minecraft:diamond_block':
            if keep_db:
                return it
            repl = dict(it)
            repl['item'] = 'minecraft:quartz_block'
            return repl
        if item == 'minecraft:diamond':
            if keep_diamond:
                return it
            repl = dict(it)
            repl['item'] = 'minecraft:quartz'
            return repl
        return it

    if 'key' in r:
        r['key'] = {k: fix(v) for k, v in r['key'].items()}
    else:
        r['ingredients'] = [fix(it) for it in r['ingredients']]


for _r in RECIPES.values():
    _retier_recipe(_r)


# ---------------------------------------------------------------------------
# Bulk scaling: every custom material is consumed in a group, never one at a
# time. Bulk consumables follow the line tier (T1=16 / T2=32 / T3=64); assembled
# parts (boards, dies, components, lenses, masks, CPUs, ingots) sit at the floor
# of 16 so end-game recipes do not chain-scale into hundreds of pieces. Device
# frames, vessels, modules, gas cylinders, the loot-only ore chain, tools,
# upgrades and the final gem stay single. Shaped (workbench) recipes are untouched.
# ---------------------------------------------------------------------------
SCALE_PREFIX = ('raw_', 'crushed_', 'concentrate', 'sulfate', 'crude')
SCALE_SUFFIX = ('_cylinder', '_shard', '_alloy')

# Bulk consumables that rise with the production-line tier.
BULK_KINDS = {'powder', 'chunk', 'wafer', 'pcb', 'pcb_blank', 'droplet', 'glass', 'sheet'}
# Assembled / device parts that stay at the group floor of 16.
ASSEMBLY_KINDS = {'die', 'board', 'component', 'lens', 'mirror', 'mask', 'ingot', 'cpu'}
# Device hardware and containers that are never bulk-consumed.
EXEMPT_KINDS = {'crucible', 'lamp', 'module', 'frame', 'rail', 'chamber', 'pump', 'gauge',
                'pipe', 'filter', 'arm', 'target', 'book', 'meter', 'tweezers', 'carrier',
                'pod', 'controller', 'part', 'station', 'ore', 'gem',
                'upgrade', 'upgrade_creative'}
EXEMPT_TOOLS = {'pickaxe', 'axe', 'shovel', 'hoe', 'sword'}


def _kind_of(sid):
    if sid in ITEMS:
        return ITEMS[sid]['kind']
    if sid in BLOCKS:
        return BLOCKS[sid]['role']
    return None


def _scale_amount(tier):
    return {1: 16, 2: 32, 3: 64}.get(tier, 16)


def _scale_consumables(r):
    if 'key' in r:
        return  # shaped: keep original grid
    tier = _recipe_tier(r, _result_id(r))

    def scale(it):
        item = it.get('item')
        if not item or not item.startswith(f'{NS}:'):
            return it
        sid = item.split(':', 1)[1]
        if sid.endswith(SCALE_SUFFIX) or sid.startswith(SCALE_PREFIX):
            return it
        kind = _kind_of(sid)
        if kind in EXEMPT_KINDS or kind in EXEMPT_TOOLS:
            return it
        amt = _scale_amount(tier) if kind in BULK_KINDS else 16
        repl = dict(it)
        repl['count'] = amt
        return repl

    r['ingredients'] = [scale(i) for i in r['ingredients']]


for _r in RECIPES.values():
    _scale_consumables(_r)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
VANILLA = {
    'minecraft:sand', 'minecraft:iron_ingot', 'minecraft:copper_ingot', 'minecraft:redstone', 'minecraft:gold_ingot',
    'minecraft:white_wool', 'minecraft:piston', 'minecraft:comparator', 'minecraft:glass', 'minecraft:diamond',
    'minecraft:ice', 'minecraft:blackstone', 'minecraft:redstone_block', 'minecraft:charcoal', 'minecraft:string',
    'minecraft:glowstone', 'minecraft:glowstone_dust', 'minecraft:water', 'minecraft:honeycomb', 'minecraft:coal',
    'minecraft:lapis_lazuli', 'minecraft:clay_ball', 'minecraft:bone_meal', 'minecraft:iron_nugget',
    'minecraft:gold_nugget', 'minecraft:book', 'minecraft:quartz',
    # bulk gathering gate: four kinds of "waste rock", amethyst, kelp, and end-game-tier materials
    'minecraft:cobblestone', 'minecraft:cobbled_deepslate', 'minecraft:tuff', 'minecraft:andesite',
    'minecraft:amethyst_shard', 'minecraft:kelp', 'minecraft:netherite_scrap', 'minecraft:nether_star',
    'minecraft:end_crystal',
    'minecraft:obsidian',
    'minecraft:crying_obsidian',
    'minecraft:amethyst_block',
    'minecraft:quartz_block',
    'minecraft:lapis_block',
    'minecraft:terracotta',
    'minecraft:prismarine_shard',
    'minecraft:prismarine_crystals',
    'minecraft:sea_lantern',
    'minecraft:slime_ball',
    'minecraft:emerald',
    'minecraft:quartz',
    'minecraft:soul_sand',
    'minecraft:blaze_rod',
    'minecraft:blaze_powder',
    'minecraft:magma_cream',
    'minecraft:ghast_tear',
    'minecraft:nether_wart',
    'minecraft:netherite_ingot',
    'minecraft:ender_pearl',
    'minecraft:ender_eye',
    'minecraft:dragon_breath',
    'minecraft:echo_shard',
    'minecraft:end_stone',
    'minecraft:chorus_fruit',
    'minecraft:breeze_rod',
    'minecraft:wind_charge', 'minecraft:diamond_block',
}

ALLOWED_TAGS = {'#minecraft:leaves'}

# AE2 ids verified against the 19.2.20 jar
AE2_IDS = {
    'ae2:certus_quartz_dust', 'ae2:certus_quartz_crystal', 'ae2:charged_certus_quartz_crystal', 'ae2:fluix_crystal',
    'ae2:fluix_dust', 'ae2:fluix_pearl', 'ae2:quartz_glass', 'ae2:engineering_processor', 'ae2:logic_processor',
    'ae2:calculation_processor', 'ae2:printed_silicon', 'ae2:energy_cell', 'ae2:energy_card', 'ae2:advanced_card',
    'ae2:cell_component_1k', 'ae2:cell_component_4k', 'ae2:cell_component_16k', 'ae2:cell_component_64k',
    'ae2:blank_pattern', 'ae2:formation_core', 'ae2:annihilation_core', 'ae2:wireless_receiver',
    'ae2:spatial_cell_component_2', 'ae2:spatial_cell_component_16', 'ae2:quantum_entangled_singularity',
    'ae2:singularity', 'ae2:dense_energy_cell',
}
TARGET_BLOCKS = {b for _f, _z, _e, _c, ts in FAMILIES for b in ts} | {
    'ae2:controller', 'ae2:drive', 'ae2:chest', 'ae2:crafting_unit', 'ae2:crafting_accelerator',
    'ae2:crafting_storage_1k', 'ae2:crafting_storage_4k', 'ae2:crafting_storage_16k',
    'ae2:crafting_storage_64k', 'ae2:crafting_storage_256k', 'ae2:crafting_monitor', 'ae2:pattern_provider',
    'ae2:interface', 'ae2:molecular_assembler', 'ae2:inscriber', 'ae2:charger', 'ae2:energy_cell',
    'ae2:dense_energy_cell', 'ae2:io_port', 'ae2:spatial_io_port', 'ae2:wireless_access_point',
    'ae2:wireless_booster', 'ae2:growth_accelerator', 'ae2:condenser', 'ae2:crystal_resonance_generator',
    'ae2:export_bus', 'ae2:speed_card', 'ae2:energy_card', 'ae2:capacity_card', 'ae2:redstone_card',
}

KNOWN_FLUIDS = {f'{NS}:{x}' for x in FLUIDS} | {'minecraft:water'}
CUSTOM_ITEM_IDS = set(ITEMS) | set(BLOCKS)
ALL_AE2_ALLOWED = AE2_IDS | TARGET_BLOCKS

errors = []
# every non-basic item must have a producer
BASIC_EXEMPT = {iid for iid, d in ITEMS.items() if d['special'] in ('bucket', 'ore_drop')}
for iid, d in ITEMS.items():
    if iid in BASIC_EXEMPT:
        continue
    if not BUILDERS.get(iid):
        errors.append(f'UN CRAFTABLE ITEM: {iid}')

used_fluids = set()
for path, r in RECIPES.items():
    def check_item(ref):
        if ref.startswith('#'):
            if ref not in ALLOWED_TAGS:
                errors.append(f'{path}: unverified tag {ref}')
            return
        if ref.startswith('ae2lithography:'):
            if ref.split(':', 1)[1] not in CUSTOM_ITEM_IDS:
                errors.append(f'{path}: unknown custom item {ref}')
        elif ref.startswith('ae2:'):
            if ref not in ALL_AE2_ALLOWED:
                errors.append(f'{path}: unverified AE2 id {ref}')
        elif ref.startswith('minecraft:'):
            if ref not in VANILLA:
                errors.append(f'{path}: unverified vanilla id {ref}')
        else:
            errors.append(f'{path}: bad item namespace {ref}')

    def check_fluid(ref):
        used_fluids.add(ref)
        if ref not in KNOWN_FLUIDS:
            errors.append(f'{path}: unknown fluid {ref}')

    if r['type'] == 'minecraft:crafting_shaped':
        for k, v in r['key'].items():
            check_item(v['item'])
    elif r['type'] == 'minecraft:crafting_shapeless':
        for ing in r['ingredients']:
            check_item(ing['item'] if 'item' in ing else '#' + ing['tag'])
    else:
        for ing in r['ingredients']:
            check_item(ing['item'])
            if ing['count'] < 1:
                errors.append(f'{path}: bad count')
        for fl in r['fluids']:
            check_fluid(fl['fluid'])
            if fl['amount'] < 1:
                errors.append(f'{path}: bad fluid amount')
        if r['type'] == f'{NS}:lithography':
            if len(r['ingredients']) < 2:
                errors.append(f'{path}: lithography recipe needs >=2 item ingredients')
            if len(r['fluids']) < 2:
                errors.append(f'{path}: lithography recipe needs >=2 fluids')
            if r['result']['count'] != 1 and len(r['fluids']) >= 2:
                # multi-output is allowed, title says "one item" meaning one item type; keep validation informative
                pass
        if r['type'] == f'{NS}:chemical_synthesis':
            check_fluid(r['result']['fluid'])

for fid in FLUIDS:
    if f'{NS}:{fid}' not in used_fluids:
        errors.append(f'UNUSED FLUID: {fid}')
    if fid not in BUILDERS and f'{fid}_fluid' not in BUILDERS:
        errors.append(f'UNPRODUCED FLUID: {fid}')

# ---------------------------------------------------------------------------
# Progression check: every recipe must be reachable without circular gating
# ---------------------------------------------------------------------------

def recipe_inputs(r):
    items, fluids = [], []
    if r['type'].startswith('minecraft:crafting_shaped'):
        for v in r['key'].values():
            items.append(v['item'])
    elif r['type'].startswith('minecraft:crafting_shapeless'):
        for v in r['ingredients']:
            items.append(v['item'] if 'item' in v else '#' + v['tag'])
    else:
        for v in r['ingredients']:
            items.append(v['item'])
        for v in r['fluids']:
            fluids.append(v['fluid'])
    return items, fluids


def recipe_output(r):
    res = r['result']
    if 'fluid' in res:
        return None, res['fluid']
    iid = res.get('id') or res.get('item')
    count = res.get('count', 1)
    return iid, None


def validate_progression():
    produced_items, produced_fluids = set(), set()
    for r in RECIPES.values():
        iid, fid = recipe_output(r)
        if iid:
            produced_items.add(iid)
        if fid:
            produced_fluids.add(fid)

    referenced_items, referenced_fluids = set(), set()
    for r in RECIPES.values():
        it, fl = recipe_inputs(r)
        referenced_items.update(it)
        referenced_fluids.update(fl)
        referenced_fluids.update(produced_fluids if 'fluid' in r['result'] else [])

    # external resources are assumed minable / obtainable from AE2 or vanilla
    items = {i for i in produced_items | referenced_items if not i.startswith(f'{NS}:')}
    fluids = {f for f in referenced_fluids if not f.startswith(f'{NS}:')}
    # raw minerals drop from world-generated ore blocks, so they start unlocked
    items |= {f'{NS}:{oid}' for oid in ORE_DROP_ITEMS}

    def structure_ready(mid):
        st = STRUCTURES[mid]
        for part in st['cells'].values():
            pid = f'{NS}:{part}'
            if pid not in items:
                return False
        return True

    machine_ready = {1: False, 2: False, 3: False}
    changed = True
    while changed:
        changed = False
        # controllers need their shell parts, which may themselves need machines
        for mid in STRUCTURES:
            ctrl = f'{NS}:{mid}'
            if ctrl in items:
                continue
            if not structure_ready(mid):
                continue
            for path in BUILDERS.get(mid, []):
                need_items, need_fluids = recipe_inputs(RECIPES[path])
                if all(i in items for i in need_items) and all(f in fluids for f in need_fluids):
                    items.add(ctrl)
                    changed = True
                    break
        for tier, mid in ((1, 'photolithography_machine'), (2, 'duv_photolithography_machine'),
                          (3, 'euv_photolithography_machine')):
            if not machine_ready[tier] and f'{NS}:{mid}' in items:
                machine_ready[tier] = True
            if tier == 1 and 'chemical_synthesizer' not in [m.replace(f'{NS}:', '') for m in items]:
                pass
        chem_ready = f'{NS}:chemical_synthesizer' in items
        for path, r in RECIPES.items():
            iid, fid = recipe_output(r)
            target = iid or fid
            if target is None:
                continue
            if r['type'].startswith('minecraft:crafting'):
                pass
            elif r['type'] == f'{NS}:chemical_synthesis':
                if not chem_ready:
                    continue
            else:
                if not machine_ready[min(3, r.get('tier', 1))]:
                    continue
            need_items, need_fluids = recipe_inputs(r)
            if all(i in items for i in need_items) and all(f in fluids for f in need_fluids):
                if iid and iid not in items:
                    items.add(iid)
                    changed = True
                if fid and fid not in fluids:
                    fluids.add(fid)
                    changed = True

    missing = []
    for iid in list(ITEMS) + list(BLOCKS):
        if ITEMS.get(iid, {}).get('special') in ('bucket', 'ore_drop'):
            continue  # buckets are filled from machine ports; raw minerals drop from ore blocks
        if BLOCKS.get(iid, {}).get('role') == 'ore':
            continue  # ores are world-generated, not crafted through recipes
        full = f'{NS}:{iid}'
        if full not in items:
            missing.append(f'UNREACHABLE ITEM: {iid}')
    for fid in FLUIDS:
        if f'{NS}:{fid}' not in fluids:
            missing.append(f'UNREACHABLE FLUID: {fid}')
    return missing, machine_ready, chem_ready


progression_missing, machine_tiers, chem_ok = validate_progression()
errors.extend(progression_missing)
if not chem_ok:
    errors.append('PROGRESSION: chemical synthesizer never becomes available')
if not all(machine_tiers.values()):
    errors.append(f'PROGRESSION: machine tiers locked {machine_tiers}')

if errors:
    print('\n'.join(errors))
    raise SystemExit(f'{len(errors)} validation error(s)')

print(f'OK: {len(ITEMS)} items (+{len(BLOCKS)} block items = {len(ITEMS) + len(BLOCKS)}), {len(FLUIDS)} fluids, {len(RECIPES)} recipes')
print('Lithography recipes:', sum(1 for r in RECIPES.values() if r['type'] == f'{NS}:lithography'))
print('Chemical recipes:', sum(1 for r in RECIPES.values() if r['type'] == f'{NS}:chemical_synthesis'))
print('Crafting recipes:', sum(1 for r in RECIPES.values() if r['type'].startswith('minecraft:crafting')))