"""Compare two KiCad netlists by connectivity, ignoring net names.
usage: python3 compare.py base.net new.net"""
import sys
from netparse import load


def main(a, b):
    ca, na = load(a)
    cb, nb = load(b)
    bad = 0
    if set(ca) != set(cb):
        print('refs only in base:', sorted(set(ca) - set(cb)))
        print('refs only in new :', sorted(set(cb) - set(ca)))
        bad += 1
    for r in sorted(set(ca) & set(cb)):
        for k in ('value', 'footprint'):
            if ca[r][k] != cb[r][k]:
                print('%s %s: %r -> %r' % (r, k, ca[r][k], cb[r][k])); bad += 1
        da = ca[r].get('p:dnp', None) is not None
        db = cb[r].get('p:dnp', None) is not None
        if da != db:
            print('%s DNP %s -> %s' % (r, da, db)); bad += 1
    pa = {frozenset(map(tuple, v)): k for k, v in na.items()}
    pb = {frozenset(map(tuple, v)): k for k, v in nb.items()}
    for s in set(pa) - set(pb):
        print('net only in base:', pa[s], sorted(s)[:8]); bad += 1
    for s in set(pb) - set(pa):
        print('net only in new :', pb[s], sorted(s)[:8]); bad += 1
    ren = sum(1 for s in set(pa) & set(pb) if pa[s] != pb[s] and not pa[s].startswith('unconnected'))
    print('%d comps, %d nets in base; %d nets in new; %d named nets renamed; %d differences'
          % (len(ca), len(na), len(nb), ren, bad))
    return bad


if __name__ == '__main__':
    sys.exit(1 if main(*sys.argv[1:3]) else 0)
