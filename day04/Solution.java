import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public class Solution {
    private static boolean isValidPeriod(String barcode, int period) {
        int len = barcode.length();
        for (int offset = 0; offset < period; offset++) {
            char expected = 0;
            for (int i = offset; i < len; i += period) {
                char ch = barcode.charAt(i);
                if (ch == '?') {
                    continue;
                }
                if (expected == 0) {
                    expected = ch;
                } else if (ch != expected) {
                    return false;
                }
            }
        }
        return true;
    }

    private static int minPeriod(String barcode) {
        int len = barcode.length();
        for (int p = 1; p <= len; p++) {
            if (isValidPeriod(barcode, p)) {
                return p;
            }
        }
        return len;
    }

    private static long solvePart1(List<String> barcodes) {
        long total = 0;
        for (String barcode : barcodes) {
            total += minPeriod(barcode);
        }
        return total;
    }

    private static long solvePart2(List<String> barcodes) {
        // Unlocked after solving Part 1.
        return 0;
    }

    public static void main(String[] args) throws IOException {
        Path inputPath = args.length > 0
                ? Path.of(args[0])
                : (Files.exists(Path.of("in.txt")) ? Path.of("in.txt") : Path.of("input.txt"));

        List<String> barcodes = Files.readAllLines(inputPath).stream()
                .map(String::trim)
                .filter(line -> !line.isEmpty())
                .toList();

        System.out.println("Part 1: " + solvePart1(barcodes));
        System.out.println("Part 2: " + solvePart2(barcodes));
    }
}
