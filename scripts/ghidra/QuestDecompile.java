import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.listing.Function;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import java.io.PrintWriter;

public class QuestDecompile extends GhidraScript {
    public void run() throws Exception {
        if (getScriptArgs().length != 1) {
            throw new IllegalArgumentException("Supply one new local output directory.");
        }
        Path output = Path.of(getScriptArgs()[0]);
        if (Files.exists(output)) {
            throw new IllegalArgumentException("Output directory already exists; refusing to overwrite.");
        }
        Files.createDirectories(output);
        String[] labels = {
            "encounter_request", "encounter_reply", "battle_render",
            "flee_report", "victory_report", "loss_report",
            "spell_eligibility", "world_render"
        };
        long[] addresses = {
            0x4d59daL, 0x4d6a10L, 0x4d7ef0L,
            0x4dc219L, 0x4dd0deL, 0x4d928fL,
            0x489c10L, 0x4b6710L
        };
        DecompInterface decompiler = new DecompInterface();
        decompiler.toggleCCode(true);
        decompiler.toggleSyntaxTree(false);
        if (!decompiler.openProgram(currentProgram)) {
            throw new IllegalStateException(decompiler.getLastMessage());
        }
        try (PrintWriter summary = new PrintWriter(
                Files.newBufferedWriter(output.resolve("summary.tsv"), StandardCharsets.UTF_8))) {
            summary.println("candidate\trequested_address\tfunction_entry\tcompleted\tmessage");
            for (int i = 0; i < labels.length; i++) {
                Function function = getFunctionContaining(toAddr(addresses[i]));
                if (function == null) {
                    summary.printf("%s\t%x\tunknown\tfalse\tNo containing function identified%n",
                        labels[i], addresses[i]);
                    continue;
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
        println("Quest candidate decompilation saved locally to " + output);
    }
}
