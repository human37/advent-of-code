import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public class P2 {
    private static Path getInputPath(String[] args) {
        if (args.length > 0) {
            return Path.of(args[0]);
        }
        return Path.of("input.txt");
    }

    private static List<String> parseInput(Path path) throws IOException {
        return Files.readAllLines(path);
    }

    private static Object solve(List<String> lines) {
        // TODO: implement part 2
        return null;
    }

    public static void main(String[] args) throws IOException {
        Path path = getInputPath(args);
        List<String> lines = parseInput(path);
        Object result = solve(lines);
        System.out.println("Part 2 (%s): %s".formatted(path.getFileName(), result));
    }
}
