// @category QuestResearch
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;

public class QuestSaleLiteralRefs extends GhidraScript {
    public void run() throws Exception {
        if (getScriptArgs().length != 1) throw new IllegalArgumentException("New private output directory required.");
        if (!"2824ab7657b14160c951695e4f22d1972f07923ce446a8795d1be87427e8fe0c"
                .equalsIgnoreCase(currentProgram.getExecutableSHA256()))
            throw new IllegalArgumentException("Wrong client SHA-256.");
        Path output = Path.of(getScriptArgs()[0]);
        if (Files.exists(output)) throw new IllegalArgumentException("Output already exists.");
        Files.createDirectories(output);
        long start = 0x414000L;
        byte[] pool = new byte[0x430000 - 0x414000];
        if (currentProgram.getMemory().getBytes(toAddr(start), pool) != pool.length)
            throw new IllegalStateException("Bounded constant pool could not be read completely.");
        StringBuilder refs = new StringBuilder("literal\tbstr\tfrom\ttype\tfunction\tbody_bytes\tinstruction\n");
        for (String literal : new String[]{"31", "31:", "36", "36:", "37", "37:"}) {
            byte[] bytes = literal.getBytes(StandardCharsets.UTF_16LE);
            int count = 0;
            for (int offset = 4; offset + bytes.length <= pool.length; offset++) {
                monitor.checkCancelled();
                if ((pool[offset - 4] & 255) != bytes.length || pool[offset - 3] != 0 ||
                        pool[offset - 2] != 0 || pool[offset - 1] != 0) continue;
                boolean same = true;
                for (int j = 0; j < bytes.length; j++)
                    if (pool[offset + j] != bytes[j]) { same = false; break; }
                if (!same) continue;
                count++;
                Address address = toAddr(start + offset);
                ReferenceIterator iterator = currentProgram.getReferenceManager().getReferencesTo(address);
                while (iterator.hasNext()) {
                    Reference ref = iterator.next();
                    Address from = ref.getFromAddress();
                    Function function = getFunctionContaining(from);
                    Instruction instruction = getInstructionAt(from);
                    refs.append(literal).append("\t").append(address).append("\t").append(from)
                        .append("\t").append(ref.getReferenceType()).append("\t")
                        .append(function == null ? "unknown" : function.getEntryPoint()).append("\t")
                        .append(function == null ? 0 : function.getBody().getNumAddresses()).append("\t")
                        .append(instruction == null ? "non-instruction reference" : instruction).append("\n");
                    if (instruction != null) {
                        StringBuilder context = new StringBuilder();
                        AddressSet range = new AddressSet(from.subtract(0x70), from.add(0x70));
                        InstructionIterator instructions = currentProgram.getListing().getInstructions(range, true);
                        while (instructions.hasNext()) {
                            Instruction next = instructions.next();
                            context.append(next.getAddress()).append("\t").append(next).append("\n");
                        }
                        Files.writeString(output.resolve(literal.replace(":", "_") + "-" + from + ".asm"),
                            context, StandardCharsets.UTF_8);
                    }
                }
            }
            println("Bounded pool literal " + literal + ": " + count + " BSTR candidates.");
        }
        Files.writeString(output.resolve("literal_refs.tsv"), refs, StandardCharsets.UTF_8);
        println("Read-only sale literal references written to " + output);
    }
}
