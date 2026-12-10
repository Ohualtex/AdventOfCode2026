package main

import (
	"container/heap"
	"encoding/binary"
	"fmt"
	"math/big"
	"os"
	"path/filepath"
	"slices"
	"strings"
)

const (
	bigCost        = 1_000_000_000
	maxBroadcastK  = 16
	maxPairStatesN = 200
)

type component struct {
	adj      [][]int
	next     [][4]int
	robots   []int
	shelters []int
}

func parseRegions(raw string) [][]string {
	normalized := strings.ReplaceAll(raw, "\r\n", "\n")
	blocks := strings.Split(strings.TrimSpace(normalized), "\n\n")
	var regions [][]string
	for _, block := range blocks {
		var grid []string
		for _, line := range strings.Split(block, "\n") {
			trimmed := strings.TrimSpace(line)
			if trimmed != "" {
				grid = append(grid, trimmed)
			}
		}
		if len(grid) > 0 {
			regions = append(regions, grid)
		}
	}
	return regions
}

func splitComponents(grid []string) []component {
	rows := len(grid)
	cols := len(grid[0])
	idOf := make([][]int, rows)
	for r := range rows {
		idOf[r] = make([]int, cols)
		for c := range cols {
			idOf[r][c] = -1
		}
	}

	dirs := [][2]int{{-1, 0}, {1, 0}, {0, -1}, {0, 1}}
	var comps []component

	for r := range rows {
		for c := range cols {
			if grid[r][c] == '#' || idOf[r][c] != -1 {
				continue
			}

			type pt struct{ r, c int }
			queue := []pt{{r, c}}
			idOf[r][c] = 0
			var cells []pt
			var robots []int
			var shelters []int

			for head := 0; head < len(queue); head++ {
				cur := queue[head]
				localID := len(cells)
				cells = append(cells, cur)
				switch grid[cur.r][cur.c] {
				case '@':
					robots = append(robots, localID)
				case 'S':
					shelters = append(shelters, localID)
				}

				for _, d := range dirs {
					nr, nc := cur.r+d[0], cur.c+d[1]
					if nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] != '#' && idOf[nr][nc] == -1 {
						idOf[nr][nc] = len(queue)
						queue = append(queue, pt{nr, nc})
					}
				}
			}

			if len(robots) == 0 {
				continue
			}
			if len(robots) > len(shelters) {
				panic("more robots than shelters in component")
			}

			adj := make([][]int, len(cells))
			next := make([][4]int, len(cells))
			for id, p := range cells {
				for dirIdx, d := range dirs {
					nr, nc := p.r+d[0], p.c+d[1]
					if nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] != '#' {
						nb := idOf[nr][nc]
						adj[id] = append(adj[id], nb)
						next[id][dirIdx] = nb
					} else {
						next[id][dirIdx] = id
					}
				}
			}

			comps = append(comps, component{
				adj:      adj,
				next:     next,
				robots:   robots,
				shelters: shelters,
			})
		}
	}
	return comps
}

func bfsSingle(adj [][]int, start int, targets []int) int {
	isTarget := make([]bool, len(adj))
	for _, t := range targets {
		isTarget[t] = true
	}
	dist := make([]int, len(adj))
	for i := range dist {
		dist[i] = -1
	}
	dist[start] = 0
	queue := []int{start}
	for head := 0; head < len(queue); head++ {
		u := queue[head]
		if isTarget[u] {
			return dist[u]
		}
		for _, v := range adj[u] {
			if dist[v] == -1 {
				dist[v] = dist[u] + 1
				queue = append(queue, v)
			}
		}
	}
	panic("shelter unreachable")
}

func allShelterDistances(adj [][]int, shelters []int) [][]int {
	dists := make([][]int, len(shelters))
	for si, s := range shelters {
		d := make([]int, len(adj))
		for i := range d {
			d[i] = bigCost
		}
		d[s] = 0
		queue := []int{s}
		for head := 0; head < len(queue); head++ {
			u := queue[head]
			for _, v := range adj[u] {
				if d[v] == bigCost {
					d[v] = d[u] + 1
					queue = append(queue, v)
				}
			}
		}
		dists[si] = d
	}
	return dists
}

