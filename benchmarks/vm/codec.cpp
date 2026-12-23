// Standalone replay of encoded page bodies. No query execution or file I/O in timer.
#include "snappy.h"
#include <chrono>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
int main(int argc, char **argv) {
    if (argc != 4) return 1;
    ifstream index("/inputs/pages.txt");
    string shape, path;
    size_t pos, len, size, total = 0;
    vector<vector<char>> pages;
    vector<size_t> offsets;
    while (index >> shape >> path >> pos >> len >> size) {
        if (shape != argv[1]) continue;
        ifstream in(path, ios::binary);
        pages.emplace_back(len);
        if (!in.seekg(pos).read(pages.back().data(), len)) return 2;
        size_t expanded;
        if (!duckdb_snappy::GetUncompressedLength(pages.back().data(),len,&expanded) || expanded!=size) return 3;
        offsets.push_back(total);
        total += size;
    }
    if (!total || !index.eof()) return 4;
    vector<char> dst(total);
    for (int round=0; round<=4; ++round) {
        auto start = chrono::steady_clock::now();
        for (size_t i=0; i<pages.size(); ++i)
            if (!duckdb_snappy::RawUncompress(pages[i].data(), pages[i].size(), dst.data()+offsets[i])) return 5;
        auto ns = chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
        cerr<<argv[1]<<','<<argv[2]<<','<<argv[3]<<','<<round<<','<<pages.size()<<','<<total<<','<<ns<<'\n';
    }
    cout.write(dst.data(),total);
    return !cout;
}
