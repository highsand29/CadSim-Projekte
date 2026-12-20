"""Schaltplan mit Linien: feste Platzierung + Leitungsrouter fuer KiCad (baut auf kisch.py auf).

- Versorgungsnetze (Liste POWER) erhalten an jedem Pin ein Spannungs- bzw. Massesymbol.
- Netze, die auf mehreren Blaettern vorkommen, erhalten globale Labels an den Pins.
- Alle anderen Netze werden als Leitungen gezogen (A*-Suche auf dem 2,54-mm-Raster, Bauteile und Texte als
  Hindernisse, Kreuzungen nur rechtwinklig, Abzweige mit Verbindungspunkt). Gelingt ein Netz nicht, bekommt es
  lokale Labels (wird gemeldet).
- verify() vergleicht die von KiCad exportierte Netzliste mit der vorgesehenen Netzliste.
"""
import heapq, json, math, os, re, subprocess
from kisch import Sym, Part, Sheet, G, uid, q, tw, snap

E127 = "(effects (font (size 1.27 1.27)))"


def rot(x, y, a):
    a = a % 360
    return {0: (x, y), 90: (-y, x), 180: (-x, -y), 270: (y, -x)}[a]


DIRANG = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}   # Bildschirm-Richtung -> Winkel (y nach unten)


# ---------------------------------------------------------------- Spannungs-/Massesymbole
def lib_power(net):
    st = "(stroke (width 0.254) (type default)) (fill (type none))"
    if net == "GND":
        g = (f"(polyline (pts (xy 0 0) (xy 0 -1.27)) {st}) (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) {st}) "
             f"(polyline (pts (xy -0.762 -1.778) (xy 0.762 -1.778)) {st}) (polyline (pts (xy -0.254 -2.286) (xy 0.254 -2.286)) {st})")
    else:
        g = (f"(polyline (pts (xy 0 0) (xy 0 1.27)) {st}) (polyline (pts (xy -1.016 1.27) (xy 1.016 1.27)) {st}) "
             f"(polyline (pts (xy -0.762 1.27) (xy 0 2.032) (xy 0.762 1.27)) {st})")
    return (f'(symbol "dd:PWR_{net}" (power) (pin_numbers hide) (pin_names (offset 0) hide) (in_bom no) (on_board no) '
            f'(property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) hide)) '
            f'(property "Value" {q(net)} (at 0 3.556 0) {E127}) '
            f'(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) '
            f'(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) '
            f'(symbol "PWR_{net}_0_1" {g}) '
            f'(symbol "PWR_{net}_1_1" (pin power_in line (at 0 0 90) (length 0) hide (name {q(net)} {E127}) (number "1" {E127}))))')


# ---------------------------------------------------------------- Geometrie der platzierten Bauteile
class Placed:
    def __init__(self, part, x, y, r=0):
        self.p, self.x, self.y, self.r = part, snap(x), snap(y), r % 360

    def pins(self):
        """[(pinname, nummer, typ, X, Y, dx, dy)] Bildschirmkoordinaten, (dx,dy) Richtung nach aussen"""
        out = []
        s = self.p.sym
        if s.kind == "FLAG":
            dx, dy = rot(0, -1, self.r)
            return [("pwr", "1", "power_out", self.x, self.y, dx, -dy)]
        for nm, nr, t, px, py, side in s.pins():
            rx, ry = rot(px, py, self.r)
            ox, oy = rot(-1 if side == "L" else 1, 0, self.r)
            out.append((nm, nr, t, self.x + rx, self.y - ry, ox, -oy))
        return out

    def body_cells(self):
        """Rasterpunkte (i,j), die der Koerper belegt (ohne Pinenden)"""
        s = self.p.sym
        cells = []
        if s.kind == "box":
            hw = int(round(s.w / 2 / G))
            for i in range(-hw, hw + 1):
                for j in range(-s.n, 2):
                    cells.append((i, j))
        elif s.kind == "FLAG":
            cells = [(0, 1), (0, 2), (-1, 1), (1, 1), (-1, 2), (1, 2)]
        else:
            cells = [(-1, 0), (0, 0), (1, 0)]
        out = []
        for i, j in cells:
            rx, ry = rot(i * G, j * G, self.r)
            out.append((round((self.x + rx) / G), round((self.y - ry) / G)))
        return out


