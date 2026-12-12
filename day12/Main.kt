import java.io.File
import java.util.ArrayDeque
import java.util.PriorityQueue

private const val INF = Long.MAX_VALUE / 4

private data class RoomSpec(
    val rec: List<String>,
    val mun: List<String>,
)

private data class State(val idx: Int, val dist: Long) : Comparable<State> {
    override fun compareTo(other: State): Int = dist.compareTo(other.dist)
}

private fun parseSchematic(raw: String): Map<Char, RoomSpec> {
    val headerRe = Regex("""Room "(.+)":""")
    val lines = raw.replace("\r\n", "\n").lines()
    val rooms = LinkedHashMap<Char, RoomSpec>()

    var i = 0
    while (i < lines.size) {
        val line = lines[i].trim()
        val match = headerRe.matchEntire(line)
        if (match == null) {
            i++
            continue
        }
        val name = match.groupValues[1].single()
        i++

        val grids = mutableListOf<List<String>>()
        while (i < lines.size && grids.size < 2) {
            while (i < lines.size && lines[i].trim().isEmpty()) i++
            val grid = mutableListOf<String>()
            while (i < lines.size && lines[i].trim().isNotEmpty()) {
                val row = lines[i].trim()
                if (headerRe.matches(row)) break
                grid.add(row)
                i++
            }
            if (grid.isNotEmpty()) grids.add(grid)
        }
        require(grids.size == 2) { "Expected recursive and mundane grids for Room $name" }
        rooms[name] = RoomSpec(grids[0], grids[1])
    }
    return rooms
}

private fun mundanePortMatrix(grid: List<String>): Array<LongArray> {
    val rows = grid.size
    val cols = grid[0].length
    val nDoor = 0 to (0 until cols).single { grid[0][it] == '.' }
    val eDoor = (0 until rows).single { grid[it][cols - 1] == '.' } to (cols - 1)
    val sDoor = (rows - 1) to (0 until cols).single { grid[rows - 1][it] == '.' }
    val wDoor = (0 until rows).single { grid[it][0] == '.' } to 0
    val ports = arrayOf(nDoor, eDoor, sDoor, wDoor)

    val mat = Array(4) { LongArray(4) { INF } }
    val dr = intArrayOf(-1, 0, 1, 0)
    val dc = intArrayOf(0, 1, 0, -1)

    for (si in 0 until 4) {
        val (sr, sc) = ports[si]
        val dist = Array(rows) { LongArray(cols) { -1L } }
        val q = ArrayDeque<Int>()
        dist[sr][sc] = 0L
        q.addLast(sr * cols + sc)

        while (q.isNotEmpty()) {
            val cur = q.removeFirst()
            val r = cur / cols
            val c = cur % cols
            val d = dist[r][c] + 1L
            for (dir in 0 until 4) {
                val nr = r + dr[dir]
                val nc = c + dc[dir]
                if (nr in 0 until rows && nc in 0 until cols && grid[nr][nc] == '.' && dist[nr][nc] == -1L) {
                    dist[nr][nc] = d
                    q.addLast(nr * cols + nc)
                }
            }
        }

        for (ti in 0 until 4) {
            val (tr, tc) = ports[ti]
            if (dist[tr][tc] >= 0L) {
                mat[si][ti] = dist[tr][tc]
            }
        }
    }
    return mat
}

private fun liftPortMatrix(recGrid: List<String>, prev: Map<Char, Array<LongArray>>): Array<LongArray> {
    val rows = recGrid.size
    val cols = recGrid[0].length
    val mid = rows / 2
    val portCoords = arrayOf(
        intArrayOf(0, mid, 0),
        intArrayOf(mid, cols - 1, 1),
        intArrayOf(rows - 1, mid, 2),
        intArrayOf(mid, 0, 3),
    )
    val opp = intArrayOf(2, 3, 0, 1)
    val dr = intArrayOf(-1, 0, 1, 0)
    val dc = intArrayOf(0, 1, 0, -1)

    val mat = Array(4) { LongArray(4) { INF } }
    val totalStates = rows * cols * 4

    for (si in 0 until 4) {
        val (sr, sc, sp) = portCoords[si]
        val dist = LongArray(totalStates) { INF }
        val pq = PriorityQueue<State>()
        val startIdx = (sr * cols + sc) * 4 + sp
        dist[startIdx] = 0L
        pq.add(State(startIdx, 0L))

        while (pq.isNotEmpty()) {
            val (idx, d) = pq.poll()
            if (d > dist[idx]) continue

            val p = idx and 3
            val rc = idx ushr 2
            val r = rc / cols
            val c = rc % cols

            val roomMat = prev.getValue(recGrid[r][c])
            val base = rc shl 2
            for (q in 0 until 4) {
                val w = roomMat[p][q]
                if (w < INF) {
                    val nd = d + w
                    val ni = base + q
                    if (nd < dist[ni]) {
                        dist[ni] = nd
                        pq.add(State(ni, nd))
                    }
                }
            }

            val nr = r + dr[p]
            val nc = c + dc[p]
            if (nr in 0 until rows && nc in 0 until cols) {
                val ni = ((nr * cols + nc) shl 2) + opp[p]
                val nd = d + 1L
                if (nd < dist[ni]) {
                    dist[ni] = nd
                    pq.add(State(ni, nd))
                }
            }
        }

        for (ti in 0 until 4) {
            val (tr, tc, tp) = portCoords[ti]
            mat[si][ti] = dist[((tr * cols + tc) shl 2) + tp]
        }
    }
    return mat
}

private fun solvePart1(rooms: Map<Char, RoomSpec>, recursiveExpansions: Int = 8): Long {
    var matrices = rooms.mapValues { (_, spec) -> mundanePortMatrix(spec.mun) }
    repeat(recursiveExpansions + 1) {
        matrices = rooms.mapValues { (_, spec) -> liftPortMatrix(spec.rec, matrices) }
    }
    // W (3) -> E (1) across root room 'T'
    return matrices.getValue('T')[3][1]
}

private fun solvePart2(rooms: Map<Char, RoomSpec>): Long {
    // Unlocked after solving Part 1.
    return 0L
}

fun main(args: Array<String>) {
    val inputFile = when {
        args.isNotEmpty() -> File(args[0])
        File("in.txt").exists() -> File("in.txt")
        else -> File("input.txt")
    }
    val rooms = parseSchematic(inputFile.readText())
    println("Part 1: ${solvePart1(rooms)}")
    println("Part 2: ${solvePart2(rooms)}")
}
