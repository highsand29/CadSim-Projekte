"""Kleiner Generator fuer KiCad-7-Schaltplaene (.kicad_sch) aus einer Netzliste in Python.

Jedes Bauteil ist ein Kasten- oder Zweipol-Symbol mit Pins nur links und rechts. An jedem Pinende sitzt
direkt ein Netzlabel (lokal, wenn das Netz nur auf einem Blatt vorkommt, sonst global). Netz "NC" ergibt
ein No-Connect-Kreuz. Platzierung automatisch in Spalten. Ergebnis ist ein hierarchisches KiCad-Projekt
(Wurzelblatt mit Blattsymbolen), das KiCad 7 oeffnet; PDF und ERC ueber kicad-cli.
"""
import json, math, os, subprocess, uuid as _uuid

G = 2.54


def uid():
    return str(_uuid.uuid4())


def snap(v):
    return round(v / G) * G


def q(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'


def tw(s, size=1.27):
    """geschaetzte Textbreite in mm"""
    return len(str(s)) * size * 0.78


# ---------------------------------------------------------------- Symbole
class Sym:
    """Kastensymbol. left/right: Liste (pinname, typ) oder (pinname, typ, nummer).
    kind: 'box' oder Zweipol 'R','C','L','D','FB','Y','F' (Pins '1' links, '2' rechts)."""

    def __init__(self, name, left=(), right=(), prefix="U", kind="box", numbers=False, power=False):
        self.name, self.prefix, self.kind, self.numbers, self.power = name, prefix, kind, numbers, power
        norm = lambda L: [(p[0], p[1], p[2] if len(p) > 2 else None) for p in L]
        self.left, self.right = norm(left), norm(right)
        # Pinnummern: angegeben oder fortlaufend
        n = 1
        for L in (self.left, self.right):
            for i, (nm, t, nr) in enumerate(L):
                if nr is None:
                    L[i] = (nm, t, str(n))
                n += 1
        if kind == "box":
            ml = max([tw(p[0]) for p in self.left] + [0])
            mr = max([tw(p[0]) for p in self.right] + [0])
            self.w = max(4 * G, math.ceil((ml + mr + 4) / (2 * G)) * 2 * G)
            self.n = max(len(self.left), len(self.right), 1)
        else:
            self.w = 2 * G
            self.n = 1

    def pins(self):
        """[(name, nummer, typ, x, y, seite)] in Bibliothekskoordinaten (y nach oben)"""
        out = []
        if self.kind == "FLAG":
            return []
        if self.kind != "box":
            (a, ta, na), (b, tb, nb) = self.left[0], self.right[0]
            return [(a, na, ta, -2 * G, 0, "L"), (b, nb, tb, 2 * G, 0, "R")]
        for i, (nm, t, nr) in enumerate(self.left):
            out.append((nm, nr, t, -self.w / 2 - G, -i * G, "L"))
        for i, (nm, t, nr) in enumerate(self.right):
            out.append((nm, nr, t, self.w / 2 + G, -i * G, "R"))
        return out

    def lib(self, libname="dd"):
        e = "(effects (font (size 1.27 1.27)))"
        h = "(effects (font (size 1.27 1.27)) hide)"
        s = [f'(symbol "{libname}:{self.name}"']
        if self.power:
            s.append("(power)")
        s.append(f'(pin_numbers{" hide" if not self.numbers else ""}) (pin_names (offset 0.508){" hide" if self.kind != "box" else ""})')
        s.append("(in_bom yes) (on_board yes)")
        s.append(f'(property "Reference" {q(self.prefix)} (at 0 3.81 0) {e})')
        s.append(f'(property "Value" {q(self.name)} (at 0 -3.81 0) {e})')
        s.append(f'(property "Footprint" "" (at 0 0 0) {h})')
        s.append(f'(property "Datasheet" "" (at 0 0 0) {h})')
        g = []
        st = "(stroke (width 0.254) (type default))"
        if self.kind == "box":
            y0, y1 = G, -(self.n - 1) * G - G
            g.append(f"(rectangle (start {-self.w/2:.3f} {y0:.3f}) (end {self.w/2:.3f} {y1:.3f}) {st} (fill (type background)))")
        elif self.kind in ("R", "F"):
            g.append(f"(rectangle (start -2.032 0.889) (end 2.032 -0.889) {st} (fill (type none)))")
            if self.kind == "F":
                g.append(f"(polyline (pts (xy -2.032 0) (xy 2.032 0)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy -2.54 0) (xy -2.032 0)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy 2.032 0) (xy 2.54 0)) {st} (fill (type none)))")
        elif self.kind == "C":
            g.append(f"(polyline (pts (xy -0.508 1.524) (xy -0.508 -1.524)) (stroke (width 0.3) (type default)) (fill (type none)))")
            g.append(f"(polyline (pts (xy 0.508 1.524) (xy 0.508 -1.524)) (stroke (width 0.3) (type default)) (fill (type none)))")
            g.append(f"(polyline (pts (xy -2.54 0) (xy -0.508 0)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy 0.508 0) (xy 2.54 0)) {st} (fill (type none)))")
        elif self.kind in ("L", "FB"):
            for k in range(4):
                x = -2.032 + k * 1.016
                g.append(f"(arc (start {x:.3f} 0) (mid {x+0.508:.3f} 0.508) (end {x+1.016:.3f} 0) {st} (fill (type none)))")
            if self.kind == "FB":
                g.append(f"(rectangle (start -2.286 1.016) (end 2.286 -1.016) (stroke (width 0.15) (type dash)) (fill (type none)))")
            g.append(f"(polyline (pts (xy -2.54 0) (xy -2.032 0)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy 2.032 0) (xy 2.54 0)) {st} (fill (type none)))")
        elif self.kind == "D":   # Anode links, Kathode rechts
            g.append(f"(polyline (pts (xy -1.016 1.27) (xy -1.016 -1.27) (xy 1.016 0) (xy -1.016 1.27)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy 1.016 1.27) (xy 1.016 -1.27)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy -2.54 0) (xy -1.016 0)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy 1.016 0) (xy 2.54 0)) {st} (fill (type none)))")
        elif self.kind == "Y":
            g.append(f"(rectangle (start -0.762 1.524) (end 0.762 -1.524) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy -1.524 1.524) (xy -1.524 -1.524)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy 1.524 1.524) (xy 1.524 -1.524)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy -2.54 0) (xy -1.524 0)) {st} (fill (type none)))")
            g.append(f"(polyline (pts (xy 1.524 0) (xy 2.54 0)) {st} (fill (type none)))")
        elif self.kind == "FLAG":
            g.append(f"(polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) {st} (fill (type none)))")
        s.append(f'(symbol "{self.name}_0_1" ' + " ".join(g) + ")")
        P = []
        if self.kind == "FLAG":
            P.append(f'(pin power_out line (at 0 0 90) (length 0) hide (name "pwr" {e}) (number "1" {e}))')
        else:
            ln = G  # Zweipole: Pin bei ±2G, Strich bis zur Grafik bei ±G
            for nm, nr, t, x, y, side in self.pins():
                ang = 0 if side == "L" else 180
                P.append(f'(pin {t} line (at {x:.3f} {y:.3f} {ang}) (length {ln}) (name {q(nm)} {e}) (number {q(nr)} {e}))')
        s.append(f'(symbol "{self.name}_1_1" ' + " ".join(P) + ")")
        s.append(")")
        return " ".join(s)

    def size(self, nets):
        """Platzbedarf (breite, hoehe) inkl. Labels; nets: pin->netz"""
        if self.kind == "FLAG":
            return 4 * G + tw(nets.get("pwr", "")) + 4, 3 * G
        lab = lambda side: max([tw(nets.get(p[0], "")) + 4 for p in self.pins() if p[5] == side] + [0])
        body = self.w + 2 * G if self.kind == "box" else 4 * G
        h = (self.n + 1) * G + (4 * G if self.kind == "box" else 3 * G)
        return body + lab("L") + lab("R") + G, h


def zweipol(kind, name=None, prefix=None):
    pre = {"R": "R", "C": "C", "L": "L", "FB": "FB", "D": "D", "Y": "Y", "F": "F"}[kind]
    return Sym(name or kind, left=[("1", "passive")], right=[("2", "passive")], prefix=prefix or pre, kind=kind)


R, C, L, FB, F, Yq = (zweipol(k) for k in ("R", "C", "L", "FB", "F", "Y"))
D = Sym("D", left=[("A", "passive")], right=[("K", "passive")], prefix="D", kind="D")
TVS = Sym("D_TVS", left=[("A", "passive")], right=[("K", "passive")], prefix="D", kind="D")
ZD = Sym("D_Zener", left=[("A", "passive")], right=[("K", "passive")], prefix="D", kind="D")
NMOS = Sym("Q_NMOS", left=[("G", "input")], right=[("D", "passive"), ("S", "passive")], prefix="Q")
PMOS = Sym("Q_PMOS", left=[("G", "input")], right=[("D", "passive"), ("S", "passive")], prefix="Q")
FLAG = Sym("PWR_FLAG", prefix="#FLG", kind="FLAG", power=True)


def conn(n, name=None, names=None, numbers=True):
    names = names or [str(i + 1) for i in range(n)]
    return Sym(name or f"Conn_{n}", left=[(nm, "passive", str(i + 1)) for i, nm in enumerate(names)], prefix="J",
               numbers=numbers)


class Part:
    def __init__(self, ref, sym, value, nets, fp="", note=""):
        self.ref, self.sym, self.value, self.nets, self.fp, self.note = ref, sym, value, dict(nets), fp, note
        names = {p[0] for p in sym.pins()} if sym.kind != "FLAG" else {"pwr"}
        unknown = set(self.nets) - names
        assert not unknown, f"{ref}: unbekannte Pins {unknown}"
        missing = names - set(self.nets)
        assert not missing, f"{ref}: Pins ohne Netz {missing} (NC verwenden)"


class Sheet:
    def __init__(self, name, file, parts, notes=(), paper="A3"):
        self.name, self.file, self.parts, self.notes, self.paper = name, file, parts, list(notes), paper
        self.uuid = uid()


# ---------------------------------------------------------------- Ausgabe
PAPER = {"A4": (297, 210), "A3": (420, 297), "A2": (594, 420), "A1": (841, 594)}


def layout(sheet):
    """Spaltenweise Platzierung; liefert {ref: (x, y)} und waehlt die Blattgroesse."""
    for paper in ("A4", "A3", "A2", "A1"):
        if list(PAPER).index(paper) < list(PAPER).index(sheet.paper):
            continue
        W, H = PAPER[paper]
        y_top = 30 + 4.5 * len(sheet.notes)
        x, y, colw, pos, ok = 15.0, y_top, 0.0, {}, True
        for p in sheet.parts:
            w, h = p.sym.size(p.nets)
            if y + h > H - 12 or (x + w > W - 185 and y + h > H - 45):
                x, y, colw = x + colw + 3 * G, y_top, 0.0
            if x + w > W - 10:
                ok = False
                break
            ml = max([tw(p.nets.get(q_[0], "")) + 4 for q_ in p.sym.pins() if q_[5] == "L"] + [0])
            bx = p.sym.w / 2 + G if p.sym.kind == "box" else 2 * G
            if p.sym.kind == "FLAG":
                pos[p.ref] = (snap(x + 2 * G), snap(y + 2 * G))
            else:
                pos[p.ref] = (snap(x + ml + bx), snap(y + (2.5 * G if p.sym.kind == "box" else 1.5 * G)))
            y += h
            colw = max(colw, w)
        if ok:
            sheet.paper = paper
            return pos
    raise RuntimeError(f"Blatt {sheet.name} passt nicht auf A1")


def write_project(outdir, proj, title, sheets, rev="A", date="2026-12-20", company="", comments=()):
    os.makedirs(outdir, exist_ok=True)
    root_uuid = uid()
    # Netze je Blatt -> global oder lokal
    where = {}
    for sh in sheets:
        for p in sh.parts:
            for n in p.nets.values():
                if n != "NC":
                    where.setdefault(n, set()).add(sh.file)
    count = {}
    for sh in sheets:
        for p in sh.parts:
            for pin, n in p.nets.items():
                count[n] = count.get(n, 0) + 1
    single = sorted(n for n, c in count.items() if c == 1 and n != "NC")
    assert not single, f"Netze mit nur einem Pin (NC verwenden?): {single}"
    syms = {}
    for sh in sheets:
        for p in sh.parts:
            syms[p.sym.name] = p.sym

    def tb(sheet_title, page):
        c = " ".join(f'(comment {i+1} {q(t)})' for i, t in enumerate(comments))
        return (f'(title_block (title {q(sheet_title)}) (date {q(date)}) (rev {q(rev)}) '
                f'(company {q(company)}) {c})')

    e = "(effects (font (size 1.27 1.27)))"
    pages = {}
    for k, sh in enumerate(sheets):
        pos = layout(sh)
        out = [f'(kicad_sch (version 20230121) (generator eeschema) (uuid {sh.uuid}) (paper {q(sh.paper)})',
               tb(f"{title} - {sh.name}", k + 2)]
        used = {p.sym.name for p in sh.parts}
        out.append("(lib_symbols " + " ".join(syms[n].lib() for n in sorted(used)) + ")")
        yN = 22
        for t in sh.notes:
            out.append(f'(text {q(t)} (at 15 {yN:.2f} 0) (effects (font (size 1.6 1.6)) (justify left bottom)) (uuid {uid()}))')
            yN += 4.5
        for p in sh.parts:
            X, Y = pos[p.ref]
            s = p.sym
            if s.kind == "box":
                ry, vy = Y - 2 * G, Y + (s.n) * G + G
                rx = vx = X - s.w / 2
                just = "(justify left)"
            elif s.kind == "FLAG":
                rx, ry, vx, vy, just = X, Y - 2 * G, X - 2 * G, Y - 1.2 * G, ""
            else:
                rx, ry, vx, vy, just = X, Y - 1.6 * G, X, Y + 1.6 * G, ""
            hid = " hide" if s.kind == "FLAG" else ""
            out.append(f'(symbol (lib_id "dd:{s.name}") (at {X:.2f} {Y:.2f} 0) (unit 1) (in_bom {"no" if s.power else "yes"}) '
                       f'(on_board {"no" if s.power else "yes"}) (dnp no) (uuid {uid()})')
            out.append(f'(property "Reference" {q(p.ref)} (at {rx:.2f} {ry:.2f} 0) (effects (font (size 1.27 1.27)){hid} {just}))')
            out.append(f'(property "Value" {q(p.value)} (at {vx:.2f} {vy:.2f} 0) (effects (font (size 1.27 1.27)) {just}))')
            out.append(f'(property "Footprint" "" (at {X:.2f} {Y:.2f} 0) (effects (font (size 1.27 1.27)) hide))')
            if p.fp:
                out.append(f'(property "Bauform" {q(p.fp)} (at {X:.2f} {Y:.2f} 0) (effects (font (size 1.27 1.27)) hide))')
            out.append(f'(property "Datasheet" "" (at {X:.2f} {Y:.2f} 0) (effects (font (size 1.27 1.27)) hide))')
            if p.note:
                out.append(f'(property "Hinweis" {q(p.note)} (at {X:.2f} {Y:.2f} 0) (effects (font (size 1.27 1.27)) hide))')
            if s.kind == "FLAG":
                out.append(f'(pin "1" (uuid {uid()}))')
            else:
                for pin in s.pins():
                    out.append(f'(pin {q(pin[1])} (uuid {uid()}))')
            out.append(f'(instances (project {q(proj)} (path "/{root_uuid}/{sh.uuid}" (reference {q(p.ref)}) (unit 1)))))')
            # Labels an den Pinenden
            pl = [("pwr", "1", "power_out", 0, 0, "U")] if s.kind == "FLAG" else s.pins()
            for nm, nr, t, px, py, side in pl:
                net = p.nets[nm]
                ax, ay = X + px, Y - py
                if net == "NC":
                    out.append(f"(no_connect (at {ax:.2f} {ay:.2f}) (uuid {uid()}))")
                    continue
                ang, j = {"L": (180, "right"), "R": (0, "left"), "U": (0, "left")}[side]
                if len(where[net]) > 1:
                    out.append(f'(global_label {q(net)} (shape passive) (at {ax:.2f} {ay:.2f} {ang}) (fields_autoplaced) '
                               f'(effects (font (size 1.27 1.27)) (justify {j})) (uuid {uid()}) '
                               f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {ax:.2f} {ay:.2f} 0) (effects (font (size 1.27 1.27)) hide)))')
                else:
                    out.append(f'(label {q(net)} (at {ax:.2f} {ay:.2f} {ang}) (fields_autoplaced) '
                               f'(effects (font (size 1.27 1.27)) (justify {j} bottom)) (uuid {uid()}))')
        out.append(")")
        open(os.path.join(outdir, sh.file), "w").write("\n".join(out) + "\n")
        pages[sh.file] = k + 2
    # Wurzelblatt
    out = [f'(kicad_sch (version 20230121) (generator eeschema) (uuid {root_uuid}) (paper "A4")',
           tb(f"{title} - Übersicht", 1), "(lib_symbols)"]
    yN = 30
    for i, sh in enumerate(sheets):
        x, y = 20 + (i % 3) * 90, 60 + (i // 3) * 45
        out.append(f'(sheet (at {x} {y}) (size 70 25) (fields_autoplaced) (stroke (width 0.1524) (type solid)) '
                   f'(fill (color 0 0 0 0.0000)) (uuid {sh.uuid}) '
                   f'(property "Sheetname" {q(sh.name)} (at {x} {y-0.7:.2f} 0) (effects (font (size 1.6 1.6)) (justify left bottom))) '
                   f'(property "Sheetfile" {q(sh.file)} (at {x} {y+25.6:.2f} 0) (effects (font (size 1.27 1.27)) (justify left top))) '
                   f'(instances (project {q(proj)} (path "/{root_uuid}" (page {q(str(pages[sh.file]))})))))')
    out.append('(sheet_instances (path "/" (page "1")))')
    out.append(")")
    open(os.path.join(outdir, f"{proj}.kicad_sch"), "w").write("\n".join(out) + "\n")
    pro = {"meta": {"filename": f"{proj}.kicad_pro", "version": 1},
           "sheets": [[root_uuid, ""]] + [[sh.uuid, sh.name] for sh in sheets]}
    json.dump(pro, open(os.path.join(outdir, f"{proj}.kicad_pro"), "w"), indent=2)
    # eingebettete Symbole zusaetzlich als Projektbibliothek "dd" (sonst warnt der ERC)
    lib = "(kicad_symbol_lib (version 20220914) (generator kisch)\n" + "\n".join(
        syms[n].lib().replace('(symbol "dd:', '(symbol "', 1) for n in sorted(syms)) + "\n)\n"
    open(os.path.join(outdir, "dd.kicad_sym"), "w").write(lib)
    open(os.path.join(outdir, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (lib (name "dd")(type "KiCad")(uri "${KIPRJMOD}/dd.kicad_sym")(options "")(descr "Drohnendetektor, generiert"))\n)\n')
    return os.path.join(outdir, f"{proj}.kicad_sch")


def export(sch, pdf=None):
    d = os.path.dirname(sch)
    base = os.path.splitext(os.path.basename(sch))[0]
    pdf = pdf or os.path.join(d, base + ".pdf")
    r1 = subprocess.run(["kicad-cli", "sch", "export", "pdf", "-o", pdf, sch], capture_output=True, text=True)
    rpt = os.path.join(d, base + "_erc.rpt")
    r2 = subprocess.run(["kicad-cli", "sch", "erc", "--severity-all", "-o", rpt, sch], capture_output=True, text=True)
    net = os.path.join(d, base + ".net")
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "-o", net, sch], capture_output=True, text=True)
    return r1, r2, rpt


def stueckliste(sheets, path):
    """CSV: Ref;Wert;Footprint;Hinweis;Blatt (gruppiert nach Wert)"""
    rows = []
    for sh in sheets:
        for p in sh.parts:
            if p.sym.power:
                continue
            rows.append((p.ref, p.value, p.fp, p.note, sh.name))
    with open(path, "w") as f:
        f.write("Referenz;Wert;Bauform;Hinweis;Blatt\n")
        for r in rows:
            f.write(";".join(str(x) for x in r) + "\n")
    return len(rows)
