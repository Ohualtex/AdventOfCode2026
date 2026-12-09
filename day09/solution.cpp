#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <queue>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

// Edge bits: N=1, E=2, S=4, W=8
enum Edge : std::uint8_t {
    N = 1 << 0,
    E = 1 << 1,
    S = 1 << 2,
    W = 1 << 3,
};

struct ShapeInfo {
    char ch;
    std::uint8_t edges;
    std::uint64_t time;
};

constexpr std::array<ShapeInfo, 6> SHAPES = {{
    {'|', N | S, 2},
    {'-', W | E, 3},
    {'F', S | E, 5},
    {'7', S | W, 7},
    {'L', N | E, 11},
    {'J', N | W, 13},
}};

constexpr int shape_index(char ch) {
    for (int i = 0; i < 6; ++i) {
        if (SHAPES[i].ch == ch) return i;
    }
    return -1;
}

struct MaskTable {
    std::array<std::uint8_t, 64> forced_edges{};
    std::array<std::uint8_t, 64> allowed_edges{};
    std::array<int, 64> single_idx{};

    constexpr MaskTable() {
        for (int m = 0; m < 64; ++m) {
            single_idx[m] = (std::popcount(static_cast<unsigned>(m)) == 1)
                                ? std::countr_zero(static_cast<unsigned>(m))
                                : -1;
            if (m == 0) continue;
            std::uint8_t f = 0x0F;
            std::uint8_t a = 0x00;
            for (int i = 0; i < 6; ++i) {
                if (m & (1 << i)) {
                    f &= SHAPES[i].edges;
                    a |= SHAPES[i].edges;
                }
            }
            forced_edges[m] = f;
            allowed_edges[m] = a;
        }
    }
};

constexpr MaskTable TABLE{};

struct Dir {
    int dr;
    int dc;
    std::uint8_t my_bit;
    std::uint8_t nb_bit;
};

constexpr std::array<Dir, 4> DIRS = {{
    {-1, 0, N, S},
    {0, 1, E, W},
    {1, 0, S, N},
    {0, -1, W, E},
}};

std::vector<std::string> parse_grid(const std::string& path) {
    std::ifstream ifs(path);
    if (!ifs) {
        throw std::runtime_error("Failed to open input file: " + path);
    }
    std::vector<std::string> grid;
    std::string line;
    while (std::getline(ifs, line)) {
        while (!line.empty() && (line.back() == '\r' || line.back() == ' ' || line.back() == '\t')) {
            line.pop_back();
        }
        if (!line.empty()) {
            grid.push_back(std::move(line));
        }
    }
    return grid;
}

struct Solver {
    int rows;
    int cols;
    int total_cells;
    int total_traces = 0;
    std::vector<bool> is_wall;
    std::vector<std::uint8_t> init_domain;

