package com.ae2lithography.multiblock;

import com.ae2lithography.AE2Lithography;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;

/** Every structural block used by the lithography multiblocks. */
public enum StructurePart {
    FRAME("lithography_frame", "精密花岗岩机架"),
    CLEANROOM("cleanroom_casing", "洁净室外壳"),
    LITHO_CASING("lithography_casing", "光刻机外壳"),
    OPTICAL_TABLE("optical_table", "光学平台"),
    WINDOW("observation_window", "光刻观察窗"),
    LOAD_PORT("wafer_load_port", "晶圆装载口"),
    INLET_PORT("chemical_inlet_port", "化学品注入口"),
    OUTLET_PORT("product_outlet_port", "成品输出口"),
    ENERGY_INLET_PORT("energy_inlet_port", "能量输入口"),
    REACTION_CHAMBER("reaction_chamber", "反应腔"),
    MERCURY_LAMP("mercury_lamp_module", "汞灯模块"),
    ILINE_PROJECTION("iline_projection_column", "i 线投影镜筒"),
    RETICLE_STAGE("reticle_stage", "掩模台"),
    WAFER_STAGE("wafer_stage_unit", "承片台"),
    DUV_EXCIMER("duv_excimer_module", "准分子激光模块"),
    DUV_PROJECTION("duv_projection_column", "DUV 投影镜筒"),
    EUV_SOURCE("euv_source_vessel", "EUV 光源腔"),
    EUV_COLLECTOR("euv_collector_assembly", "EUV 收集镜组件"),
    EUV_PROJECTION("euv_projection_column", "EUV 投影镜筒");

    private final String id;
    private final String zh;
    private Block cached;

    StructurePart(String id, String zh) {
        this.id = id;
        this.zh = zh;
    }

    public String id() {
        return id;
    }

    public String zh() {
        return zh;
    }

    public Block block() {
        if (cached == null) {
            cached = BuiltInRegistries.BLOCK.get(
                    ResourceLocation.fromNamespaceAndPath(AE2Lithography.MODID, id));
        }
        return cached;
    }

    public boolean isPort() {
        return this == LOAD_PORT || this == INLET_PORT || this == OUTLET_PORT || this == ENERGY_INLET_PORT;
    }
}
