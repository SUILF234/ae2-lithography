package com.ae2lithography.menu;

import java.util.function.Supplier;

import org.jetbrains.annotations.Nullable;

import com.ae2lithography.block.MachineSide;
import com.ae2lithography.blockentity.ProcessMachineBlockEntity;
import com.ae2lithography.registry.ModMenus;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.DataSlot;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.IItemHandlerModifiable;
import net.neoforged.neoforge.items.SlotItemHandler;
import net.neoforged.neoforge.network.PacketDistributor;
import net.minecraft.network.protocol.game.ClientboundContainerSetDataPacket;
import com.ae2lithography.network.MachineSyncPayload;

/**
 * GUI of every process machine: manual input/output slots, upgrade slots and the
 * per-face input/output switches, in the spirit of Mekanism's side configuration.
 */
public class ProcessMachineMenu extends AbstractContainerMenu {
    public static final int MACHINE_SLOTS = ProcessMachineBlockEntity.INPUT_SLOTS + 1;
    public static final int UPGRADE_SLOTS = ProcessMachineBlockEntity.UPGRADE_SLOTS;

    public static final int DATA_PROGRESS = 0;
    public static final int DATA_TOTAL = 1;
    public static final int DATA_ENERGY = 2;
    public static final int DATA_ENERGY_MAX = 3;
    public static final int DATA_TANK_START = 4;
    public static final int DATA_TANK_CAP_START = 11;
    public static final int DATA_SIDES = 18;
    public static final int DATA_SETS = 19;
    public static final int DATA_AUTO_EJECT = 20;
    public static final int DATA_COUNT = 21;

    private static final int TANK_VIEWS = 7;

    private final BlockPos pos;
    private final Player owner;
    private final boolean clientSide;
    private final int[] mirror = new int[DATA_COUNT];
    private int syncTick = 10;

    public ProcessMachineMenu(int containerId, Inventory playerInventory, ProcessMachineBlockEntity machine) {
        this(containerId, playerInventory, machine.getBlockPos());
    }

    public ProcessMachineMenu(int containerId, Inventory playerInventory, FriendlyByteBuf buf) {
        this(containerId, playerInventory, buf.readBlockPos());
    }

    private ProcessMachineMenu(int containerId, Inventory playerInventory, BlockPos pos) {
        super(ModMenus.MACHINE.get(), containerId);
        this.pos = pos;
        this.owner = playerInventory.player;
        this.clientSide = owner.level().isClientSide;

        IItemHandler items = new LazyItemHandler(MACHINE_SLOTS, () -> {
            ProcessMachineBlockEntity be = machine();
            return be == null ? null : be.items();
        });
        IItemHandler upgrades = new LazyItemHandler(UPGRADE_SLOTS, () -> {
            ProcessMachineBlockEntity be = machine();
            return be == null ? null : be.upgrades().toItemHandler();
        });

        // 6 x 6 manual input grid
        for (int row = 0; row < 6; row++) {
            for (int col = 0; col < 6; col++) {
                addSlot(new SlotItemHandler(items, row * 6 + col, 16 + col * 20, 24 + row * 20));
            }
        }
        // finished products
        addSlot(new SlotItemHandler(items, ProcessMachineBlockEntity.OUTPUT_SLOT, 150, 34) {
            @Override
            public boolean mayPlace(ItemStack stack) {
                return false;
            }
        });
        // upgrade card slots
        for (int i = 0; i < UPGRADE_SLOTS; i++) {
            addSlot(new SlotItemHandler(upgrades, i, 150, 58 + i * 18));
        }
        // player inventory
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(playerInventory, col + row * 9 + 9, 16 + col * 18, 160 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(playerInventory, col, 16 + col * 18, 222));
        }

