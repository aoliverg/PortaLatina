# generarBD.py
# -*- coding: utf-8 -*-
import os
import re
import csv
import json
import zlib
import sqlite3
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict

DB_FILE = "diccionari.db"
DIRS_CERCA = [".", "dades", "data", "recursos"]


def trobar_fitxer(nom: str) -> str | None:
    """Cerca un fitxer exacte al directori actual o als subdirectoris de dades."""
    for d in DIRS_CERCA:
        ruta = os.path.join(d, nom)
        if os.path.exists(ruta):
            return ruta
    return None


def trobar_fitxer_per_patro(prefix: str, extensio: str) -> str | None:
    """Cerca el primer fitxer que comenci amb el prefix i acabi amb l'extensió."""
    for d in DIRS_CERCA:
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn.lower().startswith(prefix.lower()) and fn.lower().endswith(extensio.lower()):
                return os.path.join(d, fn)
    return None


def normalitzar_text(text: str) -> str:
    """Elimina màcrons, breus, converteix v->u, j->i i passa a minúscules."""
    if not isinstance(text, str):
        return ""
    nfkd = unicodedata.normalize("NFKD", text.strip())
    net = "".join(c for c in nfkd if not unicodedata.combining(c))
    return (
        net.lower()
        .replace("v", "u")
        .replace("j", "i")
        .replace("˘", "")
        .replace("̯", "")
        .replace("*", "")
        .strip()
    )


def signatura_tag(tag: str) -> str:
    """Genera una signatura canònica ordenada dels trets morfològics per evitar duplicats."""
    tokens = set()
    for t in tag.replace("|", ";").split(";"):
        t_clean = t.strip().upper()
        if not t_clean or t_clean == "V":
            continue
        if t_clean == "V.PTCP":
            t_clean = "PTCP"
        tokens.add(t_clean)
    return ";".join(sorted(tokens))


def map_upos_a_whitaker(upos: str) -> str:
    """Normalitza etiquetes UPOS (LEMLAT / Kaikki / UniMorph) a codis interns."""
    u = (upos or "").strip().upper()
    mapa = {
        "NOUN": "N", "PROPN": "N", "SUBSTANTIVE": "N",
        "VERB": "V", "PARTICIPLE": "V",
        "ADJ": "ADJ", "ADJECTIVE": "ADJ",
        "ADV": "ADV", "ADVERB": "ADV",
        "PRON": "PRON", "DET": "PRON", "PRONOUN": "PRON",
        "ADP": "PREP", "PREPOSITION": "PREP",
        "CCONJ": "CONJ", "SCONJ": "CONJ", "CONJUNCTION": "CONJ",
        "INTJ": "INTERJ", "INTERJECTION": "INTERJ",
        "NUM": "NUM", "NUMERAL": "NUM",
    }
    return mapa.get(u, u if u else "X")


def reconstruir_lema_whitaker(stems: list[str], pos_info: str) -> str:
    s1 = stems[0]
    pos = pos_info[:5].strip()
    rest = pos_info[5:].split()
    if pos == "N":
        decl = rest[0] if len(rest) > 0 else "1"
        var = rest[1] if len(rest) > 1 else "1"
        gen = rest[2] if len(rest) > 2 else "C"
        if decl == "1":
            return s1 + "a"
        elif decl == "2":
            return s1 + "um" if (gen == "N" or var == "2") else (s1 if s1.endswith(("er", "ir")) else s1 + "us")
        elif decl in ["3", "9"]:
            return s1
        elif decl == "4":
            return s1 + ("u" if gen == "N" else "us")
        elif decl == "5":
            return s1 + "es"
    elif pos == "V":
        conj = rest[0] if len(rest) > 0 else "1"
        if conj == "1":
            return s1 + "o"
        elif conj == "2":
            return s1 + "eo"
        elif conj == "4":
            return s1 + "io"
        return s1 + "o"
    elif pos == "ADJ":
        decl = rest[0] if len(rest) > 0 else "1"
        if decl == "1":
            return s1 if s1.endswith("er") else s1 + "us"
        elif decl == "3":
            return s1 if s1.endswith(("is", "x", "s")) else s1 + "is"
    return s1