    explicit Solver(const std::vector<std::string>& grid)
        : rows(static_cast<int>(grid.size())),
          cols(static_cast<int>(grid[0].size())),
          total_cells(rows * cols),
          is_wall(total_cells, false),
          init_domain(total_cells, 0) {
        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                char ch = grid[r][c];
                int id = r * cols + c;
                if (ch == '#') {
                    is_wall[id] = true;
                } else {
                    ++total_traces;
                    if (ch == '.') {
                        init_domain[id] = 0x3F;
                    } else {
                        init_domain[id] = static_cast<std::uint8_t>(1 << shape_index(ch));
                    }
                }
            }
        }
    }

    int neighbor(int id, const Dir& d) const {
        int r = id / cols + d.dr;
        int c = id % cols + d.dc;
        if (r < 0 || r >= rows || c < 0 || c >= cols) return -1;
        int nid = r * cols + c;
        return is_wall[nid] ? -1 : nid;
    }

    bool ac3(std::vector<std::uint8_t>& domain, std::queue<int>& q, std::vector<bool>& in_q) const {
        while (!q.empty()) {
            int id = q.front();
            q.pop();
            in_q[id] = false;

            if (is_wall[id]) continue;
            if (domain[id] == 0) return false;

            std::uint8_t req = 0;
            std::uint8_t ban = 0;
            for (const auto& d : DIRS) {
                int nid = neighbor(id, d);
                if (nid < 0) {
                    ban |= d.my_bit;
                } else {
                    std::uint8_t nb_dom = domain[nid];
                    if (TABLE.forced_edges[nb_dom] & d.nb_bit) {
                        req |= d.my_bit;
                    }
                    if ((TABLE.allowed_edges[nb_dom] & d.nb_bit) == 0) {
                        ban |= d.my_bit;
                    }
                }
            }

            std::uint8_t next_dom = 0;
            for (int i = 0; i < 6; ++i) {
                if ((domain[id] & (1 << i)) == 0) continue;
                std::uint8_t e = SHAPES[i].edges;
                if ((e & req) == req && (e & ban) == 0) {
                    next_dom |= static_cast<std::uint8_t>(1 << i);
                }
            }

            if (next_dom == 0) return false;
            if (next_dom != domain[id]) {
                domain[id] = next_dom;
                for (const auto& d : DIRS) {
                    int nid = neighbor(id, d);
                    if (nid >= 0 && !in_q[nid]) {
                        q.push(nid);
                        in_q[nid] = true;
                    }
                }
            }
        }
        return true;
    }

    struct DSU {
        std::vector<int> parent;
        std::vector<int> sz;

        explicit DSU(int n) : parent(n), sz(n, 1) {
            for (int i = 0; i < n; ++i) parent[i] = i;
        }

        int find(int x) {
            while (parent[x] != x) {
                parent[x] = parent[parent[x]];
                x = parent[x];
            }
            return x;
        }

        // Returns false if uniting u and v closes a cycle smaller than target_size.
        bool unite(int u, int v, int target_size) {
            int ru = find(u);
            int rv = find(v);
            if (ru == rv) {
                return sz[ru] == target_size;
            }
            if (sz[ru] < sz[rv]) std::swap(ru, rv);
            parent[rv] = ru;
            sz[ru] += sz[rv];
            return true;
        }
    };

    bool propagate_with_cycles(std::vector<std::uint8_t>& domain, std::vector<int>& initial_seeds) const {
        std::queue<int> q;
        std::vector<bool> in_q(total_cells, false);
        for (int s : initial_seeds) {
            if (!is_wall[s] && !in_q[s]) {
                q.push(s);
                in_q[s] = true;
            }
        }

        while (true) {
            if (!ac3(domain, q, in_q)) return false;

            DSU dsu(total_cells);
            for (int id = 0; id < total_cells; ++id) {
                if (is_wall[id]) continue;
                std::uint8_t f = TABLE.forced_edges[domain[id]];
                // Union East (index 1) and South (index 2) forced edges to avoid double-counting.
                for (int dir_idx : {1, 2}) {
                    if (f & DIRS[dir_idx].my_bit) {
                        int nid = neighbor(id, DIRS[dir_idx]);
                        if (nid < 0) return false;
                        if (!dsu.unite(id, nid, total_traces)) {
                            return false;
                        }
                    }
                }
            }

            // Prune any candidate at an unresolved cell that would close a premature cycle.
            bool pruned = false;
            for (int id = 0; id < total_cells; ++id) {
                if (is_wall[id] || TABLE.single_idx[domain[id]] >= 0) continue;

                std::uint8_t f = TABLE.forced_edges[domain[id]];
                std::uint8_t next_dom = 0;
                for (int i = 0; i < 6; ++i) {
                    if ((domain[id] & (1 << i)) == 0) continue;
                    std::uint8_t extra = SHAPES[i].edges & static_cast<std::uint8_t>(~f);

                    int r0 = dsu.find(id);
                    int s0 = dsu.sz[r0];
                    bool ok = true;
                    for (const auto& d : DIRS) {
                        if ((extra & d.my_bit) == 0) continue;
                        int nid = neighbor(id, d);
                        if (nid < 0) {
                            ok = false;
                            break;
                        }
                        if (dsu.find(nid) == r0 && s0 < total_traces) {
                            ok = false;
                            break;
                        }
                    }
                    if (ok && std::popcount(static_cast<unsigned>(extra)) == 2) {
                        int nbs[2];
                        int k = 0;
                        for (const auto& d : DIRS) {
                            if (extra & d.my_bit) nbs[k++] = neighbor(id, d);
                        }
                        int r1 = dsu.find(nbs[0]);
                        if (r1 == dsu.find(nbs[1]) && dsu.sz[r1] + 1 < total_traces) {
                            ok = false;
                        }
                    }
                    if (ok) {
                        next_dom |= static_cast<std::uint8_t>(1 << i);
                    }
                }

                if (next_dom == 0) return false;
                if (next_dom != domain[id]) {
                    domain[id] = next_dom;
                    pruned = true;
                    for (const auto& d : DIRS) {
                        int nid = neighbor(id, d);
                        if (nid >= 0 && !in_q[nid]) {
                            q.push(nid);
                            in_q[nid] = true;
                        }
                    }
                    if (!in_q[id]) {
                        q.push(id);
                        in_q[id] = true;
                    }
                }
            }

            if (!pruned) break;
        }
        return true;
    }

    bool search(std::vector<std::uint8_t>& domain) const {
        int best_id = -1;
        int best_cnt = 100;
        for (int id = 0; id < total_cells; ++id) {
            if (is_wall[id]) continue;
            int cnt = std::popcount(static_cast<unsigned>(domain[id]));
            if (cnt == 0) return false;
            if (cnt > 1 && cnt < best_cnt) {
                best_cnt = cnt;
                best_id = id;
                if (cnt == 2) break;
            }
        }

        if (best_id < 0) {
            // Verify single connected component of size total_traces.
            DSU dsu(total_cells);
            for (int id = 0; id < total_cells; ++id) {
                if (is_wall[id]) continue;
                int s = TABLE.single_idx[domain[id]];
                if (s < 0) return false;
                std::uint8_t e = SHAPES[s].edges;
                for (int dir_idx : {1, 2}) {
                    if (e & DIRS[dir_idx].my_bit) {
                        int nid = neighbor(id, DIRS[dir_idx]);
                        if (nid < 0) return false;
                        if (!dsu.unite(id, nid, total_traces)) return false;
                    }
                }
            }
            for (int id = 0; id < total_cells; ++id) {
                if (!is_wall[id]) {
                    return dsu.sz[dsu.find(id)] == total_traces;
                }
            }
            return true;
        }

        std::uint8_t mask = domain[best_id];
        for (int i = 0; i < 6; ++i) {
            if ((mask & (1 << i)) == 0) continue;
            auto next_dom = domain;
            next_dom[best_id] = static_cast<std::uint8_t>(1 << i);
            std::vector<int> seeds = {best_id};
            for (const auto& d : DIRS) {
                int nid = neighbor(best_id, d);
                if (nid >= 0) seeds.push_back(nid);
            }
            if (propagate_with_cycles(next_dom, seeds) && search(next_dom)) {
                domain = std::move(next_dom);
                return true;
            }
        }
        return false;
    }

    std::uint64_t score(const std::vector<std::uint8_t>& domain) const {
        std::uint64_t total = 0;
        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                int s = TABLE.single_idx[domain[r * cols + c]];
                if (s >= 0) {
                    std::uint64_t factor = 1ULL + static_cast<std::uint64_t>(r) +
                                           1000ULL * static_cast<std::uint64_t>(c);
                    total += SHAPES[s].time * factor;
                }
            }
        }
        return total;
    }

    std::uint64_t solve_part1() const {
        auto domain = init_domain;
        std::queue<int> q;
        std::vector<bool> in_q(total_cells, true);
        for (int id = 0; id < total_cells; ++id) q.push(id);
        ac3(domain, q, in_q);
        return score(domain);
    }

    std::uint64_t solve_part2() const {
        auto domain = init_domain;
        std::vector<int> seeds;
        seeds.reserve(total_cells);
        for (int id = 0; id < total_cells; ++id) {
            if (!is_wall[id]) seeds.push_back(id);
        }
        if (!propagate_with_cycles(domain, seeds) || !search(domain)) {
            throw std::runtime_error("No valid single-loop solution found for Part 2");
        }
        return score(domain);
    }
};

}  // namespace

int main(int argc, char* argv[]) {
    std::string path = argc > 1 ? argv[1] : "input.txt";
    Solver solver(parse_grid(path));

    std::cout << "Part 1: " << solver.solve_part1() << '\n';
    std::cout << "Part 2: " << solver.solve_part2() << '\n';
    return 0;
}
