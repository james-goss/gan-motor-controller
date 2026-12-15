"""Rev F schematic generator (traditional style).

Usage: python3 gen.py BASE_DIR
BASE_DIR holds 026.net / 044.net exported from the original Rev F schematics
(kicad-cli sch export netlist --format kicadsexpr) and old026/ old044/ with the
original .kicad_sch and RevF.kicad_sym files (git show fea081c:...). Values, footprints, DNP flags
and symbol UUIDs come from the original design. Each bridge now has local
AGND and HS return nets. Pin 15 is passive to model its internal return.
"""
import os, re, sys, glob
from base import S, Design, REVF, G
import base, sch, symbols
from netparse import parse, find, one


def old_pins(variant, basedir):
    t = parse(open(os.path.join(basedir, 'old' + variant, 'RevF.kicad_sym')).read())
    P = {}
    for s in find(t, 'symbol'):
        if not s[1].startswith('F_'):
            continue
        d = {}
        for u in find(s, 'symbol'):
            for p in find(u, 'pin'):
                d[one(p, 'number')[1]] = (one(p, 'name')[1], p[1])
        P[s[1][2:]] = d
    return P


def write_lib(variant, P):
    if variant == '044':
        P = dict(P); P['U101_044'] = P.pop('U101')
    syms = symbols.build(P)
    path = os.path.join(REVF, variant, 'RevF.kicad_sym')
    open(path, 'w').write('(kicad_symbol_lib (version 20241209) (generator "revf-gen") (generator_version "10.0")\n' +
                          '\n'.join(syms) + '\n)\n')
    return path


def generate(variant, basedir):
    base._ctr[0] = 0 if variant == '026' else 100000
    D = Design(variant, basedir)
    S.D = D
    lib = write_lib(variant, old_pins(variant, basedir))
    sch.LOCAL_LIBS['RevF'] = lib
    sch.PROJECT = 'Rev-F-%s' % variant
    import root
    sheets, rootsheet, subs = root.build(variant)
    out = os.path.join(REVF, variant)
    keep = {s.file for s in sheets} | {'Rev-F-%s.kicad_sch' % variant}
    for f in glob.glob(os.path.join(out, '*.kicad_sch')):
        if os.path.basename(f) not in keep:
            os.remove(f)
    for s in sheets:
        s.write(os.path.join(out, s.file), subs[s.file])
    rootsheet.write(os.path.join(out, 'Rev-F-%s.kicad_sch' % variant), [('/' + rootsheet.uuid, lambda r: r)])


if __name__ == '__main__':
    for v in sys.argv[2:] or ['026', '044']:
        generate(v, sys.argv[1])
        print('wrote', v)
