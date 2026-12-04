import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public class P1 {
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
        List<String> map = new ArrayList<>();
        List<String> program = List.of(lines.getFirst().split(""));
        int distance = 0;
        for (String waypoint : program) {
            map.addAll(List.of("r", "o", "y", "g", "b", "v"));
            while (true) {
                distance++;
                if (map.get(distance).equals(waypoint)) {
                    break;
                }
            }
        }
        return distance;
    }

    public static void main(String[] args) throws IOException {
        Path path = getInputPath(args);
        List<String> lines = parseInput(path);
        Object result = solve(lines);
        System.out.println("Part 1 (%s): %s".formatted(path.getFileName(), result));
    }
}