class Plan:
    """Platzierung eines Blatts. at() fuer Bauteile; Hilfen v()/h() fuer Zweipole."""

    def __init__(self, sheet, paper="A3"):
        self.sheet, self.paper = sheet, paper
        self.parts = {p.ref: p for p in sheet.parts}
        self.pl = {}

    def at(self, ref, x, y, r=0):
        assert ref in self.parts, f"{ref} nicht auf Blatt {self.sheet.name}"
        self.pl[ref] = Placed(self.parts[ref], x, y, r)
        return self.pl[ref]

    def v(self, ref, x, y, oben=None):
        """Zweipol senkrecht; Pin mit Netz `oben` zeigt nach oben (sonst Pin 1 oben)."""
        p = self.parts[ref]
        names = [q_[0] for q_ in p.sym.pins()]
        top = names[0]
        if oben is not None:
            top = next(n for n in names if p.nets[n] == oben)
        # Pin links (Index 0) liegt bei Drehung 270 oben
        return self.at(ref, x, y, 270 if top == names[0] else 90)

    def h(self, ref, x, y, links=None):
        p = self.parts[ref]
        names = [q_[0] for q_ in p.sym.pins()]
        left = names[0]
        if links is not None:
            left = next(n for n in names if p.nets[n] == links)
        return self.at(ref, x, y, 0 if left == names[0] else 180)

    def pin(self, ref, name):
        for nm, nr, t, X, Y, dx, dy in self.pl[ref].pins():
            if nm == name:
                return X, Y
        raise KeyError(name)

    def caprow(self, refs, x, y, dx=None):
        """Stuetzkondensatoren nebeneinander, Netz oben, GND unten; Abstand nach Laenge der Netznamen"""
        for r in refs:
            p = self.parts[r]
            top = next(n for n in p.nets.values() if n != "GND")
            self.v(r, x, y, oben=top)
            w = max(tw(top) + 2.5, tw(p.ref) + 4.5, tw(p.value) + 4.5, 7.62)
            x += dx or math.ceil(w / G) * G


# ---------------------------------------------------------------- Router
class Router:
    def __init__(self, W, H):
        self.nx, self.ny = int(W / G), int(H / G)
        self.hard = set()
        self.soft = {}
        self.pinnet = {}          # (i,j) -> netz (Pinenden)
        self.wire = {}            # (i,j) -> {netz: set('H','V')}
        self.node = {}            # (i,j) -> set(netz)  (Enden, Ecken, Abzweige)
        self.edges = {}           # netz -> set(((i,j),(i2,j2)))

    def block(self, cells, cost=None):
        for c in cells:
            if cost is None:
                self.hard.add(c)
            else:
                self.soft[c] = max(self.soft.get(c, 0), cost)

    def free(self, c, net):
        i, j = c
        if not (1 <= i < self.nx - 1 and 1 <= j < self.ny - 1):
            return False
        if c in self.hard:
            return False
        pn = self.pinnet.get(c)
        if pn is not None and pn != net:
            return False
        if any(n != net for n in self.node.get(c, ())):
            return False
        return True

    def route(self, src, sdir, targets, net, tdirs, maxlen=400):
        """A* von src (Pin mit Ausgangsrichtung sdir) zu einer Zielzelle. tdirs: Ziel-Pinzellen -> noetige Einlaufrichtung"""
        tl = list(targets)

        def h(c):
            return min(abs(c[0] - t[0]) + abs(c[1] - t[1]) for t in tl[:200])
        start = (src, None)
        g = {start: 0}
        prev = {}
        pq = [(h(src), 0, src, None)]
        while pq:
            f, gc, c, d = heapq.heappop(pq)
            if gc > g.get((c, d), 1e9):
                continue
            if c in targets and c != src:
                need = tdirs.get(c)
                if need is None or d in need:
                    if not any(n != net for n in self.wire.get(c, {})):
                        path = [c]
                        s = (c, d)
                        while s in prev:
                            s = prev[s]
                            path.append(s[0])
                        return path[::-1]
            if gc > maxlen:
                continue
            ow = {n: o for n, o in self.wire.get(c, {}).items() if n != net}
            for nd in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if d is None and nd not in sdir:
                    continue
                if d is not None and nd == (-d[0], -d[1]):
                    continue
                if ow and d is not None and nd != d:      # in einer Kreuzung nicht abbiegen
                    continue
                n2 = (c[0] + nd[0], c[1] + nd[1])
                if not self.free(n2, net):
                    continue
                ori = "H" if nd[0] else "V"
                w2 = {n: o for n, o in self.wire.get(n2, {}).items() if n != net}
                if any(ori in o for o in w2.values()):
                    continue                               # nicht parallel auf fremder Leitung
                cost = 1 + self.soft.get(n2, 0)
                if d is not None and nd != d:
                    cost += 3
                if w2:
                    cost += 4
                if net in self.wire.get(n2, {}):
                    cost -= 0.5
                ng = gc + cost
                key = (n2, nd)
                if ng < g.get(key, 1e9):
                    g[key] = ng
                    prev[key] = (c, d)
                    heapq.heappush(pq, (ng + h(n2), ng, n2, nd))
        return None

    def commit(self, path, net):
        log = []
        E = self.edges.setdefault(net, set())
        for a, b in zip(path, path[1:]):
            ori = "H" if a[1] == b[1] else "V"
            for c in (a, b):
                s = self.wire.setdefault(c, {}).setdefault(net, set())
                if ori not in s:
                    s.add(ori)
                    log.append(("w", c, ori))
            e = (min(a, b), max(a, b))
            if e not in E:
                E.add(e)
                log.append(("e", e))
        for k, c in enumerate(path):
            corner = 0 < k < len(path) - 1 and (path[k - 1][0] == c[0]) != (path[k + 1][0] == c[0])
            if k in (0, len(path) - 1) or corner:
                if net not in self.node.setdefault(c, set()):
                    self.node[c].add(net)
                    log.append(("n", c))
        return log

    def undo(self, log, net):
        for it in reversed(log):
            if it[0] == "w":
                self.wire[it[1]][net].discard(it[2])
                if not self.wire[it[1]][net]:
                    del self.wire[it[1]][net]
            elif it[0] == "e":
                self.edges[net].discard(it[1])
            else:
                self.node[it[1]].discard(net)