func minMatching(positions []uint16, shelterDists [][]int) int {
	k := len(positions)
	m := len(shelterDists)
	u := make([]int, k+1)
	v := make([]int, m+1)
	p := make([]int, m+1)
	way := make([]int, m+1)
	minv := make([]int, m+1)
	used := make([]bool, m+1)

	for i := 1; i <= k; i++ {
		p[0] = i
		j0 := 0
		for j := range m + 1 {
			minv[j] = bigCost
			used[j] = false
		}
		for {
			used[j0] = true
			i0 := p[j0]
			pos := int(positions[i0-1])
			delta := bigCost
			j1 := 0
			for j := 1; j <= m; j++ {
				if !used[j] {
					cur := shelterDists[j-1][pos] - u[i0] - v[j]
					if cur < minv[j] {
						minv[j] = cur
						way[j] = j0
					}
					if minv[j] < delta {
						delta = minv[j]
						j1 = j
					}
				}
			}
			for j := range m + 1 {
				if used[j] {
					u[p[j]] += delta
					v[j] -= delta
				} else {
					minv[j] -= delta
				}
			}
			j0 = j1
			if p[j0] == 0 {
				break
			}
		}
		for {
			j1 := way[j0]
			p[j0] = p[j1]
			j0 = j1
			if j0 == 0 {
				break
			}
		}
	}

	ans := 0
	for j := 1; j <= m; j++ {
		if p[j] != 0 {
			ans += shelterDists[j-1][positions[p[j]-1]]
		}
	}
	return ans
}

type stateNode struct {
	pos []uint16
	g   int
	f   int
}

type minHeap []stateNode

func (h minHeap) Len() int           { return len(h) }
func (h minHeap) Less(i, j int) bool { return h[i].f < h[j].f || (h[i].f == h[j].f && h[i].g > h[j].g) }
func (h minHeap) Swap(i, j int)      { h[i], h[j] = h[j], h[i] }
func (h *minHeap) Push(x any)        { *h = append(*h, x.(stateNode)) }
func (h *minHeap) Pop() any {
	old := *h
	n := len(old)
	item := old[n-1]
	*h = old[:n-1]
	return item
}

func encodeState(pos []uint16, buf []byte) string {
	for i, v := range pos {
		binary.LittleEndian.PutUint16(buf[2*i:], v)
	}
	return string(buf)
}

func solveComponentPart1(comp component) int {
	if len(comp.robots) == 1 {
		return bfsSingle(comp.adj, comp.robots[0], comp.shelters)
	}

	shelterDists := allShelterDistances(comp.adj, comp.shelters)
	start := make([]uint16, len(comp.robots))
	for i, r := range comp.robots {
		start[i] = uint16(r)
	}
	slices.Sort(start)

	buf := make([]byte, 2*len(start))
	bestG := make(map[string]int)
	startKey := encodeState(start, buf)
	bestG[startKey] = 0

	h0 := minMatching(start, shelterDists)
	pq := &minHeap{{pos: start, g: 0, f: h0}}
	heap.Init(pq)

	for pq.Len() > 0 {
		cur := heap.Pop(pq).(stateNode)
		curKey := encodeState(cur.pos, buf)
		if cur.g > bestG[curKey] {
			continue
		}
		if cur.f == cur.g {
			return cur.g
		}

		for i, u := range cur.pos {
			for _, nb := range comp.adj[u] {
				nb16 := uint16(nb)
				if slices.Contains(cur.pos, nb16) {
					continue
				}
				nextPos := make([]uint16, len(cur.pos))
				copy(nextPos, cur.pos)
				nextPos[i] = nb16
				slices.Sort(nextPos)

				nextKey := encodeState(nextPos, buf)
				ng := cur.g + 1
				if prev, ok := bestG[nextKey]; ok && prev <= ng {
					continue
				}
				bestG[nextKey] = ng
				nh := minMatching(nextPos, shelterDists)
				heap.Push(pq, stateNode{pos: nextPos, g: ng, f: ng + nh})
			}
		}
	}

	panic("no solution found for component")
}

type machine struct {
	n     int
	next  [][4]int
	rev   [4][][]int
	start int
	goal  int
	dist1 []int
}

func buildMachine(comp component) machine {
	if len(comp.robots) != 1 || len(comp.shelters) != 1 {
		panic("broadcast solver expects isolated 1-robot 1-shelter components")
	}
	n := len(comp.adj)
	var rev [4][][]int
	for d := range 4 {
		rev[d] = make([][]int, n)
		for u := range n {
			rev[d][comp.next[u][d]] = append(rev[d][comp.next[u][d]], u)
		}
	}
	goal := comp.shelters[0]
	dist1 := make([]int, n)
	for i := range dist1 {
		dist1[i] = -1
	}
	dist1[goal] = 0
	queue := []int{goal}
	for head := 0; head < len(queue); head++ {
		u := queue[head]
		for d := range 4 {
			for _, p := range rev[d][u] {
				if dist1[p] == -1 {
					dist1[p] = dist1[u] + 1
					queue = append(queue, p)
				}
			}
		}
	}
	return machine{
		n:     n,
		next:  comp.next,
		rev:   rev,
		start: comp.robots[0],
		goal:  goal,
		dist1: dist1,
	}
}

type pairTable struct {
	i, j int
	nj   int
	dist []int
}

