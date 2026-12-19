from pathlib import Path
import random
import subprocess


def test_exact_scan(tmp_path):
    rng = random.Random(1726028)
    a,b = [''.join(rng.choices('ACGT', k=500)) for _ in range(2)]
    rc = lambda s: s.translate(str.maketrans('ACGT','TGCA'))[::-1]
    words = [a[:151],rc(a[-151:]),b[5:156],a[-100:]+b[:51],a[:151],
             ('C' if a[0]=='A' else 'A')+a[1:151]]
    expected = [int(any(w in seq or rc(w) in seq for seq in (a,b))) for w in words]
    exe = tmp_path/'scan'
    source = Path(__file__).resolve().parents[1]/'analysis/cmrg_exact_scan.cpp'
    subprocess.run(['g++','-std=c++17',source,'-o',exe],check=True)
    fasta, fai = tmp_path/'ref', tmp_path/'ref.fai'
    fasta.write_text(f'>a description\n{a[:50].lower()}\n{a[50:]}\n>b\n{b}\n')
    fai.write_text('a 500\nb 500\n')
    queries = ''.join(f'{i} -1 {w}\n' for i,w in enumerate(words))
    def run():
        return subprocess.run([exe,fasta,fai],input=queries,capture_output=True,text=True)
    result = run()
    assert result.returncode == 0
    assert result.stdout == ''.join(f'{i} -1 {v}\n' for i,v in enumerate(expected))
    fai.write_text('a 500\nb 501\n')
    assert run().returncode != 0
