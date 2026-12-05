import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

public class P2 {

    public static List<String> pattern = List.of("r", "o", "y", "g", "b", "v");

    private static Path getInputPath(String[] args) {
        if (args.length > 0) {
            return Path.of(args[0]);
        }
        return Path.of("input.txt");
    }

    private static List<String> parseInput(Path path) throws IOException {
        return Files.readAllLines(path);
    }

    private static int distanceCalc(String a, String b) {
        int startIndex = pattern.indexOf(a);
        int endIndex = pattern.indexOf(b);
        if (endIndex > startIndex) {
            return endIndex - startIndex;
        } else if (endIndex == startIndex) {
            return pattern.size();
        }
        return endIndex + (pattern.size() - startIndex);
    }

    private static Object solve(List<String> lines) {
        List<String> program = new ArrayList<>(List.of(lines.getFirst().split("")));
        List<String> rearrangedProgram = new ArrayList<>();
        program.remove(0);
        rearrangedProgram.add("r"); // start

        while (program.size() > 0) {
            int maxDistance = 0;
            int wayPointToRearrange = 0;
            String currentWaypoint = rearrangedProgram.getLast();
            for (int i = 0; i < program.size(); i++) {
                int distance = distanceCalc(currentWaypoint, program.get(i));

                if (distance > maxDistance) {
                    maxDistance = distance;
                    wayPointToRearrange = i;
                }
            }

            rearrangedProgram.add(program.get(wayPointToRearrange));
            program.remove(wayPointToRearrange);
        }

        int totalDistance = 0;
        for (int i = 1; i < rearrangedProgram.size(); i++) {
            totalDistance += distanceCalc(rearrangedProgram.get(i - 1), rearrangedProgram.get(i));
        }
        return totalDistance + 6;
    }

    public static void main(String[] args) throws IOException {
        Path path = getInputPath(args);
        List<String> lines = parseInput(path);
        Object result = solve(lines);
        System.out.println("Part 2 (%s): %s".formatted(path.getFileName(), result));
    }
}
