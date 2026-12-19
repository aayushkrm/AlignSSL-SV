// Read ID, offset and 151-mer from stdin. Report minimum Hamming distance capped at 3 on either strand.
#include <algorithm>
#include <cstdint>
#include <cctype>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

unsigned code(char c) { return (c >> 1) & 3; } // A,C,T,G -> 0,1,2,3
int main(int argc, char **argv) {
    if (argc != 3) return 1;
    constexpr unsigned mask = (1u << 24) - 1;
    vector<bool> present(mask+1);
    struct Seed { size_t query, end; };
    unordered_map<uint64_t, vector<Seed>> index;
    vector<string> words;
    constexpr uint64_t full = (uint64_t(1)<<48)-1;
    vector<pair<int,int>> ids;
    vector<int> best;
    int id, offset;
    string word;
    while (cin >> id) {
        if (!(cin >> offset >> word) || word.size()!=151 ||
            word.find_first_not_of("ACGT")!=string::npos) return 2;
        for (int strand=0; strand<2; ++strand) {
            // At most two substitutions leave at least one disjoint seed intact.
            for (size_t end: {37, 87, 137}) {
                uint64_t key=0;
                for (size_t j=end-24;j<end;++j) key=(key<<2)|code(word[j]);
                present[key & mask]=true;
                index[key].push_back({words.size(),end});
            }
            words.push_back(word);
            reverse(word.begin(),word.end());
            for (char &c: word) c="TGAC"[code(c)];
        }
        ids.emplace_back(id,offset);
        best.push_back(3);
    }
    if (!cin.eof() || ids.empty()) return 3;
    ifstream fasta(argv[1]), fai(argv[2]);
    string line, name, rest, seq;
    size_t expected=0, contigs=0, bases=0;
    auto scan = [&]() {
        if (seq.size()!=expected) return false;
        uint64_t key=0;
        for (size_t i=0;i<seq.size();++i) {
            key=((key<<2)|code(seq[i])) & full;
            if (i<23 || !present[key & mask]) continue;
            auto it=index.find(key);
            if (it==index.end()) continue;
            for (const auto &entry:it->second) {
                int &limit=best[entry.query/2];
                if (!limit || i+1<entry.end) continue;
                size_t start=i+1-entry.end;
                if (start+151>seq.size()) continue;
                int d=0;
                for (size_t j=0;j<151 && d<limit;++j)
                    d+=seq[start+j]!=words[entry.query][j];
                if (d<limit) limit=d;
            }
        }
        bases+=seq.size();
        seq.clear();
        return true;
    };
    while (getline(fasta,line)) {
        if (line.empty()) continue;
        if (line[0]=='>') {
            if (!scan() || !(fai>>name>>expected) || !expected ||
                line.substr(1,line.find_first_of(" \t")-1)!=name) return 4;
            getline(fai,rest);
            ++contigs;
        } else {
            for (char c:line) seq+=toupper(static_cast<unsigned char>(c));
        }
    }
    if (!fasta.eof() || !contigs || !scan() || fai>>name || !fai.eof()) return 5;
    cerr<<contigs<<" contigs "<<bases<<" bases "<<ids.size()<<" queries\n";
    for (size_t i=0;i<ids.size();++i)
        cout<<ids[i].first<<' '<<ids[i].second<<' '<<best[i]<<'\n';
}
