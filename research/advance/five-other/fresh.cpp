/*
   First passage through an initially white half-plane, subject to the
   exclusion of 01010. No input or external libraries. C++17.
   Axes east, north. The ant starts at (0,0) facing north. The cell
   (0,-1) is white, as is every cell of x+y>=0. Elsewhere either colour
   is allowed on first visit. An edge to a goal height ends the test.
*/
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {
constexpr int goal[] = {0, 10, 38, 72, 126, 162, 206};
constexpr int R = 206, Q = 2 * R + 1, O = R * Q + R;
constexpr int step[] = {Q, 1, -Q, -1};
constexpr int rise[] = {1, 1, -1, -1};
unsigned char board[Q * Q]; // unassigned=0, currently white=1, black=2
char word[R + 1];
int target;
std::uint64_t nodes;

int minimum_time(int gain) {
    return gain + (gain > 6 ? 2 * ((gain - 3) / 4) : 0);
}

// No call takes more than R steps. Every visited coordinate is in [-R,R].
void visit(int t, int z, int height, int head, int last4, int peak) {
    ++nodes;
    int left = goal[target / 2] - 1 - t;
    if (left < target - height) return;
    if (height == target)
        throw std::runtime_error("short arrival " + std::string(word, word + t));
    int next = 2 * (peak / 2 + 1);
    if (minimum_time(next - height) + goal[(target - next) / 2] > left) return;

    unsigned char was = board[z];
    if (was != 2 && last4 != 5) {
        word[t] = '0';
        board[z] = 2;
        int q = (head + 1) % 4;
        int y = height + rise[q];
        visit(t + 1, z + step[q], y, q, (2 * last4) % 16, y > peak ? y : peak);
    }
    if (was == 2 || (was == 0 && height < 0)) {
        word[t] = '1';
        board[z] = 1;
        int q = (head + 3) % 4;
        int y = height + rise[q];
        visit(t + 1, z + step[q], y, q, (2 * last4 + 1) % 16, y > peak ? y : peak);
    }
    board[z] = was;
}
}

int main() {
    board[O - Q] = 1;
    std::cout << "gain minimum nodes\n";
    for (target = 2; target <= 12; target += 2) {
        nodes = 0;
        // Padding by 1111 cannot complete 01010 at a start before time 0.
        visit(0, O, 0, 0, 15, 0);
        std::cout << target << ' ' << goal[target / 2] << ' ' << nodes << '\n';
    }
    std::cout << "PASS\n";
}
