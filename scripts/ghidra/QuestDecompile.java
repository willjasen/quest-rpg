import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.ParameterImpl;
import ghidra.program.model.data.FloatDataType;
import ghidra.program.model.data.IntegerDataType;
import ghidra.program.model.data.PointerDataType;
import ghidra.program.model.data.ShortDataType;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.SourceType;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import java.io.PrintWriter;

public class QuestDecompile extends GhidraScript {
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
        FunctionIterator imports = currentProgram.getFunctionManager().getExternalFunctions();
        boolean randomImportFound = false;
        while (imports.hasNext()) {
            Function imported = imports.next();
            if (imported.getName().equals("Ordinal_593")) {
                randomImportFound = true;
                imported.setCallingConvention("__stdcall");
                imported.setReturnType(FloatDataType.dataType, SourceType.USER_DEFINED);
                imported.replaceParameters(Function.FunctionUpdateType.DYNAMIC_STORAGE_ALL_PARAMS,
                    true, SourceType.USER_DEFINED,
                    new ParameterImpl("number", new PointerDataType(), currentProgram));
            }
        }
        if (!randomImportFound) {
            throw new IllegalStateException("Expected VB random import Ordinal_593 was not identified.");
        }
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
        annotateNumericHelpers();
        String[] labels = {
            "encounter_request", "encounter_reply", "battle_render",
            "flee_report", "victory_report", "loss_report",
            "spell_eligibility", "world_render", "random_integer",
            "dexterity_ratio", "disable_battle_timers", "player_gauge_update", "turn_scheduler",
            "turn_dispatch", "gauge_setup", "attack_action_candidate",
            "battle_action_candidate_a", "battle_action_candidate_b", "character_record",
            "battle_control_setup", "ranged_attack_candidate", "enable_battle_actions",
            "melee_attack_candidate", "skill_multiplier_candidate"
        };
        long[] addresses = {
            0x4d59daL, 0x4d6a10L, 0x4d7ef0L,
            0x4dc219L, 0x4dd0deL, 0x4d928fL,
            0x489c10L, 0x4b6710L, 0x4612f0L,
            0x4805d0L, 0x4dd7b0L, 0x4d8990L, 0x4dd420L,
            0x4d8570L, 0x4d8250L, 0x4d9e20L,
            0x4db9c0L, 0x4dbda0L, 0x483bb0L,
            0x4de4c0L, 0x4db100L, 0x4d87a0L,
            0x4daa40L, 0x4dd8d0L
        };
        DecompInterface decompiler = new DecompInterface();
        decompiler.toggleCCode(true);
        decompiler.toggleSyntaxTree(false);
        if (!decompiler.openProgram(currentProgram)) {
            throw new IllegalStateException(decompiler.getLastMessage());
        }
        try (PrintWriter summary = new PrintWriter(
                Files.newBufferedWriter(output.resolve("summary.tsv"), StandardCharsets.UTF_8));
             PrintWriter callers = new PrintWriter(
                Files.newBufferedWriter(output.resolve("references.tsv"), StandardCharsets.UTF_8))) {
            summary.println("candidate\trequested_address\tfunction_entry\tcompleted\tmessage");
            callers.println("candidate\tfunction_entry\treference_from\treference_type\tcontaining_function");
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
        println("Numeric signatures are assembly-backed annotations, not recovered symbols.");
        println("VB6 shared-return epilogues may still yield incorrect pseudocode; verify against assembly.");
        println("Quest candidate decompilation saved locally to " + output);
    }
}
