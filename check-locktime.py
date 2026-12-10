"""Compile the pinned ECX IsFinalTx body with minimal types and test locktimes."""
import pathlib
import subprocess
import sys
import tempfile

revision = "c8474e0b4f2be9b470c46598a5a6a3e55a85b765"
source = subprocess.check_output(
    ["git", "-C", sys.argv[1], "show", f"{revision}:src/consensus/tx_verify.cpp"],
    text=True,
)
finality = source[source.index("bool IsFinalTx("):source.index("std::pair<int, int64_t> CalculateSequenceLocks(")]
harness = """
#include <cassert>
#include <cstdint>
#include <vector>
constexpr unsigned LOCKTIME_THRESHOLD = 500000000;
struct CTxIn {
    static constexpr uint32_t SEQUENCE_FINAL = 0xffffffff;
    uint32_t nSequence;
};
struct CTransaction {
    uint32_t nLockTime;
    std::vector<CTxIn> vin;
};
"""
vectors = """
int main() {
    constexpr int tip = 987840;
    constexpr int64_t mtp = 1796860000;
    assert(IsFinalTx({0, {{0xfffffffd}}}, tip, mtp));
    assert(!IsFinalTx({499999997, {{0xfffffffd}}}, tip, mtp));
    assert(IsFinalTx({499999998, {{0xfffffffd}}}, tip, mtp));
    assert(IsFinalTx({499999998, {{0xffffffff}}}, tip, mtp));
    assert(!IsFinalTx({499999999, {{0xfffffffd}}}, tip, mtp));
    assert(IsFinalTx({0x20000000, {{0x80000000}}}, tip, mtp));
    assert(IsFinalTx({0x20ffffff, {{0x80ffffff}}}, tip, mtp));
    assert(!IsFinalTx({tip, {{0}}}, tip, mtp));
    assert(IsFinalTx({tip, {{0}}}, tip + 1, mtp));
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = pathlib.Path(tmp)
    unit = path / "check.cpp"
    unit.write_text(harness + finality + vectors)
    subprocess.run(["clang++", "-std=c++17", str(unit), "-o", str(path / "check")], check=True)
    subprocess.run([str(path / "check")], check=True)
print("9 ECX IsFinalTx vectors passed")