# ---------------------------------------------------------------- Ausgabe eines Blatts
PAPER = {"A4": (297, 210), "A3": (420, 297), "A2": (594, 420), "A1": (841, 594)}


def zeichne_blatt(plan, proj, root_uuid, title_block, power, globale, log):
    sh = plan.sheet
    W, H = PAPER[plan.paper]
    missing = [p.ref for p in sh.parts if p.ref not in plan.pl]
    assert not missing, f"{sh.name}: nicht platziert {missing}"
    def build(pre):
        R = Router(W, H)
        # Schriftfeld und Notizen sperren
        R.block([(i, j) for i in range(int((W - 115) / G), int(W / G)) for j in range(int((H - 40) / G), int(H / G))])
        R.block([(i, j) for i in range(0, int(W / G)) for j in range(0, int((24 + 4.5 * len(sh.notes)) / G))])
        out, items = [], []
        syms = {}
        pins_by_net = {}
        for ref, pl in plan.pl.items():
            R.block(pl.body_cells())
            syms[pl.p.sym.name] = pl.p.sym
            for nm, nr, t, X, Y, dx, dy in pl.pins():
                c = (round(X / G), round(Y / G))
                net = pl.p.nets[nm]
                assert c not in R.pinnet or R.pinnet[c] == net, f"{sh.name}: Pin {ref}.{nm} liegt auf Pin eines anderen Netzes"
                if net != "NC":
                    R.pinnet[c] = net
                    pins_by_net.setdefault(net, []).append((ref, nm, c, (dx, dy)))
                else:
                    R.pinnet[c] = "__NC__" + ref + nm
        # Bauteiltexte als weiche Hindernisse; Pinzellen anderer Teile schuetzen
        fields = {}
        for ref, pl in plan.pl.items():
            s, p = pl.p.sym, pl.p
            if s.kind == "box":
                hw = s.w / 2
                jb = "right" if pl.r == 180 else "left"     # KiCad spiegelt die Ausrichtung bei 180°
                if pl.r == 180:
                    fr = (pl.x - hw, pl.y - s.n * G - 0.6, jb, 0)
                    fv = (pl.x - hw, pl.y + 2 * G + 0.9, jb, 0)
                else:
                    fr = (pl.x - hw, pl.y - 2 * G, jb, 0)
                    fv = (pl.x - hw, pl.y + s.n * G + G * 0.9, jb, 0)
                tc = [(round(pl.x / G) + i, round(pl.y / G) - 2) for i in range(-int(hw / G), int((tw(p.ref)) / G) - int(hw / G) + 2)]
                tc += [(round(pl.x / G) + i, round(pl.y / G) + s.n + 1) for i in range(-int(hw / G), int(tw(p.value) / G) - int(hw / G) + 2)]
            elif s.kind == "FLAG":
                fr = (pl.x, pl.y, "left", 0)
                fv = (pl.x + 1.5, pl.y - 2.6 * (1 if pl.r == 0 else -1), "left", 0)
                tc = []
            elif pl.r in (90, 270):    # senkrecht: Texte rechts
                fr = (pl.x + 2.8, pl.y - 0.9, "left", 0)
                fv = (pl.x + 2.8, pl.y + 1.9, "left", 0)
                tc = [(round(pl.x / G) + 1 + i, round(pl.y / G) + k) for k in (0, 1) for i in range(int(max(tw(p.ref), tw(p.value)) / G) + 1)]
            else:                      # waagrecht: Texte oben/unten
                fr = (pl.x, pl.y - 2.2, "center", 0)
                fv = (pl.x, pl.y + 3.2, "center", 0)
                tc = [(round(pl.x / G) + i, round(pl.y / G) + k) for k in (-1, 1)
                      for i in range(-int(max(tw(p.ref), tw(p.value)) / 2 / G) - 1, int(max(tw(p.ref), tw(p.value)) / 2 / G) + 2)]
            fields[ref] = (fr, fv)
            R.block([c for c in tc if c not in R.pinnet], cost=6)
        # Pinenden: Power-Symbole, globale Labels, NC
        for net, pins in pins_by_net.items():
            if net in power or net in globale:
                for ref, nm, c, d in pins:
                    L = 3 if net in power else int(tw(net) / G) + 3
                    R.block([(c[0] + d[0] * k, c[1] + d[1] * k) for k in range(1, L + 1)])
                    if net not in power:   # Labeltext auch seitlich etwas freihalten
                        R.block([(c[0] + d[0] * k + d[1], c[1] + d[1] * k + d[0]) for k in range(1, L + 1)], cost=3)
        # weiche Kosten neben Pinenden (fremde Netze nicht streifen) und neben Koerpern
        for c, n in R.pinnet.items():
            for nd in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n2 = (c[0] + nd[0], c[1] + nd[1])
                R.soft[n2] = max(R.soft.get(n2, 0), 1.5)
        for c in list(R.hard):
            for nd in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n2 = (c[0] + nd[0], c[1] + nd[1])
                if n2 not in R.hard:
                    R.soft[n2] = max(R.soft.get(n2, 0), 0.6)
        # Routing lokaler Netze, kleine zuerst
        lokale = [n for n in pins_by_net if n not in power and n not in globale and len(pins_by_net[n]) >= 2]

        def spread(n):
            cs = [p[2] for p in pins_by_net[n]]
            return (max(c[0] for c in cs) - min(c[0] for c in cs)) + (max(c[1] for c in cs) - min(c[1] for c in cs))
        lokale.sort(key=spread)
        fallback = [n for n in lokale if n in pre]
        for net in fallback:
            for ref, nm, c, d in pins_by_net[net]:
                R.block([(c[0] + d[0] * k, c[1] + d[1] * k) for k in range(1, int(tw(net) / G) + 3)])
        lokale_r = [n for n in lokale if n not in pre]
        for net in lokale_r:
            pins = pins_by_net[net]
            # Start: Pin am Bauteil mit den meisten Pins
            pins = sorted(pins, key=lambda t: -len(plan.parts[t[0]].nets))
            tree = {pins[0][2]}
            ALL = {(1, 0), (-1, 0), (0, 1), (0, -1)}

            def erlaubt(ref, d, ankunft):
                """Box-Pins nur von aussen gerade, Zweipole auch seitlich"""
                if plan.parts[ref].sym.kind == "box":
                    return {(-d[0], -d[1])} if ankunft else {d}
                return (ALL - {d}) if ankunft else (ALL - {(-d[0], -d[1])})
            tdir = {pins[0][2]: erlaubt(pins[0][0], pins[0][3], True)}
            logs, ok = [], True
            rest = pins[1:]
            while rest:
                rest.sort(key=lambda t: min(abs(t[2][0] - c[0]) + abs(t[2][1] - c[1]) for c in tree))
                ref, nm, c, d = rest.pop(0)
                if c in tree:
                    continue
                path = R.route(c, erlaubt(ref, d, False), tree, net, tdir)
                if path is None:
                    ok = False
                    break
                logs.append(R.commit(path, net))
                tree |= set(path)
                tdir[c] = erlaubt(ref, d, True)
                for cc in path:
                    tdir.setdefault(cc, None)
                # Startpin des Baums darf jetzt aus beliebiger Richtung angefahren werden? nein: nur von aussen
            if not ok:
                for lg in reversed(logs):
                    R.undo(lg, net)
                fallback.append(net)
                for ref, nm, c, d in pins_by_net[net]:
                    L = int(tw(net) / G) + 2
                    R.block([(c[0] + d[0] * k, c[1] + d[1] * k) for k in range(1, L + 1)])
        return R, out, syms, pins_by_net, fields, lokale, fallback

    pre = set()
    for it in range(4):
        R, out, syms, pins_by_net, fields, lokale, fallback = build(pre)
        if set(fallback) <= pre:
            break
        pre |= set(fallback)
    if fallback:
        log.append(f"{sh.name}: lokale Labels statt Leitung fuer {len(fallback)} Netze: {', '.join(fallback)}")
    # --------- Text erzeugen
    out.append(f'(kicad_sch (version 20230121) (generator eeschema) (uuid {sh.uuid}) (paper {q(plan.paper)})')
    out.append(title_block)
    pw_used = sorted({n for n in pins_by_net if n in power})
    out.append("(lib_symbols " + " ".join(syms[n].lib() for n in sorted(syms)) + " " +
               " ".join(lib_power(n) for n in pw_used) + ")")
    yN = 22
    for t in sh.notes:
        out.append(f'(text {q(t)} (at 15 {yN:.2f} 0) (effects (font (size 1.6 1.6)) (justify left bottom)) (uuid {uid()}))')
        yN += 4.5
    path_inst = f"/{root_uuid}/{sh.uuid}"
    for ref, pl in plan.pl.items():
        s, p = pl.p.sym, pl.p
        (rx, ry, rj, _), (vx, vy, vj, _) = fields[ref]
        hid = " hide" if s.power else ""
        jr = f" (justify {rj})" if rj != "center" else ""
        jv = f" (justify {vj})" if vj != "center" else ""
        out.append(f'(symbol (lib_id "dd:{s.name}") (at {pl.x:.2f} {pl.y:.2f} {pl.r}) (unit 1) (in_bom {"no" if s.power else "yes"}) '
                   f'(on_board {"no" if s.power else "yes"}) (dnp no) (uuid {uid()})')
        fa = 90 if pl.r in (90, 270) else 0
        out.append(f'(property "Reference" {q(p.ref)} (at {rx:.2f} {ry:.2f} {fa}) (effects (font (size 1.27 1.27)){hid}{jr}))')
        out.append(f'(property "Value" {q(p.value)} (at {vx:.2f} {vy:.2f} {fa}) (effects (font (size 1.27 1.27)){jv}))')
        out.append(f'(property "Footprint" "" (at {pl.x:.2f} {pl.y:.2f} 0) (effects (font (size 1.27 1.27)) hide))')
        out.append(f'(property "Datasheet" "" (at {pl.x:.2f} {pl.y:.2f} 0) (effects (font (size 1.27 1.27)) hide))')
        if p.fp:
            out.append(f'(property "Bauform" {q(p.fp)} (at {pl.x:.2f} {pl.y:.2f} 0) (effects (font (size 1.27 1.27)) hide))')
        if p.note:
            out.append(f'(property "Hinweis" {q(p.note)} (at {pl.x:.2f} {pl.y:.2f} 0) (effects (font (size 1.27 1.27)) hide))')
        for pin in pl.pins():
            out.append(f'(pin {q(pin[1])} (uuid {uid()}))')
        out.append(f'(instances (project {q(proj)} (path "{path_inst}" (reference {q(p.ref)}) (unit 1)))))')
    npwr = [0]
    for net, pins in pins_by_net.items():
        for ref, nm, c, d in pins:
            X, Y = c[0] * G, c[1] * G
            if net in power:
                npwr[0] += 1
                if net == "GND":
                    a = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[d]
                    vt = f'(property "Value" "GND" (at {X:.2f} {Y + 5:.2f} 0) (effects (font (size 1.27 1.27)) hide))'
                else:
                    a = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[d]
                    off = {(0, -1): (0, -3.6, ""), (-1, 0): (-3.0, 0, " (justify right)"),
                           (0, 1): (0, 3.9, ""), (1, 0): (3.0, 0, " (justify left)")}[d]
                    vt = (f'(property "Value" {q(net)} (at {X + off[0]:.2f} {Y + off[1]:.2f} {90 if a in (90, 270) else 0}) '
                          f'(effects (font (size 1.27 1.27)){off[2]}))')
                out.append(f'(symbol (lib_id "dd:PWR_{net}") (at {X:.2f} {Y:.2f} {a}) (unit 1) (in_bom no) (on_board no) (dnp no) (uuid {uid()}) '
                           f'(property "Reference" "#PWR{npwr[0]:03d}" (at {X:.2f} {Y:.2f} 0) (effects (font (size 1.27 1.27)) hide)) {vt} '
                           f'(property "Footprint" "" (at {X:.2f} {Y:.2f} 0) (effects (font (size 1.27 1.27)) hide)) '
                           f'(property "Datasheet" "" (at {X:.2f} {Y:.2f} 0) (effects (font (size 1.27 1.27)) hide)) '
                           f'(pin "1" (uuid {uid()})) (instances (project {q(proj)} (path "{path_inst}" (reference "#PWR{npwr[0]:03d}") (unit 1)))))')
            elif net in globale or net in fallback:
                ang = DIRANG[d]
                j = {0: "left", 90: "left", 180: "right", 270: "right"}[ang]
                if net in globale:
                    out.append(f'(global_label {q(net)} (shape passive) (at {X:.2f} {Y:.2f} {ang}) (fields_autoplaced) '
                               f'(effects (font (size 1.27 1.27)) (justify {j})) (uuid {uid()}) '
                               f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {X:.2f} {Y:.2f} 0) (effects (font (size 1.27 1.27)) hide)))')
                else:
                    out.append(f'(label {q(net)} (at {X:.2f} {Y:.2f} {ang}) (fields_autoplaced) '
                               f'(effects (font (size 1.27 1.27)) (justify {j} bottom)) (uuid {uid()}))')
    for ref, pl in plan.pl.items():
        for nm, nr, t, X, Y, dx, dy in pl.pins():
            if pl.p.nets[nm] == "NC":
                out.append(f"(no_connect (at {X:.2f} {Y:.2f}) (uuid {uid()}))")
    # Leitungen: gerade Stuecke zwischen Knoten
    nwire = 0
    for net, E in R.edges.items():
        if not E:
            continue
        adj = {}
        for a, b in E:
            adj.setdefault(a, []).append(b)
            adj.setdefault(b, []).append(a)
        pinc = {c for _, _, c, _ in pins_by_net[net]}

        def is_node(c):
            if c in pinc or len(adj[c]) != 2:
                return True
            a, b = adj[c]
            return (a[0] == b[0]) != (c[0] == a[0]) or not ((a[0] == c[0] == b[0]) or (a[1] == c[1] == b[1]))
        seen = set()
        for a in adj:
            if not is_node(a):
                continue
            for b in adj[a]:
                e = (min(a, b), max(a, b))
                if e in seen:
                    continue
                prev, cur = a, b
                seen.add(e)
                while not is_node(cur):
                    nb = [x for x in adj[cur] if x != prev][0]
                    seen.add((min(cur, nb), max(cur, nb)))
                    prev, cur = cur, nb
                out.append(f'(wire (pts (xy {a[0]*G:.2f} {a[1]*G:.2f}) (xy {cur[0]*G:.2f} {cur[1]*G:.2f})) '
                           f'(stroke (width 0) (type default)) (uuid {uid()}))')
                nwire += 1
        for c, nb in adj.items():
            if len(nb) + (1 if c in pinc else 0) >= 3:
                out.append(f'(junction (at {c[0]*G:.2f} {c[1]*G:.2f}) (diameter 0) (color 0 0 0 0) (uuid {uid()}))')
    out.append(")")
    log.append(f"{sh.name}: {len(plan.pl)} Bauteile, {len(lokale) - len(fallback)} Netze verdrahtet, {nwire} Leitungsstücke, "
               f"{len(fallback)} Netze mit Labels")
    open(os.path.join(plan.outdir, sh.file), "w").write("\n".join(out) + "\n")


