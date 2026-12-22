import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.listing.FlowOverride;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.ParameterImpl;
import ghidra.program.model.listing.ReturnParameterImpl;
import ghidra.program.model.listing.VariableStorage;
import ghidra.program.model.data.DataType;
import ghidra.program.model.data.DoubleDataType;
import ghidra.program.model.data.FloatDataType;
import ghidra.program.model.data.Float10DataType;
import ghidra.program.model.data.IntegerDataType;
import ghidra.program.model.data.LongLongDataType;
import ghidra.program.model.data.PointerDataType;
import ghidra.program.model.data.ShortDataType;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.RefType;
import ghidra.program.model.symbol.SourceType;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import java.io.PrintWriter;

public class QuestDecompile extends GhidraScript {
    private void writeMainMethodSlots(Path output) throws Exception {
        long info = 0x40b20cL;
        long object = Integer.toUnsignedLong(currentProgram.getMemory().getInt(toAddr(info + 0x18)));
        int count = currentProgram.getMemory().getInt(toAddr(object + 0x1c));
        long names = Integer.toUnsignedLong(currentProgram.getMemory().getInt(toAddr(object + 0x20)));
        long descriptor = Integer.toUnsignedLong(currentProgram.getMemory().getInt(toAddr(info + 0x0c)));
        long prototypes = Integer.toUnsignedLong(
            currentProgram.getMemory().getInt(toAddr(descriptor + 0x18)));
        if (prototypes != 0x4491a8L) {
            throw new IllegalStateException("Expected public prototype table was not identified.");
        }
        if (count != 212 || names != 0x4142ecL) {
            throw new IllegalStateException("Expected frmMain metadata was not identified.");
        }
        int privateBase = 0;
        for (int i = 0; i < count; i++) {
            if (currentProgram.getMemory().getInt(toAddr(names + i * 4L)) == 0) continue;
            long prototype = Integer.toUnsignedLong(
                currentProgram.getMemory().getInt(toAddr(prototypes + i * 4L)));
            if (prototype != 0) {
                int slot = Short.toUnsignedInt(
                    currentProgram.getMemory().getShort(toAddr(prototype + 2))) & ~1;
                privateBase = Math.max(privateBase, slot + 4);
            }
        }
        if (privateBase != 0x7e8) {
            throw new IllegalStateException("Unexpected private-method vtable base.");
        }
        int[] anchorSlots = {0x934, 0x938, 0xa60, 0xa64};
        long[] anchorTargets = {0x4b6fb0L, 0x4b7480L, 0x4cbec0L, 0x4cbf40L};
        boolean[] anchors = new boolean[anchorSlots.length];
        int privateIndex = 0;
        try (PrintWriter slots = new PrintWriter(
                Files.newBufferedWriter(output.resolve("main_method_slots.tsv"), StandardCharsets.UTF_8))) {
            slots.println("procedure_index\tvisibility\tname\tvtable_offset\tthunk\tnative_entry");
            for (int i = 0; i < count; i++) {
                long nameAddress = Integer.toUnsignedLong(
                    currentProgram.getMemory().getInt(toAddr(names + i * 4L)));
                boolean publicMethod = nameAddress != 0;
                StringBuilder name = new StringBuilder();
                if (publicMethod) {
                    for (int j = 0; j < 128; j++) {
                        int character = Byte.toUnsignedInt(
                            currentProgram.getMemory().getByte(toAddr(nameAddress + j)));
                        if (character == 0) break;
                        if (character < 32 || character > 126 || j == 127) {
                            throw new IllegalStateException("Invalid public method name.");
                        }
                        name.append((char)character);
                    }
                }
                int slot;
                if (publicMethod) {
                    long prototype = Integer.toUnsignedLong(
                        currentProgram.getMemory().getInt(toAddr(prototypes + i * 4L)));
                    if (prototype == 0) throw new IllegalStateException("Missing public prototype.");
                    slot = Short.toUnsignedInt(
                        currentProgram.getMemory().getShort(toAddr(prototype + 2))) & ~1;
                } else {
                    slot = privateBase + privateIndex++ * 4;
                }
                long thunk = 0x41311aL + i * 13L;
                // The first procedure does not fit the remaining fixed-stride thunks.
                if (i == 0) {
                    slots.printf("%d\tpublic\t%s\t%x\t\tunresolved_first_stub%n", i, name, slot);
                    continue;
                }
                if (currentProgram.getMemory().getInt(toAddr(thunk)) != 0x04246c81 ||
                        currentProgram.getMemory().getByte(toAddr(thunk + 8)) != (byte)0xe9) {
                    throw new IllegalStateException("Unexpected native method thunk.");
                }
                long target = thunk + 13 + currentProgram.getMemory().getInt(toAddr(thunk + 9));
                for (int j = 0; j < anchorSlots.length; j++) {
                    if (slot == anchorSlots[j]) {
                        if (target != anchorTargets[j]) {
                            throw new IllegalStateException("World-method slot cross-check failed.");
                        }
                        anchors[j] = true;
                    }
                }
                slots.printf("%d\t%s\t%s\t%x\t%x\t%x%n",
                    i, publicMethod ? "public" : "private", name, slot, thunk, target);
            }
        }
        for (boolean anchor : anchors) {
            if (!anchor) throw new IllegalStateException("Missing world-method slot anchor.");
        }
    }
    private void annotateSharedReturn(long entry, long push, long sharedReturn,
            long continuation, long end) throws Exception {
        Function function = getFunctionAt(toAddr(entry));
        Instruction instruction = getInstructionAt(toAddr(sharedReturn));
        if (function == null || instruction == null ||
                !"RET".equalsIgnoreCase(instruction.getMnemonicString()) ||
                currentProgram.getMemory().getByte(toAddr(push)) != (byte)0x68 ||
                Integer.toUnsignedLong(currentProgram.getMemory().getInt(toAddr(push + 1))) != continuation) {
            throw new IllegalStateException("Expected numeric continuation was not identified.");
        }
        instruction.setFlowOverride(FlowOverride.BRANCH);
        currentProgram.getReferenceManager().addMemoryReference(instruction.getAddress(),
            toAddr(continuation), RefType.UNCONDITIONAL_JUMP, SourceType.USER_DEFINED, -1);
        if (getInstructionAt(toAddr(continuation)) == null && !disassemble(toAddr(continuation))) {
            throw new IllegalStateException("Numeric return epilogue could not be disassembled.");
        }
        AddressSet body = new AddressSet(function.getBody());
        body.addRange(toAddr(continuation), toAddr(end));
        function.setBody(body);
    }

