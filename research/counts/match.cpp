// Optional point-for-point comparison with the production enumerator.
// verify.py and its input do not use this program or census.cpp.
#define main census_entry_not_called
#include "../census.cpp"
#undef main

struct Anchor {
    ant::Point b;
    unsigned hit, near;
};

int main(int argc, char** argv) {
    try {
        ant::check(argc == 2 || argc == 3, "usage: match path/to/anchors.csv [group]");
        const std::string group = argc == 3 ? argv[2] : "4x4";
        const int columns = ant::cols(group);
        std::ifstream in(argv[1]);
        std::string line;
        std::getline(in, line);
        ant::check(line == "bx,by,hit,near", "unexpected header");
        std::vector<Anchor> table;
        while (std::getline(in, line)) {
            std::istringstream row(line);
            Anchor a{};
            char u, v, w;
            ant::check((row >> a.b.x >> u >> a.b.y >> v >> a.hit >> w >> a.near)
                       && u == ',' && v == ',' && w == ',' && (row >> std::ws).eof(),
                       "malformed anchor row");
            ant::check(table.empty() || table.back().b < a.b, "unsorted or duplicate anchor");
            table.push_back(a);
        }
        ant::check(in.eof() && !table.empty(), "reading anchor CSV");

        ant::Catalogue catalog(256);
        long long pairs = 0;
        int shapes = 0;
        for (unsigned m = 1; m < 65536; ++m) {
            if (!ant::accept(m, group)) continue;
            const auto actual = catalog.direct(ant::Patch(m, columns));
            std::size_t j = 0;
            for (const auto& a : table) {
                if (!(a.hit & m) || !(a.near & m)) continue;
                if (j == actual.size() || !(actual[j] == a.b)) {
                    std::cerr << "mask=" << m << " index=" << j << " expected="
                              << a.b.x << ',' << a.b.y << '\n';
                    throw std::runtime_error("anchor mismatch");
                }
                ++j;
            }
            ant::check(j == actual.size(), "unexpected extra anchor");
            pairs += j;
            ++shapes;
        }
        const std::map<std::string,int> expected = {
            {"4x4",57856}, {"1x12",2040}, {"12x1",2040}, {"2x6",2832},
            {"6x2",2832}, {"3x5",83}, {"5x3",83}
        };
        ant::check(shapes == expected.at(group), "unexpected shape count");
        std::cout << "exact match " << group << ": shapes=" << shapes << " pairs=" << pairs << '\n';
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
