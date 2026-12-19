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

public class QuestArmoryDispatch extends GhidraScript {
    private String bstr(Address address) throws Exception {
        long pointer = address.getOffset();
        if (pointer < 0x414000L || pointer >= 0x449000L) return null;
        int length = currentProgram.getMemory().getInt(address.subtract(4));
        if (length <= 0 || length > 512 || (length & 1) != 0 ||
                !currentProgram.getMemory().contains(address.add(length - 1))) return null;
        byte[] bytes = new byte[length];
        if (currentProgram.getMemory().getBytes(address, bytes) != length)
            throw new IllegalStateException("Referenced BSTR could not be read completely: " + address);
        String value = new String(bytes, StandardCharsets.UTF_16LE);
        for (int i = 0; i < value.length(); i++) {
            char character = value.charAt(i);
            if (character != '\r' && character != '\n' && character != '\t' &&
                    (character < 32 || character > 126)) return null;
        }
        return value.replace("\t", "\\t").replace("\r", "\\r").replace("\n", "\\n");
    }

    public void run() throws Exception {
        if (getScriptArgs().length != 2)
            throw new IllegalArgumentException("New private output directory and explicit bounded selector required.");
        if (!"2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c"
                .equalsIgnoreCase(currentProgram.getExecutableSHA256())) {
            throw new IllegalArgumentException("Wrong client SHA-256.");
        }
        String selector = getScriptArgs()[1];
        String[] names;
        long[] entries;
        switch (selector) {
            case "stock":
                names = new String[]{"armory_entry_4ac0f0", "store_stock_4ae6e0"};
                entries = new long[]{0x4ac0f0L, 0x4ae6e0L};
                break;
            case "core":
                names = new String[]{"store_neighbor_4b15c0", "store_neighbor_4b1c90",
                    "store_neighbor_4b1f00", "travel_bag_setup_4c0ef0",
                    "player_store_neighbor_49be80", "purchase_4b0cd0"};
                entries = new long[]{0x4b15c0L, 0x4b1c90L, 0x4b1f00L,
                    0x4c0ef0L, 0x49be80L, 0x4b0cd0L};
                break;
            case "sales":
                names = new String[]{"sell_weapon_498510", "sell_armor_497fb0", "sell_flask_498260"};
                entries = new long[]{0x498510L, 0x497fb0L, 0x498260L};
                break;
            case "sale-ui":
                names = new String[]{"equipment_ui_4863e0"};
                entries = new long[]{0x4863e0L};
                break;
            case "completion":
                names = new String[]{"update_screen_stats_4c3420", "startup_stats_4c4d20"};
                entries = new long[]{0x4c3420L, 0x4c4d20L};
                break;
            case "completion-items":
                names = new String[]{"numeric_progress_ui_486b70", "startup_ui_callback_489a30"};
                entries = new long[]{0x486b70L, 0x489a30L};
                break;
            case "edges":
                names = new String[]{"receive_caller_4e3c20", "travelbag_load_485800",
                    "backpack_load_485bb0", "offer_name_4673f0"};
                entries = new long[]{0x4e3c20L, 0x485800L, 0x485bb0L, 0x4673f0L};
                break;
            default:
                throw new IllegalArgumentException("Unknown bounded target selector: " + selector);
        }
        Path output = Path.of(getScriptArgs()[0]);
        if (Files.exists(output)) throw new IllegalArgumentException("Output already exists.");
        Files.createDirectories(output);
        StringBuilder summary = new StringBuilder("label\tentry\tcompleted\tbytes\terror\n");
        StringBuilder strings = new StringBuilder("label\tinstruction\tbstr\ttext\n");
        StringBuilder incoming = new StringBuilder("label\tfrom\ttype\tcaller\n");
        StringBuilder outgoing = new StringBuilder("label\tfrom\tto\tcallee\n");
        StringBuilder globals = new StringBuilder("label\tfrom\tto\ttype\n");
        StringBuilder slots = new StringBuilder("label\tfrom\tinstruction\n");
        DecompInterface decompiler = new DecompInterface();
        try {
            if (!decompiler.openProgram(currentProgram)) throw new IllegalStateException(decompiler.getLastMessage());
            for (int i = 0; i < entries.length; i++) {
                monitor.checkCancelled();
                Address entry = toAddr(entries[i]);
                Function function = getFunctionAt(entry);
                if (function == null) throw new IllegalStateException("No exact existing function: " + entry);
                if (function.getBody().getNumAddresses() > 8192)
                    throw new IllegalStateException("Function exceeds bounded 8192-byte limit: " + entry);
                DecompileResults result = decompiler.decompileFunction(function, 120, monitor);
                boolean completed = result.decompileCompleted() && result.getDecompiledFunction() != null;
                String error = result.getErrorMessage();
                summary.append(names[i]).append("\t").append(entry).append("\t").append(completed)
                    .append("\t").append(function.getBody().getNumAddresses()).append("\t")
                    .append(error == null ? "" : error.replace('\n', ' ')).append("\n");
                if (completed) Files.writeString(output.resolve(names[i] + ".c"),
                    result.getDecompiledFunction().getC(), StandardCharsets.UTF_8);
                ReferenceIterator refs = currentProgram.getReferenceManager().getReferencesTo(entry);
                while (refs.hasNext()) {
                    Reference ref = refs.next();
                    Function caller = getFunctionContaining(ref.getFromAddress());
                    incoming.append(names[i]).append("\t").append(ref.getFromAddress()).append("\t")
                        .append(ref.getReferenceType()).append("\t")
                        .append(caller == null ? "unknown" : caller.getEntryPoint()).append("\n");
                }
                StringBuilder assembly = new StringBuilder();
                InstructionIterator instructions = currentProgram.getListing().getInstructions(function.getBody(), true);
                while (instructions.hasNext()) {
                    Instruction instruction = instructions.next();
                    assembly.append(instruction.getAddress()).append("\t").append(instruction).append("\n");
                    if (instruction.getFlowType().isCall() && instruction.getFlows().length == 0)
                        slots.append(names[i]).append("\t").append(instruction.getAddress()).append("\t").append(instruction).append("\n");
                    for (Reference ref : instruction.getReferencesFrom()) {
                        Address target = ref.getToAddress();
                        if (ref.getReferenceType().isCall()) {
                            Function callee = getFunctionAt(target);
                            outgoing.append(names[i]).append("\t").append(instruction.getAddress()).append("\t")
                                .append(target).append("\t").append(callee == null ? "unknown" : callee.getName()).append("\n");
                        }
                        if (target.isMemoryAddress()) {
                            if (target.getOffset() >= 0x4ef000L && target.getOffset() < 0x4f0000L)
                                globals.append(names[i]).append("\t").append(instruction.getAddress()).append("\t")
                                    .append(target).append("\t").append(ref.getReferenceType()).append("\n");
                            String text = bstr(target);
                            if (text != null) strings.append(names[i]).append("\t").append(instruction.getAddress())
                                .append("\t").append(target).append("\t").append(text).append("\n");
                        }
                    }
                }
                Files.writeString(output.resolve(names[i] + ".asm"), assembly, StandardCharsets.UTF_8);
            }
        } finally {
            decompiler.dispose();
            Files.writeString(output.resolve("summary.tsv"), summary, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("strings.tsv"), strings, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("incoming.tsv"), incoming, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("outgoing.tsv"), outgoing, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("globals.tsv"), globals, StandardCharsets.UTF_8);
            Files.writeString(output.resolve("indirect_calls.tsv"), slots, StandardCharsets.UTF_8);
        }
        println("Bounded read-only Armory dispatch export: " + output);
    }
}