def write_project(outdir, proj, title, plans, power, rev="B (Entwurf)", date="2026-12-20", company="", comments=()):
    os.makedirs(outdir, exist_ok=True)
    root_uuid = uid()
    where = {}
    for pl in plans:
        for p in pl.sheet.parts:
            for n in p.nets.values():
                if n != "NC":
                    where.setdefault(n, set()).add(pl.sheet.file)
    globale = {n for n, w in where.items() if len(w) > 1 and n not in power}

    def tb(t):
        c = " ".join(f'(comment {i+1} {q(x)})' for i, x in enumerate(comments))
        return f'(title_block (title {q(t)}) (date {q(date)}) (rev {q(rev)}) (company {q(company)}) {c})'
    log = []
    syms = {}
    for k, pl in enumerate(plans):
        pl.outdir = outdir
        for p in pl.sheet.parts:
            syms[p.sym.name] = p.sym
        zeichne_blatt(pl, proj, root_uuid, tb(f"{title} - {pl.sheet.name}"), power, globale, log)
    out = [f'(kicad_sch (version 20230121) (generator eeschema) (uuid {root_uuid}) (paper "A4")',
           tb(f"{title} - Übersicht"), "(lib_symbols)"]
    for i, pl in enumerate(plans):
        sh = pl.sheet
        x, y = 20 + (i % 3) * 90, 60 + (i // 3) * 45
        out.append(f'(sheet (at {x} {y}) (size 70 25) (fields_autoplaced) (stroke (width 0.1524) (type solid)) '
                   f'(fill (color 0 0 0 0.0000)) (uuid {sh.uuid}) '
                   f'(property "Sheetname" {q(sh.name)} (at {x} {y-0.7:.2f} 0) (effects (font (size 1.6 1.6)) (justify left bottom))) '
                   f'(property "Sheetfile" {q(sh.file)} (at {x} {y+25.6:.2f} 0) (effects (font (size 1.27 1.27)) (justify left top))) '
                   f'(instances (project {q(proj)} (path "/{root_uuid}" (page {q(str(i + 2))})))))')
    out.append('(sheet_instances (path "/" (page "1")))')
    out.append(")")
    open(os.path.join(outdir, f"{proj}.kicad_sch"), "w").write("\n".join(out) + "\n")
    json.dump({"meta": {"filename": f"{proj}.kicad_pro", "version": 1}},
              open(os.path.join(outdir, f"{proj}.kicad_pro"), "w"), indent=2)
    pw = sorted({n for pl in plans for p in pl.sheet.parts for n in p.nets.values() if n in power})
    lib = "(kicad_symbol_lib (version 20220914) (generator kisch)\n" + "\n".join(
        syms[n].lib().replace('(symbol "dd:', '(symbol "', 1) for n in sorted(syms)) + "\n" + "\n".join(
        lib_power(n).replace('(symbol "dd:', '(symbol "', 1) for n in pw) + "\n)\n"
    open(os.path.join(outdir, "dd.kicad_sym"), "w").write(lib)
    open(os.path.join(outdir, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (lib (name "dd")(type "KiCad")(uri "${KIPRJMOD}/dd.kicad_sym")(options "")(descr "Drohnendetektor, generiert"))\n)\n')
    return os.path.join(outdir, f"{proj}.kicad_sch"), log


# ---------------------------------------------------------------- Pruefung gegen die Soll-Netzliste
def verify(netfile, plans):
    """Vergleicht die KiCad-Netzliste (kicadsexpr) mit der Soll-Netzliste: gleiche Pin-Gruppen je Netz."""
    txt = open(netfile).read()
    ist = []
    for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "([^"]*)"\)(.*?)\)\s*(?=\(net |\)\s*\)\s*$)', txt, re.S):
        nodes = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(2))
        nodes = {(r, p) for r, p in nodes if not r.startswith("#")}
        if nodes:
            ist.append((m.group(1), frozenset(nodes)))
    soll = {}
    for pl in plans:
        for p in pl.sheet.parts:
            if p.sym.power:
                continue
            for nm, nr, t, *_ in p.sym.pins():
                n = p.nets[nm]
                key = n if n != "NC" else f"NC_{p.ref}_{nr}"
                soll.setdefault(key, set()).add((p.ref, nr))
    soll_sets = {frozenset(v) for v in soll.values()}
    ist_sets = {s for _, s in ist}
    fehlt = [s for s in soll_sets if s not in ist_sets]
    zuviel = [s for s in ist_sets if s not in soll_sets]
    return fehlt, zuviel, len(soll_sets), len(ist_sets)