        for (int i = 0; i < DATA_COUNT; i++) {
            final int index = i;
            addDataSlot(new DataSlot() {
                @Override
                public int get() {
                    return clientSide ? 0 : serverValue(index);
                }

                @Override
                public void set(int value) {
                    mirror[index] = value;
                }
            });
        }
    }

    @Nullable
    public ProcessMachineBlockEntity machine() {
        return owner.level().getBlockEntity(pos) instanceof ProcessMachineBlockEntity be ? be : null;
    }

    public BlockPos machinePos() {
        return pos;
    }

    /** Reads a synced value: live on the server, mirrored on the client. */
    public int data(int index) {
        if (index < 0 || index >= DATA_COUNT) {
            return 0;
        }
        return clientSide ? mirror[index] : serverValue(index);
    }

    private int serverValue(int index) {
        ProcessMachineBlockEntity be = machine();
        if (be == null) {
            return 0;
        }
        if (index == DATA_PROGRESS) return be.progressTicks();
        if (index == DATA_TOTAL) return be.progressTotal();
        if (index == DATA_ENERGY) return be.energyStored();
        if (index == DATA_ENERGY_MAX) return be.energyCapacity();
        if (index < DATA_TANK_CAP_START) {
            int tank = index - DATA_TANK_START;
            return tankAmount(be, tank);
        }
        if (index < DATA_SIDES) {
            int tank = index - DATA_TANK_CAP_START;
            return tankCapacity(be, tank);
        }
        if (index == DATA_SIDES) return packSides(be);
        if (index == DATA_AUTO_EJECT) return be.autoEjectEnabled() ? 1 : 0;
        return be.outputSets();
    }

    private static int tankAmount(ProcessMachineBlockEntity be, int tank) {
        if (tank < 0 || tank >= TANK_VIEWS) return 0;
        return tank == TANK_VIEWS - 1 ? be.outputTank().getFluidAmount() : be.inputTank(tank).getFluidAmount();
    }

    private static int tankCapacity(ProcessMachineBlockEntity be, int tank) {
        if (tank < 0 || tank >= TANK_VIEWS) return 0;
        return tank == TANK_VIEWS - 1 ? be.outputTank().getCapacity() : be.inputTank(tank).getCapacity();
    }

    private static int packSides(ProcessMachineBlockEntity be) {
        int packed = 0;
        for (Direction dir : Direction.values()) {
            packed |= (be.sideMode(dir).id & 3) << (dir.ordinal() * 2);
        }
        return packed;
    }

    public MachineSide sideConfig(Direction dir) {
        return MachineSide.byId((data(DATA_SIDES) >> (dir.ordinal() * 2)) & 3);
    }

    @Override
    public void broadcastChanges() {
        super.broadcastChanges();
        if (clientSide || --syncTick > 0) {
            return;
        }
        syncTick = 10;
        ProcessMachineBlockEntity be = machine();
        if (be == null || !(owner instanceof ServerPlayer sp)) {
            return;
        }
        for (int i = 0; i < DATA_COUNT; i++) {
            // The vanilla data slot is a 16-bit short: clamp it so large energy/tank values
            // never wrap into a negative number. The exact values travel in MachineSyncPayload.
            int value = Math.max(Short.MIN_VALUE, Math.min(Short.MAX_VALUE, serverValue(i)));
            sp.connection.send(new ClientboundContainerSetDataPacket(containerId, i, value));
        }
        PacketDistributor.sendToPlayer(sp, MachineSyncPayload.of(be));
    }

    private boolean isUpgrade(ItemStack stack) {
        ProcessMachineBlockEntity be = machine();
        return be != null && be.upgrades().getMaxInstalled(stack.getItem()) > 0;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack original = stack.copy();
        int machineEnd = MACHINE_SLOTS + UPGRADE_SLOTS;
        if (index < machineEnd) {
            if (!moveItemStackTo(stack, machineEnd, slots.size(), true)) {
                return ItemStack.EMPTY;
            }
        } else {
            boolean moved = false;
            if (isUpgrade(stack)) {
                moved = moveItemStackTo(stack, MACHINE_SLOTS, machineEnd, false);
            }
            if (!moved) {
                // end index is exclusive: MACHINE_SLOTS - 1 silently skipped the last input slot
                moved = moveItemStackTo(stack, 0, MACHINE_SLOTS, false);
            }
            if (!moved) {
                int hotbar = slots.size() - 9;
                if (index < hotbar) {
                    moved = moveItemStackTo(stack, hotbar, slots.size(), false);
                } else {
                    moved = moveItemStackTo(stack, machineEnd, hotbar, false);
                }
            }
            if (!moved) {
                return ItemStack.EMPTY;
            }
        }
        if (stack.isEmpty()) {
            slot.setByPlayer(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        if (stack.getCount() == original.getCount()) {
            return ItemStack.EMPTY;
        }
        slot.onTake(player, stack);
        return original;
    }

    @Override
    public boolean stillValid(Player player) {
        return player.distanceToSqr(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5) <= 64.0;
    }

    /** Client-side placeholder so slots exist before the block entity is synced. */
    private static final class LazyItemHandler implements IItemHandlerModifiable {
        private final int size;
        private final Supplier<IItemHandler> source;

        private LazyItemHandler(int size, Supplier<IItemHandler> source) {
            this.size = size;
            this.source = source;
        }

        private IItemHandler delegate() {
            return source.get();
        }

        @Override
        public int getSlots() {
            return size;
        }

        @Override
        public ItemStack getStackInSlot(int slot) {
            IItemHandler handler = delegate();
            return handler == null ? ItemStack.EMPTY : handler.getStackInSlot(slot);
        }

        @Override
        public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            IItemHandler handler = delegate();
            return handler == null ? stack : handler.insertItem(slot, stack, simulate);
        }

        @Override
        public ItemStack extractItem(int slot, int amount, boolean simulate) {
            IItemHandler handler = delegate();
            return handler == null ? ItemStack.EMPTY : handler.extractItem(slot, amount, simulate);
        }

        @Override
        public int getSlotLimit(int slot) {
            IItemHandler handler = delegate();
            return handler == null ? 64 : handler.getSlotLimit(slot);
        }

        @Override
        public boolean isItemValid(int slot, ItemStack stack) {
            IItemHandler handler = delegate();
            return handler != null && handler.isItemValid(slot, stack);
        }

        @Override
        public void setStackInSlot(int slot, ItemStack stack) {
            IItemHandler handler = delegate();
            if (handler == null) {
                return;
            }
            if (handler instanceof IItemHandlerModifiable modifiable) {
                modifiable.setStackInSlot(slot, stack);
                return;
            }
            handler.extractItem(slot, Integer.MAX_VALUE, false);
            if (!stack.isEmpty()) {
                handler.insertItem(slot, stack, false);
            }
        }
    }
}
