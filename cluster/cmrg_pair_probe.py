"""Generate FR pairs with both mates outside the shift interval."""
import hashlib
import json
from pathlib import Path
import statistics
import subprocess

def offsets(width, length):
    return range(width+151-length, -150, 5)


def main():
    lens = Path('lengths.txt').read_bytes()
    if hashlib.sha256(lens).hexdigest() != '147c2a2fdbd2a45478665d91cd756a520202c6fc282971bf6fc9793a516842f6':
        raise ValueError('pilot changed')
    sizes = []
    for line in lens.splitlines():
        length,n = map(int,line.split())
        sizes.extend([length]*n)
    grid = [sizes[(len(sizes)*q-1)//100] for q in (10,50,90)]
    print(len(sizes), grid)
    Path('insert').write_text('%.4f,%.4f' % (statistics.mean(sizes),statistics.pstdev(sizes)))
    rows = json.loads(Path('placements.json').read_text())['records']
    ref = '../setup_20261205_attempt03/reference/GCA_000001405.15_GRCh38_no_alt_analysis_set.fna'
    regions = [f"{r['chrom']}:{r['min_start0']-999}-{r['max_start0']+r['size']+1000}" for r in rows]
    tool = str(Path.home()/'miniconda3/envs/celllines/bin/samtools')
    entries = subprocess.check_output([tool,'faidx',ref,*regions],universal_newlines=True).split('>')[1:]
    if len(entries)!=len(rows):
        raise ValueError('reference')
    with open('R1.fa','w') as f, open('R2.fa','w') as g:
        for i,(r,entry) in enumerate(zip(rows,entries)):
            name,*lines = entry.splitlines()
            seq = ''.join(lines).upper()
            width = r['placements']-1
            if name!=regions[i] or len(seq)!=2000+width+r['size'] or set(seq)-set('ACGT'):
                raise ValueError(name)
            for length in grid:
                for x in offsets(width,length):
                    header = f'>{i}_{length}_{x}'
                    left = 1000+x
                    end = left+length+r['size']
                    print(header,seq[left:left+151],sep='\n',file=f)
                    print(header,seq[end-151:end].translate(str.maketrans('ACGT','TGCA'))[::-1],sep='\n',file=g)


if __name__ == '__main__':
    main()
