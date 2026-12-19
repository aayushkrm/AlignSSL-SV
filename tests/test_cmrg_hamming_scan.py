from pathlib import Path
import random
import subprocess


def test_scan_against_brute_force(tmp_path):
    rng = random.Random(837)
    ref = ''.join(rng.choices('ACGT', k=400))
    rc = ref.translate(str.maketrans('ACGT','TGCA'))[::-1]
    words = []
    for seq in (ref, rc):
        for offset in (0, 249, 100):
            for mutations in ([], [15], [65,115], [15,65], [15,115], [15,65,115]):
                word = list(seq[offset:offset+151])
                for i in mutations:
                    word[i] = 'C' if word[i] == 'A' else 'A'
                words.append(''.join(word))
    exe = tmp_path/'scan'
    source = Path(__file__).resolve().parents[1]/'analysis/cmrg_hamming_scan.cpp'
    subprocess.run(['g++','-std=c++17',source,'-o',exe],check=True)
    fasta, fai = tmp_path/'ref', tmp_path/'ref.fai'
    fasta.write_text('>c\n'+ref+'\n')
    fai.write_text('c 400\n')
    queries = ''.join(f'{i} -1 {w}\n' for i,w in enumerate(words))
    result = subprocess.check_output([exe,fasta,fai],input=queries,text=True)
    expected = [min(3,min(sum(a!=b for a,b in zip(w,s[j:j+151]))
                          for s in (ref,rc) for j in range(250))) for w in words]
    assert result == ''.join(f'{i} -1 {d}\n' for i,d in enumerate(expected))
