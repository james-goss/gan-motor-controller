"""Tiny s-expression reader and KiCad symbol-library helpers."""
import re, math

TOK = re.compile(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()"]+')

def parse(text):
    stack = [[]]
    for t in TOK.findall(text):
        if t == '(':
            stack.append([])
        elif t == ')':
            x = stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t)
    return stack[0]

def unq(s):
    return s[1:-1].replace('\\"', '"') if s.startswith('"') else s

def find_block(text, name):
    """Raw text of top-level (symbol "name" ...) in a .kicad_sym file."""
    m = re.search(r'\n\s*\(symbol "%s"\s' % re.escape(name), text)
    if not m:
        raise KeyError(name)
    i = m.start() + 1; depth = 0; j = i; inq = False
    while True:
        c = text[j]
        if inq:
            if c == '\\': j += 1
            elif c == '"': inq = False
        elif c == '"': inq = True
        elif c == '(': depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
        j += 1

class LibSym:
    def __init__(self, lib, name, raw):
        self.lib, self.name, self.raw = lib, name, raw
        tree = parse(raw)[0]
        self.pins = []   # dicts: unit, num, name, x, y, angle, type, hidden
        self.props = {}
        self.power = any(isinstance(e, list) and e and e[0] == 'power' for e in tree)
        for e in tree:
            if isinstance(e, list) and e and e[0] == 'property':
                self.props[unq(e[1])] = unq(e[2])
            if isinstance(e, list) and e and e[0] == 'extends':
                raise ValueError('derived symbol %s not supported' % name)
            if isinstance(e, list) and e and e[0] == 'symbol':
                unit = int(unq(e[1]).rsplit('_', 2)[1])
                for p in e:
                    if isinstance(p, list) and p and p[0] == 'pin':
                        d = {'unit': unit, 'type': p[1], 'hidden': 'hide' in p}
                        for q in p:
                            if isinstance(q, list) and q:
                                if q[0] == 'at': d['x'], d['y'], d['angle'] = float(q[1]), float(q[2]), float(q[3]) if len(q) > 3 else 0
                                if q[0] == 'name': d['name'] = unq(q[1])
                                if q[0] == 'number': d['num'] = unq(q[1])
                                if q[0] == 'hide' and len(q) > 1 and q[1] == 'yes': d['hidden'] = True
                        self.pins.append(d)

    def cache_text(self):
        """Text for the schematic lib_symbols cache: top name gets the lib prefix."""
        return self.raw.replace('(symbol "%s"' % self.name, '(symbol "%s:%s"' % (self.lib, self.name), 1)

_cache = {}
def load(lib_path, lib, name):
    key = (lib_path, name)
    if key not in _cache:
        if lib_path not in _cache:
            _cache[lib_path] = open(lib_path).read()
        _cache[key] = LibSym(lib, name, find_block(_cache[lib_path], name))
    return _cache[key]

def xform(px, py, X, Y, rot, mirror_x=False):
    """Symbol-space point (y up) to schematic (y down)."""
    if mirror_x:
        py = -py
    a = math.radians(rot)
    rx = px * math.cos(a) - py * math.sin(a)
    ry = px * math.sin(a) + py * math.cos(a)
    return (round(X + rx, 4), round(Y - ry, 4))
