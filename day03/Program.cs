static long CountSquares(string[] grid, bool allowRotation)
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

            // Restricting first edge vector to (dr >= 0, dc > 0) counts each square once.
            int maxDr = allowRotation ? Math.Min(c, rows - 2 - r) : 0;
            for (int dr = 0; dr <= maxDr; dr++)
            {
                string rowB = grid[r + dr];
                int maxDc = Math.Min(cols - 1 - c, rows - 1 - r - dr);
                for (int dc = 1; dc <= maxDc; dc++)
                {
                    if (
                        rowB[c + dc] == '#'
                        && grid[r + dr + dc][c + dc - dr] == '#'
                        && grid[r + dc][c - dr] == '#'
                    )
                    {
                        count++;
                    }
                }
            }
        }
    }

    return count;
}

string inputPath = args.Length > 0 ? args[0] : (File.Exists("in.txt") ? "in.txt" : "input.txt");
string[] grid = File.ReadAllLines(inputPath)
    .Select(line => line.Trim())
    .Where(line => line.Length > 0)
    .ToArray();

Console.WriteLine($"Part 1: {CountSquares(grid, allowRotation: false)}");
Console.WriteLine($"Part 2: {CountSquares(grid, allowRotation: true)}");