    private void annotateX87Conversion(Function function) throws Exception {
        String name = function.getName();
        boolean integer = name.equals("__vbaFpI4") || name.equals("__vbaR8IntI4");
        boolean currency = name.equals("__vbaFpCy");
        DataType result = name.equals("__vbaFPInt") ? Float10DataType.dataType :
            integer ? IntegerDataType.dataType :
            currency ? LongLongDataType.dataType : ShortDataType.dataType;
        String register = name.equals("__vbaFPInt") ? "ST0" :
            integer ? "EAX" : "AX";
        ReturnParameterImpl returned = currency ?
            new ReturnParameterImpl(result, new VariableStorage(currentProgram,
                currentProgram.getRegister("EDX"), currentProgram.getRegister("EAX")), currentProgram) :
            new ReturnParameterImpl(result, currentProgram.getRegister(register), currentProgram);
        function.updateFunction("__cdecl",
            returned,
            Function.FunctionUpdateType.CUSTOM_STORAGE, true, SourceType.USER_DEFINED,
            new ParameterImpl("number", Float10DataType.dataType,
                currentProgram.getRegister("ST0"), currentProgram));
    }

    private void annotateDivision(long entry, DataType denominator) throws Exception {
        Function function = getFunctionAt(toAddr(entry));
        if (function != null && function.isThunk()) {
            function = function.getThunkedFunction(true);
        }
        if (function == null) {
            throw new IllegalStateException("Expected compatibility-division thunk target was not identified.");
        }
        function.updateFunction("__stdcall",
            new ReturnParameterImpl(Float10DataType.dataType,
                currentProgram.getRegister("ST0"), currentProgram),
            Function.FunctionUpdateType.CUSTOM_STORAGE, true, SourceType.USER_DEFINED,
            new ParameterImpl("numerator", Float10DataType.dataType,
                currentProgram.getRegister("ST0"), currentProgram),
            new ParameterImpl("denominator", denominator, 4, currentProgram));
    }

