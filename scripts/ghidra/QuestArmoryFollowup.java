// @category QuestResearch
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;

public class QuestArmoryFollowup extends GhidraScript {
    public void run() throws Exception {
        if (getScriptArgs().length != 1) {
            throw new IllegalArgumentException("Supply one new private output directory.");
        }
        if (!"2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c"
                .equalsIgnoreCase(currentProgram.getExecutableSHA256())) {
            throw new IllegalArgumentException("Wrong client for these candidate addresses.");
        }
        Path output = Path.of(getScriptArgs()[0]);
        if (Files.exists(output)) {
            throw new IllegalArgumentException("Refusing to overwrite existing output.");
        }
        Files.createDirectories(output);
        String[] names = {
            "item_info_parse", "playeritem_info_parse",
            "quantity_available", "quantity_unavailable",
            "store_control_4afab0", "store_control_4afb60"
        };
        long[] addresses = {
            0x49cba0L, 0x49c1d0L, 0x49bbb0L,
            0x49bce0L, 0x4afab0L, 0x4afb60L
        };
        StringBuilder summary = new StringBuilder("label\tentry\tcompleted\tbody_bytes\terror\n");
        StringBuilder incoming = new StringBuilder("label\tfrom\ttype\tcontaining_function\n");
        StringBuilder outgoing = new StringBuilder("label\tfrom\tto\ttype\tcallee\n");
        StringBuilder globals = new StringBuilder("label\tfrom\tto\ttype\n");
        StringBuilder indirect = new StringBuilder("label\tfrom\tinstruction\n");
        DecompInterface decompiler = new DecompInterface();
        try {
            if (!decompiler.openProgram(currentProgram)) {
                throw new IllegalStateException(decompiler.getLastMessage());
            }
            for (int i = 0; i < names.length; i++) {
                monitor.checkCancelled();
                Address entry = toAddr(addresses[i]);
                Function function = getFunctionAt(entry);
                if (function == null) {
                    summary.append(names[i]).append("\t").append(entry)
                        .append("\tfalse\t0\tNo existing function at exact entry\n");
                    continue;
                }
                if (function.getBody().getNumAddresses() > 8192) {
                    throw new IllegalStateException("Function exceeds bounded 8192-byte limit: " + entry);
                }
                DecompileResults result = decompiler.decompileFunction(function, 120, monitor);
                boolean completed = result.decompileCompleted() &&
                    result.getDecompiledFunction() != null;
                String error = result.getErrorMessage();
                summary.append(names[i]).append("\t").append(entry).append("\t")
                    .append(completed).append("\t").append(function.getBody().getNumAddresses())
                    .append("\t").append(error == null ? "" : error.replace('\n', ' ')).append("\n");
                if (completed) {
                    Files.writeString(output.resolve(names[i] + ".c"),
                        result.getDecompiledFunction().getC(), StandardCharsets.UTF_8);
                }
                ReferenceIterator references = currentProgram.getReferenceManager()
                    .getReferencesTo(entry);
                while (references.hasNext()) {
                    Reference reference = references.next();
                    Function caller = getFunctionContaining(reference.getFromAddress());
                    incoming.append(names[i]).append("\t").append(reference.getFromAddress())
                        .append("\t").append(reference.getReferenceType()).append("\t")
                        .append(caller == null ? "unknown" : caller.getEntryPoint()).append("\n");
                }
                InstructionIterator instructions = currentProgram.getListing()
                    .getInstructions(function.getBody(), true);
                while (instructions.hasNext()) {
                    Instruction instruction = instructions.next();
                    if (instruction.getFlowType().isCall() && instruction.getFlows().length == 0) {
                        indirect.append(names[i]).append("\t").append(instruction.getAddress())
                            .append("\t").append(instruction).append("\n");
                    }
                    for (Reference reference : instruction.getReferencesFrom()) {
                        Address target = reference.getToAddress();
                        if (reference.getReferenceType().isCall()) {
                            Function callee = getFunctionAt(target);
                            outgoing.append(names[i]).append("\t").append(instruction.getAddress())
                                .append("\t").append(target).append("\t")
                                .append(reference.getReferenceType()).append("\t")
                                .append(callee == null ? "unknown" : callee.getName()).append("\n");
                        }
                        if (target.isMemoryAddress() && target.getOffset() >= 0x4ef000L &&
                                target.getOffset() < 0x4f0000L) {
                            globals.append(names[i]).append("\t").append(instruction.getAddress())
                                .append("\t").append(target).append("\t")
                                .append(reference.getReferenceType()).append("\n");
                        }
                    }
                }
            }
        } finally {
            decompiler.dispose();
            Files.writeString(output.resolve("summary.tsv"), summary, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("incoming.tsv"), incoming, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("outgoing.tsv"), outgoing, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("globals.tsv"), globals, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("indirect_calls.tsv"), indirect, StandardCharsets.UTF_8);
        }
        println("Six-target read-only Armory follow-up written to " + output);
    }
}
