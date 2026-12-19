// Read ID, offset and 151-mer from stdin. Report exact matches on either strand.
#include <algorithm>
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
    unordered_map<unsigned, vector<pair<string,size_t>>> index;
    vector<pair<int,int>> ids;
    vector<bool> found;
    int id, offset;
    string word;
    while (cin >> id) {
        if (!(cin >> offset >> word) || word.size()!=151 ||
            word.find_first_not_of("ACGT")!=string::npos) return 2;
        for (int strand=0; strand<2; ++strand) {
            unsigned key=0;
            for (char c: word) key=((key<<2)|code(c)) & mask;
            present[key]=true;
            index[key].emplace_back(word, ids.size());
            reverse(word.begin(),word.end());
            for (char &c: word) c="TGAC"[code(c)];
        }
        ids.emplace_back(id,offset);
        found.push_back(false);
    }
    if (!cin.eof() || ids.empty()) return 3;
    ifstream fasta(argv[1]), fai(argv[2]);
    string line, name, rest, seq;
    size_t expected=0, contigs=0, bases=0;
    auto scan = [&]() {
        if (seq.size()!=expected) return false;
        unsigned key=0;
        for (size_t i=0;i<seq.size();++i) {
            key=((key<<2)|code(seq[i])) & mask;
            if (i<150 || !present[key]) continue;
            for (const auto &entry:index.at(key))
                if (!found[entry.second] && seq.compare(i-150,151,entry.first)==0)
                    found[entry.second]=true;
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
        cout<<ids[i].first<<' '<<ids[i].second<<' '<<found[i]<<'\n';
}