    private void annotateNumericHelpers() throws Exception {
        Function random = getFunctionAt(toAddr(0x4612f0L));
        if (random == null) {
            throw new IllegalStateException("Expected random helper was not identified.");
        }
        random.setCallingConvention("__stdcall");
        random.setReturnType(IntegerDataType.dataType, SourceType.USER_DEFINED);
        random.replaceParameters(Function.FunctionUpdateType.DYNAMIC_STORAGE_ALL_PARAMS,
            true, SourceType.USER_DEFINED,
            new ParameterImpl("minimum", IntegerDataType.dataType, currentProgram),
            new ParameterImpl("maximum", IntegerDataType.dataType, currentProgram));
        Function ratio = getFunctionAt(toAddr(0x4805d0L));
        if (ratio == null) {
            throw new IllegalStateException("Expected dexterity-ratio candidate was not identified.");
        }
        ratio.setCallingConvention("__stdcall");
        ratio.setReturnType(FloatDataType.dataType, SourceType.USER_DEFINED);
        ratio.replaceParameters(Function.FunctionUpdateType.DYNAMIC_STORAGE_ALL_PARAMS,
            true, SourceType.USER_DEFINED,
            new ParameterImpl("dexterity_override", new PointerDataType(IntegerDataType.dataType), currentProgram),
            new ParameterImpl("player_level_override", new PointerDataType(ShortDataType.dataType), currentProgram));
        Function experience = getFunctionAt(toAddr(0x45e320L));
        if (experience == null) {
            throw new IllegalStateException("Expected experience-threshold helper was not identified.");
        }
        experience.updateFunction("__stdcall",
            new ReturnParameterImpl(Float10DataType.dataType,
                currentProgram.getRegister("ST0"), currentProgram),
            Function.FunctionUpdateType.CUSTOM_STORAGE, true, SourceType.USER_DEFINED,
            new ParameterImpl("level_override", new PointerDataType(ShortDataType.dataType), 4, currentProgram));
        FunctionIterator imports = currentProgram.getFunctionManager().getExternalFunctions();
        boolean randomImportFound = false;
        boolean powerImportFound = false;
        int conversionsFound = 0;
        while (imports.hasNext()) {
            Function imported = imports.next();
            ghidra.program.model.symbol.ExternalLocation externalLocation =
                currentProgram.getExternalManager().getExternalLocation(imported.getSymbol());
            if (imported.getName().equals("Ordinal_593") ||
                    externalLocation != null &&
                    "Ordinal_593".equals(externalLocation.getOriginalImportedName())) {
                randomImportFound = true;
                imported.setCallingConvention("__stdcall");
                imported.setReturnType(FloatDataType.dataType, SourceType.USER_DEFINED);
                imported.replaceParameters(Function.FunctionUpdateType.DYNAMIC_STORAGE_ALL_PARAMS,
                    true, SourceType.USER_DEFINED,
                    new ParameterImpl("number", new PointerDataType(), currentProgram));
            } else if (imported.getName().equals("__vbaPowerR8")) {
                powerImportFound = true;
                imported.setCallingConvention("__stdcall");
                imported.setReturnType(DoubleDataType.dataType, SourceType.USER_DEFINED);
                imported.replaceParameters(Function.FunctionUpdateType.DYNAMIC_STORAGE_ALL_PARAMS,
                    true, SourceType.USER_DEFINED,
                    new ParameterImpl("base", DoubleDataType.dataType, currentProgram),
                    new ParameterImpl("exponent", DoubleDataType.dataType, currentProgram));
            } else if (imported.getName().equals("__vbaFPInt") ||
                    imported.getName().equals("__vbaFpI4") ||
                    imported.getName().equals("__vbaFpI2") ||
                    imported.getName().equals("__vbaR8IntI2") ||
                    imported.getName().equals("__vbaR8IntI4") ||
                    imported.getName().equals("__vbaFpCy")) {
                annotateX87Conversion(imported);
                conversionsFound++;
            }
        }
        if (!randomImportFound || !powerImportFound || conversionsFound != 6) {
            throw new IllegalStateException("Expected VB random, power and x87 conversion imports were not identified.");
        }
        annotateDivision(0x404c24L, DoubleDataType.dataType);
        annotateDivision(0x404c1eL, IntegerDataType.dataType);
        annotateSharedReturn(0x4612f0L, 0x461362L, 0x461373L, 0x461374L, 0x461389L);
        annotateSharedReturn(0x4805d0L, 0x48074cL, 0x480767L, 0x480768L, 0x48077dL);
    }

