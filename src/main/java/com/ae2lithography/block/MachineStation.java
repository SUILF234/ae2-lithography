package com.ae2lithography.block;

/**
 * One bench of the wafer line. Every lithography recipe names exactly one
 * station, and a machine only ever runs the recipes that belong to its own
 * station, so the flow is spread over dedicated machines instead of a single
 * do-everything box.
 */
public enum MachineStation {
    /** Pattern transfer inside the big lithography machines (I-LINE / DUV / EUV). */
    LITHO("litho"),
    CRYSTAL_GROWER("crystal_grower"),
    CMP_POLISHER("cmp_polisher"),
    DIFFUSION_FURNACE("diffusion_furnace"),
    SPIN_COATER("spin_coater"),
    PLASMA_ETCHER("plasma_etcher"),
    ION_IMPLANTER("ion_implanter"),
    PLATING_BATH("plating_bath"),
    METROLOGY_STATION("metrology_station"),
    PCB_LINE("pcb_line"),
    BOARD_ASSEMBLER("board_assembler"),
    BOARD_LAMINATOR("board_laminator"),
    BOARD_SEALER("board_sealer"),
    ASSEMBLY_BENCH("assembly_bench");

    private final String id;

    MachineStation(String id) {
        this.id = id;
    }

    /** Recipe field and lang key; identical to the block id of the bench. */
    public String id() {
        return id;
    }

    public boolean matches(String station) {
        return id.equals(station);
    }

    public static MachineStation byId(String id) {
        for (MachineStation station : values()) {
            if (station.id.equals(id)) {
                return station;
            }
        }
        return LITHO;
    }
}