func computePairTable(i, j int, mi, mj machine) pairTable {
	ni, nj := mi.n, mj.n
	dist := make([]int, ni*nj)
	for idx := range dist {
		dist[idx] = -1
	}
	goalState := mi.goal*nj + mj.goal
	dist[goalState] = 0
	queue := []int{goalState}

	for head := 0; head < len(queue); head++ {
		cur := queue[head]
		u := cur / nj
		v := cur % nj
		nd := dist[cur] + 1
		for d := range 4 {
			for _, pu := range mi.rev[d][u] {
				base := pu * nj
				for _, pv := range mj.rev[d][v] {
					idx := base + pv
					if dist[idx] == -1 {
						dist[idx] = nd
						queue = append(queue, idx)
					}
				}
			}
		}
	}
	return pairTable{i: i, j: j, nj: nj, dist: dist}
}

type bKey [maxBroadcastK]uint16

type bNode struct {
	key bKey
	g   int
	f   int
}

type bHeap []bNode

func (h bHeap) Len() int           { return len(h) }
func (h bHeap) Less(i, j int) bool { return h[i].f < h[j].f || (h[i].f == h[j].f && h[i].g > h[j].g) }
func (h bHeap) Swap(i, j int)      { h[i], h[j] = h[j], h[i] }
func (h *bHeap) Push(x any)        { *h = append(*h, x.(bNode)) }
func (h *bHeap) Pop() any {
	old := *h
	n := len(old)
	item := old[n-1]
	*h = old[:n-1]
	return item
}

func solveRegionPart2(grid []string) int {
	comps := splitComponents(grid)
	k := len(comps)
	if k > maxBroadcastK {
		panic("too many robots for fixed state key")
	}

	machines := make([]machine, k)
	usePairs := k >= 3
	for i, c := range comps {
		machines[i] = buildMachine(c)
		if machines[i].n > maxPairStatesN {
			usePairs = false
		}
	}

	var startKey, goalKey bKey
	for i, m := range machines {
		startKey[i] = uint16(m.start)
		goalKey[i] = uint16(m.goal)
	}
	if k == 1 {
		return machines[0].dist1[machines[0].start]
	}

	var pairs []pairTable
	if usePairs {
		for i := range k {
			for j := i + 1; j < k; j++ {
				pairs = append(pairs, computePairTable(i, j, machines[i], machines[j]))
			}
		}
	}

	heuristic := func(key bKey) int {
		if len(pairs) > 0 {
			best := 0
			for _, pt := range pairs {
				d := pt.dist[int(key[pt.i])*pt.nj+int(key[pt.j])]
				if d > best {
					best = d
				}
			}
			return best
		}
		best := 0
		for i := range k {
			d := machines[i].dist1[key[i]]
			if d > best {
				best = d
			}
		}
		return best
	}

	bestG := make(map[bKey]int)
	bestG[startKey] = 0
	pq := &bHeap{{key: startKey, g: 0, f: heuristic(startKey)}}
	heap.Init(pq)

	for pq.Len() > 0 {
		cur := heap.Pop(pq).(bNode)
		if cur.g > bestG[cur.key] {
			continue
		}
		if cur.key == goalKey {
			return cur.g
		}

		for d := range 4 {
			var nextKey bKey
			for i := range k {
				nextKey[i] = uint16(machines[i].next[cur.key[i]][d])
			}
			ng := cur.g + 1
			if prev, ok := bestG[nextKey]; ok && prev <= ng {
				continue
			}
			bestG[nextKey] = ng
			nh := heuristic(nextKey)
			heap.Push(pq, bNode{key: nextKey, g: ng, f: ng + nh})
		}
	}

	panic("no broadcast solution found")
}

func solveRegionPart1(grid []string) int {
	total := 0
	for _, comp := range splitComponents(grid) {
		total += solveComponentPart1(comp)
	}
	return total
}

func multiplyRegions(regions [][]string, solver func([]string) int) string {
	product := big.NewInt(1)
	for _, region := range regions {
		steps := solver(region)
		product.Mul(product, big.NewInt(int64(steps)))
	}
	return product.String()
}

func main() {
	var inputPath string
	if len(os.Args) > 1 {
		inputPath = os.Args[1]
	} else if _, err := os.Stat("in.txt"); err == nil {
		inputPath = "in.txt"
	} else {
		inputPath = filepath.Join(".", "input.txt")
	}

	raw, err := os.ReadFile(inputPath)
	if err != nil {
		panic(err)
	}
	regions := parseRegions(string(raw))
	fmt.Printf("Part 1: %s\n", multiplyRegions(regions, solveRegionPart1))
	fmt.Printf("Part 2: %s\n", multiplyRegions(regions, solveRegionPart2))
}