    public void run() throws Exception {
        if (getScriptArgs().length != 1) {
            throw new IllegalArgumentException("Supply one new local output directory.");
        }
        if (!"2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c"
                .equalsIgnoreCase(currentProgram.getExecutableSHA256())) {
            throw new IllegalArgumentException("Candidate addresses require the documented Beta 4.4.1 client.");
        }
        Path output = Path.of(getScriptArgs()[0]);
        if (Files.exists(output)) {
            throw new IllegalArgumentException("Output directory already exists; refusing to overwrite.");
        }
        Files.createDirectories(output);
        writeMainMethodSlots(output);
        annotateNumericHelpers();
        String[] labels = {
            "encounter_request", "encounter_reply", "battle_render",
            "flee_report", "victory_report", "loss_report",
            "spell_eligibility", "world_render", "random_integer",
            "dexterity_ratio", "disable_battle_timers", "player_gauge_update", "turn_scheduler",
            "turn_dispatch", "gauge_setup", "attack_action_candidate",
            "battle_action_candidate_a", "battle_action_candidate_b", "character_record",
            "allocation_control_setup", "ranged_attack_candidate", "enable_battle_actions",
            "melee_attack_candidate", "skill_multiplier_candidate",
            "equipment_attack_aggregate", "equipment_defense_aggregate",
            "intelligence_ratio_candidate", "skill_progress_candidate",
            "skill_names", "skill_threshold", "skill_increase_candidate",
            "enemy_gauge_update", "battle_message_update", "sleep_thunk",
            "timing_writer_a", "timing_writer_b", "experience_threshold",
            "post_victory_controls", "position_x_setter", "position_y_setter",
            "allocation_increase", "allocation_decrease", "allocation_apply",
            "battle_ui_cleanup", "allocation_display",
            "location_transition_candidate", "outbound_report_candidate",
            "battle_exit_restore", "alternate_allocation_erase",
            "battle_exit_choice_candidate", "world_position_update",
            "world_tile_triggers", "world_movement_probe",
            "world_blocked_tile", "world_encounter_tile", "world_map_setup",
            "world_location_state_candidate", "world_location_exit", "world_form_activate",
            "movement_key_state",
            "armory_service", "mining_service", "witch_service", "clan_log_service",
            "mining_entry", "mining_panel", "witch_change_success",
            "witch_available_sprites", "store_stock", "witch_exit", "witch_change_request",
            "world_skill_menu_cycle", "world_actor_overlay_candidate",
            "chest_control_setup", "chest_equip_event", "chest_put_event",
            "chest_equip_helper", "chest_take_event", "chest_list_event_a", "chest_list_event_b",
            "equipment_aggregate_caller", "character_stat_refresh_candidate",
            "equipment_name_consumer", "equipment_action_caller_a",
            "equipment_action_caller_b", "equipment_action_caller_c",
            "pending_flag_writer_candidate_a", "pending_flag_writer_candidate_b",
            "pending_flag_writer_candidate_c", "pending_flag_writer_candidate_d",
            "pending_flag_writer_candidate_e", "unequip_action_caller_a",
            "unequip_action_caller_b", "unequip_action_caller_c",
            "unequip_action_caller_d", "unequip_action_caller_e",
            "main_form_event_slot_10", "main_form_event_slot_12",
            "main_form_event_slot_11", "main_form_event_slot_17",
            "main_form_event_slot_9", "main_form_event_slot_7",
            "main_form_event_slot_8",
            "status_counter_reset", "status_counter_record_writer"
        };
        long[] addresses = {
            0x4d59daL, 0x4d6a10L, 0x4d7ef0L,
            0x4dc219L, 0x4dd0deL, 0x4d928fL,
            0x489c10L, 0x4b6710L, 0x4612f0L,
            0x4805d0L, 0x4dd7b0L, 0x4d8990L, 0x4dd420L,
            0x4d8570L, 0x4d8250L, 0x4d9e20L,
            0x4db9c0L, 0x4dbda0L, 0x483bb0L,
            0x4de4c0L, 0x4db100L, 0x4d87a0L,
            0x4daa40L, 0x4dd8d0L,
            0x480380L, 0x480360L, 0x4803c0L, 0x487080L,
            0x486ec0L, 0x487050L, 0x487bb0L,
            0x4d88c0L, 0x4d9d20L, 0x416e20L,
            0x455b20L, 0x4e7920L, 0x45e320L,
            0x4de6a0L, 0x486b10L, 0x486b40L,
            0x4cdd00L, 0x4cde60L, 0x4cdfc0L,
            0x4de880L, 0x4df4f0L, 0x467e70L, 0x478fa0L,
            0x4dc4c0L, 0x4e63b0L, 0x4cd180L,
            0x4b6dc0L, 0x4b7480L, 0x4b6fb0L, 0x4cbec0L, 0x4cbf40L, 0x4b4270L,
            0x4c1740L, 0x4b31e0L, 0x4b1f00L, 0x467e30L,
            0x4ac0f0L, 0x4ac560L, 0x4ac570L, 0x4ae2a0L,
            0x4e5110L, 0x49b2c0L, 0x4ad890L, 0x4adae0L, 0x4ae6e0L, 0x4ad660L,
            0x49b920L, 0x49aa00L, 0x4c11a0L,
            0x486770L, 0x495260L, 0x495410L, 0x45f180L, 0x495590L, 0x4b9bd0L, 0x4b9c40L,
            0x4959b0L, 0x4527a0L, 0x45f690L,
            0x495010L, 0x4bd4c0L, 0x4ccaa0L,
            0x46c3c0L, 0x49a6d0L, 0x4ecbb0L, 0x4ecf70L, 0x460290L,
            0x4b8450L, 0x4b8610L, 0x4b8e50L, 0x4b9770L, 0x4bac20L,
            0x4b1f00L, 0x4b2630L, 0x4b2720L, 0x4b27b0L, 0x4b3fb0L, 0x4b40a0L, 0x4b4110L,
            0x4d75c6L, 0x4da597L
        };
        // These assembly-confirmed compact routines have no analyzed function boundaries.
        for (long entry : new long[]{0x4cbec0L, 0x4cbf40L, 0x4ac560L}) {
            if (entry == 0x4ac560L &&
                    (currentProgram.getMemory().getByte(toAddr(entry)) != (byte)0xe8 ||
                    entry + 5 + currentProgram.getMemory().getInt(toAddr(entry + 1)) != 0x4e5110L)) {
                throw new IllegalStateException("Expected mining-module call was not identified.");
            }
            if (getFunctionAt(toAddr(entry)) == null) {
                if (getInstructionAt(toAddr(entry)) == null && !disassemble(toAddr(entry))) {
                    throw new IllegalStateException("Could not disassemble native entry " + entry);
                }
                if (createFunction(toAddr(entry), null) == null) {
                    throw new IllegalStateException("Could not define native entry " + entry);
                }
            }
        }
        DecompInterface decompiler = new DecompInterface();
        decompiler.toggleCCode(true);
        decompiler.toggleSyntaxTree(false);
        if (!decompiler.openProgram(currentProgram)) {
            throw new IllegalStateException(decompiler.getLastMessage());
        }
        try (PrintWriter summary = new PrintWriter(
                Files.newBufferedWriter(output.resolve("summary.tsv"), StandardCharsets.UTF_8));
             PrintWriter callers = new PrintWriter(
                Files.newBufferedWriter(output.resolve("references.tsv"), StandardCharsets.UTF_8));
             PrintWriter globals = new PrintWriter(
                Files.newBufferedWriter(output.resolve("global_references.tsv"), StandardCharsets.UTF_8))) {
            summary.println("candidate\trequested_address\tfunction_entry\tcompleted\tmessage");
            callers.println("candidate\tfunction_entry\treference_from\treference_type\tcontaining_function");
            globals.println("global_address\treference_from\treference_type\tcontaining_function");
            for (long global : new long[] {
                    0x4ef0b8L, 0x4ef861L, 0x4ef834L, 0x4ef418L,
                    0x4ef83cL, 0x4ef836L, 0x4ef838L, 0x4ef130L,
                    0x4ef420L, 0x4ef830L, 0x4ef7bcL, 0x4ef840L,
                    0x4ef0b0L, 0x4ef124L, 0x4ef128L, 0x4ef430L, 0x4ef434L, 0x4ef854L,
                    0x4ef848L, 0x4ef31cL, 0x4ef31eL, 0x4ef320L, 0x4ef322L,
                    0x4ef318L, 0x4ef43cL, 0x4ef440L, 0x4ef452L, 0x4ef458L,
                    0x4ef460L, 0x4ef464L, 0x4ef476L, 0x4ef47cL, 0x4ef484L,
                    0x4ef488L, 0x4ef49aL, 0x4ef4a0L, 0x4ef0a2L,
                    0x4ef7b7L, 0x4ef0e8L, 0x4ef0fcL, 0x4ef25cL, 0x4ef264L, 0x4ef268L,
                    0x415f74L, 0x41fa5cL, 0x42c384L, 0x41d864L, 0x41d8e4L,
                    0x42ba78L, 0x41e3c0L, 0x42a3f0L, 0x4ef870L, 0x4ef6f6L}) {
                for (Reference reference : getReferencesTo(toAddr(global))) {
                    Function caller = getFunctionContaining(reference.getFromAddress());
                    globals.printf("%x\t%s\t%s\t%s%n", global, reference.getFromAddress(),
                        reference.getReferenceType(), caller == null ? "unknown" : caller.getEntryPoint());
                }
            }
            for (int i = 0; i < labels.length; i++) {
                Function function = getFunctionContaining(toAddr(addresses[i]));
                if (function == null) {
                    summary.printf("%s\t%x\tunknown\tfalse\tNo containing function identified%n",
                        labels[i], addresses[i]);
                    continue;
                }
                for (Reference reference : getReferencesTo(function.getEntryPoint())) {
                    Function caller = getFunctionContaining(reference.getFromAddress());
                    callers.printf("%s\t%s\t%s\t%s\t%s%n", labels[i], function.getEntryPoint(),
                        reference.getFromAddress(), reference.getReferenceType(),
                        caller == null ? "unknown" : caller.getEntryPoint());
                }
                DecompileResults result = decompiler.decompileFunction(function, 60, monitor);
                summary.printf("%s\t%x\t%s\t%s\t%s%n", labels[i], addresses[i],
                    function.getEntryPoint(), result.decompileCompleted(),
                    result.getErrorMessage().replace('\n', ' '));
                if (result.decompileCompleted()) {
                    Files.writeString(output.resolve(labels[i] + ".c"),
                        result.getDecompiledFunction().getC(), StandardCharsets.UTF_8);
                }
            }
        } finally {
            decompiler.dispose();
        }
        println("Numeric signatures and two shared-return flows are assembly-backed analysis annotations.");
        println("Other VB6 return paths and arithmetic remain unreliable; verify against assembly.");
        println("Quest candidate decompilation saved locally to " + output);
    }
}