def format_ls_json_html(entry: dict, font_etiqueta: str = "Lewis & Short") -> bytes:
    """Formata l'article lexicogràfic en HTML compacte i el comprimeix amb zlib."""
    orth = entry.get("title_orthography") or entry.get("key", "")
    gen = entry.get("title_genitive")
    gender = entry.get("gender")
    pos = entry.get("part_of_speech")
    notes = entry.get("main_notes")
    senses = entry.get("senses", [])

    html = (
        "<div style='padding:12px;background:#fff;border:1px solid #dee2e6;border-radius:6px;margin-bottom:16px'>"
        "<div style='border-bottom:2px solid #0d6efd;padding-bottom:4px;margin-bottom:10px'>"
        f"<b style='font-size:20px;color:#0d6efd'>{orth}</b>"
    )
    if gen:
        html += f" <i>({gen})</i>"
    if gender:
        html += f" <b>[{gender}]</b>"
    if pos:
        html += f" <span style='background:#e7f1ff;color:#0a58ca;padding:1px 6px;border-radius:4px;font-size:12px'>{pos}</span>"
    html += f" <span style='float:right;font-size:11px;color:#6c757d'>{font_etiqueta}</span></div>"

    if notes:
        html += f"<p style='color:#495057;margin:4px 0 10px 0'>{notes}</p>"

    def render_s(sl):
        res = "<ul style='list-style-type:none;padding-left:14px;margin:4px 0'>"
        for s in sl:
            if isinstance(s, str):
                s_fmt = re.sub(r"([A-Z]\.|\b[IVXLCDM]+\.|\b\d+\.)", r"<b style='color:#0d6efd'>\1</b>", s)
                res += f"<li style='margin-bottom:5px'>• {s_fmt}</li>"
            elif isinstance(s, list):
                res += f"<li>{render_s(s)}</li>"
        return res + "</ul>"

    if senses:
        html += render_s(senses)
    html += "</div>"
    return zlib.compress(html.encode("utf-8"), level=6)


def carregar_frequencies_combinades() -> dict[str, int]:
    """Combina freqüències de LatInfLexi, LASLA/Collatinus (frequencies.xml) i py-words."""
    freq_map = {}

    # 1. LatInfLexi-lexemes.csv
    ruta_lil = trobar_fitxer("LatInfLexi-lexemes.csv")
    if ruta_lil:
        try:
            with open(ruta_lil, "r", encoding="utf-8", errors="ignore") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    lema = normalitzar_text(row.get("label") or row.get("lemma") or "")
                    freq_val = 0
                    for col in ("freq", "total_freq", "Antiquitas", "frequency"):
                        if row.get(col) and row[col].isdigit():
                            freq_val += int(row[col])
                    if lema:
                        freq_map[lema] = max(freq_map.get(lema, 0), freq_val or 500)
        except Exception:
            pass

    # 2. frequencies.xml (LASLA / Collatinus de py-words: 22.785 lemes)
    ruta_freq_xml = trobar_fitxer("frequencies.xml")
    if ruta_freq_xml:
        try:
            tree = ET.parse(ruta_freq_xml)
            for uses_el in tree.getroot().findall("uses"):
                lema = normalitzar_text(uses_el.get("lemma", ""))
                cnt = int(uses_el.get("count", 0))
                if lema and cnt > 0:
                    freq_map[lema] = max(freq_map.get(lema, 0), cnt)
        except Exception:
            pass

    # 3. Pes base per banda de freqüència de dictionary.xml (A..F)
    pes_banda = {"A": 2000, "B": 1200, "C": 600, "D": 250, "E": 80, "F": 20}
    ruta_dict_xml = trobar_fitxer("dictionary.xml")
    if ruta_dict_xml:
        try:
            tree = ET.parse(ruta_dict_xml)
            for entry in tree.getroot().findall("entry"):
                f_code = entry.get("freq", "")
                if f_code in pes_banda:
                    for st in entry.findall("stem"):
                        if st.text:
                            cl = normalitzar_text(st.text)
                            if cl:
                                freq_map[cl] = max(freq_map.get(cl, 0), pes_banda[f_code])
        except Exception:
            pass

    return freq_map


def carregar_prosodia_collatinus() -> dict[str, str]:
    """Llegeix lemmata.la de Collatinus per restituir quantitats vocàliques (màcrons) als lemes."""
    prosodia = {}
    ruta = trobar_fitxer("lemmata.la")
    if not ruta:
        return prosodia
    with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
        for linia in f:
            linia = linia.strip()
            if not linia or linia.startswith("!"):
                continue
            camps = linia.split("|")
            lema_macrons = camps[0].split("=")[0].strip()
            clau = normalitzar_text(lema_macrons)
            if clau and clau not in prosodia:
                prosodia[clau] = lema_macrons
    return prosodia


