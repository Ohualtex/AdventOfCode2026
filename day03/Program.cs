static long CountAxisAlignedSquares(string[] grid)
{
    int rows = grid.Length;
    int cols = rows > 0 ? grid[0].Length : 0;
    long count = 0;

    for (int r = 0; r < rows - 1; r++)
    {
        string topRow = grid[r];
        for (int c = 0; c < cols - 1; c++)
        {
            if (topRow[c] != '#')
            {
                continue;
            }

            int maxSide = Math.Min(rows - 1 - r, cols - 1 - c);
            for (int d = 1; d <= maxSide; d++)
            {
                if (topRow[c + d] == '#' && grid[r + d][c] == '#' && grid[r + d][c + d] == '#')
                {
                    count++;
                }
            }
        }
    }

    return count;
}

static long SolvePart2(string[] grid)
{
    // Unlocked after solving Part 1.
    return 0;
}

string inputPath = args.Length > 0 ? args[0] : (File.Exists("in.txt") ? "in.txt" : "input.txt");
string[] grid = File.ReadAllLines(inputPath)
    .Select(line => line.Trim())
    .Where(line => line.Length > 0)
    .ToArray();

Console.WriteLine($"Part 1: {CountAxisAlignedSquares(grid)}");
Console.WriteLine($"Part 2: {SolvePart2(grid)}");