def principal():
    if os.path.exists(DB_FILE):
        print(f"Eliminant base existent '{DB_FILE}' per regenerar-la...")
        os.remove(DB_FILE)

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode = OFF;")
    cur.execute("PRAGMA synchronous = OFF;")

    cur.execute("""
    CREATE TABLE formes (
        forma TEXT NOT NULL,
        forma_clean TEXT NOT NULL,
        lema TEXT NOT NULL,
        tag TEXT NOT NULL,
        segmentacio TEXT DEFAULT '',
        freq INTEGER DEFAULT 0,
        origen TEXT NOT NULL
    );
    """)
    cur.execute("""
    CREATE TABLE glosses (
        clau_clean TEXT NOT NULL,
        lang TEXT NOT NULL,
        pos TEXT NOT NULL,
        glossa TEXT NOT NULL,
        font TEXT NOT NULL
    );
    """)
    cur.execute("""
    CREATE TABLE diccionari_ls (
        lema_clean TEXT NOT NULL,
        font TEXT NOT NULL,
        html BLOB NOT NULL
    );
    """)
    cur.execute("""
    CREATE TABLE variants_hist (
        forma_clean TEXT NOT NULL,
        forma_raw TEXT NOT NULL,
        lema_canonic TEXT NOT NULL,
        origen TEXT NOT NULL,
        detalls TEXT
    );
    """)
    cur.execute("""
    CREATE TABLE families (
        lema_clean TEXT PRIMARY KEY,
        derivats TEXT NOT NULL
    );
    """)
    cur.execute("""
    CREATE TABLE sinonims (
        lema_clean TEXT PRIMARY KEY,
        contrastats TEXT,
        sinonims TEXT,
        grec TEXT,
        nota TEXT
    );
    """)

    freq_lexemes = carregar_frequencies_combinades()
    prosodia_collatinus = carregar_prosodia_collatinus()
    print(f"   [Info] Carregades {len(freq_lexemes):,} freqüències lèxiques i {len(prosodia_collatinus):,} formes prosòdiques.")

    # --------------------------------------------------------------------------
    # 1. FORMARI BASE + SEGMENTACIÓ (Deduplicació estricta i neteja de participis aïllats)
    # --------------------------------------------------------------------------
    print("1/6. Indexant formari escolar sense repeticions...")
    registres_formes = {}        # (forma_clean, lema_clean, sig) -> tuple
    lema_te_temps_personals = set()
    lema_te_ptcp = set()

    fonts_formari = [
        ("lat.segmentations", "unimorph"),
        ("lat", "unimorph"),
        ("lat.closed", "closed"),
        ("lat.user", "user"),
    ]
    for fn, origen in fonts_formari:
        ruta = trobar_fitxer(fn)
        if not ruta:
            continue
        with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                camps = line.strip().split("\t")
                if len(camps) < 3:
                    continue
                lema_orig = camps[0].strip()
                forma = camps[1].strip()
                tag_raw = camps[2].strip()
                tag_norm = tag_raw.replace("|", ";")
                seg = camps[3].strip() if len(camps) >= 4 else ""

                f_clean = normalitzar_text(forma)
                l_clean = normalitzar_text(lema_orig)
                if not f_clean or not l_clean:
                    continue

                sig = signatura_tag(tag_norm)
                toks = set(sig.split(";"))
                if any(m in toks for m in ("IND", "SBJV", "IMP", "NFIN")):
                    lema_te_temps_personals.add(l_clean)
                if "PTCP" in toks:
                    lema_te_ptcp.add(l_clean)

                clau_unica = (f_clean, l_clean, sig)
                lema = prosodia_collatinus[l_clean] if (lema_orig == l_clean and l_clean in prosodia_collatinus) else lema_orig
                freq_val = freq_lexemes.get(l_clean, 0)

                if clau_unica not in registres_formes:
                    registres_formes[clau_unica] = (forma, f_clean, lema, tag_norm, seg, freq_val, origen)
                else:
                    existent = registres_formes[clau_unica]
                    nova_seg = seg if seg else existent[4]
                    nou_lema = lema if (lema != l_clean and existent[2] == l_clean) else existent[2]
                    nova_forma = forma if (forma != f_clean and existent[0] == f_clean) else existent[0]
                    registres_formes[clau_unica] = (
                        nova_forma, f_clean, nou_lema, existent[3], nova_seg, max(freq_val, existent[5]), existent[6]
                    )

    # Identifiquem els pseudo-lemes participials aïllats d'UniMorph (ex. 'rōsus' amb només V.PTCP)
    lemes_ptcp_fantasma = {
        lc for lc in lema_te_ptcp
        if lc not in lema_te_temps_personals and lc.endswith(("us", "a", "um", "ns"))
    }

    rows_formes = [
        reg for (_, l_clean, _), reg in registres_formes.items()
        if l_clean not in lemes_ptcp_fantasma
    ]
    registres_formes.clear()

    cur.executemany("INSERT INTO formes VALUES (?, ?, ?, ?, ?, ?, ?)", rows_formes)
    print(
        f"   -> {len(rows_formes):,} formes úniques indexades "
        f"({sum(1 for r in rows_formes if r[4]):,} amb segmentació; "
        f"{len(lemes_ptcp_fantasma):,} pseudo-lemes participials filtrats)."
    )
    rows_formes.clear()

    # --------------------------------------------------------------------------
    # 2. GLOSSES MULTILINGÜES
    # --------------------------------------------------------------------------
    print("2/6. Indexant glosses multilingües (ca, es, fr, en)...")
    rows_glosses = []
    vistos_glosses = set()

    def afegir_glossa(clau_raw: str, lang: str, pos: str, glossa: str, font: str):
        c = normalitzar_text(clau_raw)
        g = re.sub(r"\s+", " ", glossa).strip()
        if not c or not g:
            return
        p = map_upos_a_whitaker(pos)
        clau_g = (c, lang, p, g.lower())
        if clau_g not in vistos_glosses:
            vistos_glosses.add(clau_g)
            rows_glosses.append((c, lang, p, g, font))

    for lang_code in ("ca", "es", "fr"):
        ruta_col = trobar_fitxer(f"lemmata.{lang_code}")
        if ruta_col:
            with open(ruta_col, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("!") and "|" in line:
                        lema_c, def_c = line.split("|", 1)
                        afegir_glossa(lema_c.split("=")[0], lang_code, "X", def_c, "Collatinus")

    for fn_k, lang_k in [("llati_catala.tsv", "ca"), ("llati_castella.tsv", "es"), ("llati_angles.tsv", "en")]:
        ruta_k = trobar_fitxer(fn_k)
        if ruta_k:
            with open(ruta_k, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    p = line.strip().split("\t")
                    if len(p) >= 2:
                        pos_k = p[1] if len(p) >= 3 else "X"
                        def_k = p[2] if len(p) >= 3 else p[1]
                        afegir_glossa(p[0], lang_k, pos_k, def_k, "Kaikki")

    ruta_whit = trobar_fitxer("DICTLINE_TRADUIT.GEN") or trobar_fitxer("DICTLINE.GEN")
    if ruta_whit:
        with open(ruta_whit, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                camps = line.rstrip("\r\n").split("\t")
                p0 = camps[0]
                en_def = camps[1].strip() if len(camps) >= 2 else (line.split("|", 1)[1].strip() if "|" in line else "")
                if not en_def:
                    continue
                stems = [p0[0:19].strip(), p0[19:38].strip(), p0[38:57].strip(), p0[57:76].strip()]
                pos_info = p0[76:].strip() if len(p0) > 76 else ""
                pos_cat = pos_info[:5].strip()
                lema_rec = reconstruir_lema_whitaker(stems, pos_info)
                afegir_glossa(lema_rec, "en", pos_cat, en_def, "Whitaker")
                if stems[0] and stems[0] != "zzz":
                    afegir_glossa(stems[0], "en", pos_cat, en_def, "Whitaker")

    ruta_pyw = trobar_fitxer("dictionary.xml")
    if ruta_pyw:
        try:
            tree = ET.parse(ruta_pyw)
            for entry in tree.getroot().findall("entry"):
                pos_py = entry.get("pos", "X")
                src_py = entry.get("source", "")
                stems_py = [s.text.strip() for s in entry.findall("stem") if s.text]
                meaning_el = entry.find("meaning")
                if stems_py and meaning_el is not None and meaning_el.text:
                    lang_py = "es" if src_py.startswith(("m", "A")) else "en"
                    afegir_glossa(stems_py[0], lang_py, pos_py, meaning_el.text, "py-words")
        except Exception as e:
            print(f"   Avís llegint dictionary.xml: {e}")

    cur.executemany("INSERT INTO glosses VALUES (?, ?, ?, ?, ?)", rows_glosses)
    print(f"   -> {len(rows_glosses):,} glosses multilingües úniques inserides.")
    rows_glosses.clear()
    vistos_glosses.clear()

    # --------------------------------------------------------------------------
    # 3. DICCIONARIS EXTENSOS EN JSON (Comprimits amb zlib i inserits en bloc)
    # --------------------------------------------------------------------------
    print("3/6. Indexant i comprimint articles lexicogràfics...")
    rows_ls = []
    lemes_als_diccionaris = set()

    for d in DIRS_CERCA:
        if not os.path.isdir(d):
            continue
        for jf in sorted(os.listdir(d)):
            if jf.startswith("ls_") and jf.endswith(".json"):
                with open(os.path.join(d, jf), "r", encoding="utf-8") as f:
                    for item in json.load(f):
                        k_norm = normalitzar_text(re.sub(r"\d+$", "", item.get("key", "")))
                        if k_norm:
                            lemes_als_diccionaris.add(k_norm)
                            rows_ls.append((k_norm, "Lewis & Short", format_ls_json_html(item, "Lewis & Short (1879)")))

    for prefix_ex, titol_extra in [("lewis_1890", "Lewis Elementary (1890)"), ("blatt", "Blatt Saxo Medieval (1997)")]:
        ruta_ex = trobar_fitxer_per_patro(prefix_ex, ".json")
        if ruta_ex:
            with open(ruta_ex, "r", encoding="utf-8") as f:
                for item in json.load(f):
                    k_norm = normalitzar_text(re.sub(r"\d+$", "", item.get("key", "")))
                    if k_norm:
                        if prefix_ex == "lewis_1890":
                            lemes_als_diccionaris.add(k_norm)
                        rows_ls.append((k_norm, titol_extra, format_ls_json_html(item, titol_extra)))

    cur.executemany("INSERT INTO diccionari_ls VALUES (?, ?, ?)", rows_ls)
    print(f"   -> {len(rows_ls):,} entrades de diccionari comprimides inserides.")
    rows_ls.clear()

    # Creem l'índex de formes ABANS de l'UPDATE perquè sigui instantani
    cur.execute("CREATE INDEX idx_formes_clean ON formes(forma_clean);")
    if lemes_als_diccionaris:
        cur.executemany(
            "UPDATE formes SET freq = MAX(freq, 400) WHERE forma_clean = ? AND freq < 400;",
            [(l,) for l in lemes_als_diccionaris]
        )
    # --------------------------------------------------------------------------
    # 4. VARIANTS HISTÒRIQUES, MEDIEVALS I ONOMÀSTICA
    # --------------------------------------------------------------------------
    print("4/6. Indexant variants històriques, medievals i onomàstica...")
    rows_hist = []
    vistos_hist = set()

    def afegir_variant(f_raw: str, l_can: str, origen: str, detalls: str):
        f_c = normalitzar_text(f_raw)
        if not f_c or not l_can:
            return
        clau_h = (f_c, normalitzar_text(l_can), origen)
        if clau_h not in vistos_hist:
            vistos_hist.add(clau_h)
            rows_hist.append((f_c, f_raw.strip(), l_can.strip(), origen, detalls.strip()))

    ruta_lemlat = trobar_fitxer("lemmario.tsv") or trobar_fitxer("lemmario.csv")
    if ruta_lemlat:
        sep = "\t" if ruta_lemlat.endswith(".tsv") else ","
        with open(ruta_lemlat, "r", encoding="utf-8", errors="ignore") as f:
            reader = csv.DictReader(f, delimiter=sep)
            for row in reader:
                lem_net = re.sub(r"['\"^]", "", row.get("lemma", ""))
                src = row.get("src", "")
                upos = row.get("upostag", "")
                codlem = row.get("codlem", "")
                etiqueta_src = {"D": "Du Cange medieval", "O": "Onomasticon", "F": "Lessico Intellettuale"}.get(src, "LEMLAT 3.0")
                if src in ("D", "O", "F") or upos == "PROPN":
                    afegir_variant(lem_net, lem_net, f"LEMLAT ({etiqueta_src})", f"{upos} | {codlem}")

    ruta_an = trobar_fitxer("analysis.tsv")
    if ruta_an:
        with open(ruta_an, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                p = line.strip().split("\t")
                if len(p) >= 3:
                    afegir_variant(p[0], p[2], "Lemlat medieval", p[3] if len(p) > 3 else "")

    ruta_lex = trobar_fitxer("lexemes.csv")
    ruta_frm = trobar_fitxer("forms.csv")
    if ruta_lex and ruta_frm:
        lex_map = {}
        with open(ruta_lex, "r", encoding="utf-8", errors="ignore") as f:
            next(f)
            for line in f:
                c = line.strip().split(",")
                if len(c) >= 2:
                    lex_map[c[0]] = c[1]
        with open(ruta_frm, "r", encoding="utf-8", errors="ignore") as f:
            next(f)
            for line in f:
                c = line.strip().split(",")
                if len(c) >= 5:
                    l_can = lex_map.get(c[1], "")
                    det = f"{c[2]} | seg: {c[4]}" if c[4] != "nan" else c[2]
                    afegir_variant(c[3], l_can, "PrinParLat arcaic", det)

    cur.executemany("INSERT INTO variants_hist VALUES (?, ?, ?, ?, ?)", rows_hist)
    print(f"   -> {len(rows_hist):,} variants històriques i onomàstiques inserides.")
    rows_hist.clear()
    vistos_hist.clear()

    # --------------------------------------------------------------------------
    # 5. FAMÍLIES LÈXIQUES I DERIVACIÓ
    # --------------------------------------------------------------------------
    print("5/6. Indexant famílies lèxiques i relacions derivatives...")
    families_dict = defaultdict(set)

    ruta_dg = trobar_fitxer("dGroups.tsv")
    if ruta_dg:
        with open(ruta_dg, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                p = line.strip().split("\t")
                if len(p) >= 6:
                    lema_d = normalitzar_text(p[0].replace('"', "").split("/")[0])
                    for m in p[5].split(","):
                        if m.strip():
                            families_dict[lema_d].add(m.strip())

    ruta_der = trobar_fitxer("lat.derivations")
    if ruta_der:
        with open(ruta_der, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                p = line.strip().split("\t")
                if len(p) >= 4:
                    base_d = normalitzar_text(p[0])
                    der_word = p[1].strip()
                    afix = p[3].strip()
                    if base_d and der_word:
                        families_dict[base_d].add(f"{der_word} ({afix})")

    rows_fam = [(k, ", ".join(sorted(v))) for k, v in families_dict.items() if k and v]
    cur.executemany("INSERT INTO families VALUES (?, ?)", rows_fam)
    print(f"   -> {len(rows_fam):,} famílies lèxiques indexades.")
    families_dict.clear()
    rows_fam.clear()

    # --------------------------------------------------------------------------
    # 6. SINÒNIMS I MATISOS SEMÀNTICS (Popma 1865)
    # --------------------------------------------------------------------------
    print("6/6. Indexant contrastos de sinònims (Popma, 1865)...")
    count_sin = 0
    ruta_popma = trobar_fitxer_per_patro("popma", ".json")
    if ruta_popma:
        with open(ruta_popma, "r", encoding="utf-8") as f:
            for item in json.load(f):
                clau_p = normalitzar_text(item.get("key", ""))
                contr = ", ".join(item.get("contrasted_terms", []))
                sins = ", ".join(item.get("synonyms", []))
                grec = ", ".join(item.get("greek_equivalents", []))
                nota = item.get("main_notes", "")
                if clau_p and (contr or sins):
                    cur.execute(
                        "INSERT OR REPLACE INTO sinonims VALUES (?, ?, ?, ?, ?)",
                        (clau_p, contr, sins, grec, nota)
                    )
                    count_sin += 1
    print(f"   -> {count_sin:,} articles de sinònims indexats.")

    # --------------------------------------------------------------------------
    # ÍNDEXS ESSENCIALS I COMPACTACIÓ
    # --------------------------------------------------------------------------
    print("Creant índexs B-Tree i compactant la base de dades...")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_formes_clean ON formes(forma_clean);")
    cur.execute("CREATE INDEX idx_formes_lema ON formes(lema);")
    cur.execute("CREATE INDEX idx_glosses_clau_lang ON glosses(clau_clean, lang);")
    cur.execute("CREATE INDEX idx_ls_clean ON diccionari_ls(lema_clean);")
    cur.execute("CREATE INDEX idx_variants_clean ON variants_hist(forma_clean);")

    conn.commit()
    cur.execute("VACUUM;")
    cur.execute("ANALYZE;")
    conn.close()

    mida_mb = os.path.getsize(DB_FILE) / (1024 * 1024)
    print(f"\n✓ Base de dades '{DB_FILE}' generada correctament ({mida_mb:.2f} MB).")


if __name__ == "__main__":
    principal()
