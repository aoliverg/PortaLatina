# generarCorpus.py
# -*- coding: utf-8 -*-
import os
import re
import json
import sqlite3
import unicodedata
from collections import defaultdict

CORPUS_DB = "corpus.db"
DIRS_CERCA = [".", "dades", "data", "corpus"]

# Catàleg base d'identificadors PHI (Perseus / Packard Humanities Institute)
CATALEG_PHI_BASE = {
    "phi0119.phi001": ("Plautus", "Amphitruo"),
    "phi0119.phi002": ("Plautus", "Asinaria"),
    "phi0119.phi003": ("Plautus", "Aulularia"),
    "phi0119.phi004": ("Plautus", "Bacchides"),
    "phi0119.phi005": ("Plautus", "Captivi"),
    "phi0119.phi006": ("Plautus", "Casina"),
    "phi0119.phi007": ("Plautus", "Cistellaria"),
    "phi0119.phi008": ("Plautus", "Curculio"),
    "phi0119.phi009": ("Plautus", "Epidicus"),
    "phi0119.phi010": ("Plautus", "Menaechmi"),
    "phi0119.phi011": ("Plautus", "Mercator"),
    "phi0119.phi012": ("Plautus", "Miles Gloriosus"),
    "phi0119.phi013": ("Plautus", "Mostellaria"),
    "phi0119.phi014": ("Plautus", "Persa"),
    "phi0119.phi015": ("Plautus", "Poenulus"),
    "phi0119.phi016": ("Plautus", "Pseudolus"),
    "phi0119.phi017": ("Plautus", "Rudens"),
    "phi0119.phi018": ("Plautus", "Stichus"),
    "phi0119.phi019": ("Plautus", "Trinummus"),
    "phi0119.phi020": ("Plautus", "Truculentus"),
    "phi0134": ("Terentius", "Comoediae"),
    "phi0448": ("Caesar", "Commentarii"),
    "phi0472": ("Catullus", "Carmina"),
    "phi0474": ("Cicero", "Opera"),
    "phi0550": ("Lucretius", "De Rerum Natura"),
    "phi0631": ("Sallustius", "Opera"),
    "phi0690": ("Vergilius", "Opera"),
    "phi0893": ("Horatius", "Opera"),
    "phi0914": ("Livius", "Ab Urbe Condita"),
    "phi0959": ("Ovidius", "Opera"),
    "phi0975": ("Phaedrus", "Fabulae"),
    "phi1017": ("Seneca", "Opera"),
    "phi1294": ("Martialis", "Epigrammata"),
    "phi1348": ("Suetonius", "De Vita Caesarum"),
    "phi1351": ("Tacitus", "Opera"),
}


def normalitzar_text(text: str) -> str:
    """Elimina diacrítics, converteix v->u, j->i i passa a minúscules per a FTS5."""
    if not isinstance(text, str):
        return ""
    nfkd = unicodedata.normalize("NFKD", text.strip())
    net = "".join(c for c in nfkd if not unicodedata.combining(c))
    return (
        net.lower()
        .replace("v", "u")
        .replace("j", "i")
        .replace("†", "")
        .strip()
    )


def clau_comparacio(text: str) -> str:
    """Normalitza text i espais/puntuació per detectar si una frase ja és dins el paral·lel."""
    t = normalitzar_text(text)
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def formatar_obra(work_id: str, cataleg_extra: dict) -> str:
    """Converteix un work_id (ex. phi0119.phi001) en 'Plautus, Amphitruo'."""
    if work_id in cataleg_extra:
        return cataleg_extra[work_id]
    if work_id in CATALEG_PHI_BASE:
        autor, obra = CATALEG_PHI_BASE[work_id]
        return f"{autor}, {obra}"
    prefix = work_id.split(".")[0]
    if prefix in CATALEG_PHI_BASE:
        autor, _ = CATALEG_PHI_BASE[prefix]
        return f"{autor} ({work_id})"
    return work_id


def trobar_fitxers_jsonl() -> tuple[list[str], list[str]]:
    """Detecta fitxers JSONL prioritzant la segmentació per oracions (*_seg.jsonl)."""
    mono_files = []
    para_files = []
    for d in DIRS_CERCA:
        if not os.path.isdir(d):
            continue
        fitxers = sorted(fn for fn in os.listdir(d) if fn.lower().endswith(".jsonl"))
        # Si existeixen fitxers *_seg.jsonl, filtrem només aquests per no barrejar doc/par/seg
        seg_fitxers = [fn for fn in fitxers if "_seg" in fn.lower()]
        candidats = seg_fitxers if seg_fitxers else fitxers

        for fn in candidats:
            ruta = os.path.join(d, fn)
            try:
                with open(ruta, "r", encoding="utf-8") as f:
                    primera = f.readline().strip()
                    if not primera:
                        continue
                    obj = json.loads(primera)
                    if "src_text" in obj and "tgt_text" in obj:
                        para_files.append(ruta)
                    elif "text" in obj and "work_id" in obj:
                        mono_files.append(ruta)
            except Exception:
                continue
    return mono_files, para_files


def carregar_cataleg_extra() -> dict:
    """Carrega un diccionari opcional work_id -> 'Autor, Obra' si existeix."""
    for d in DIRS_CERCA:
        for nom in ("cataleg_obres.json", "works_catalog.json", "phi_works.json"):
            ruta = os.path.join(d, nom)
            if os.path.exists(ruta):
                try:
                    with open(ruta, "r", encoding="utf-8") as f:
                        return json.load(f)
                except Exception:
                    pass
    return {}


def principal():
    mono_files, para_files = trobar_fitxers_jsonl()
    if not mono_files and not para_files:
        print("⚠ No s'han trobat fitxers .jsonl al directori actual ni a 'dades/'.")
        return

    cataleg_extra = carregar_cataleg_extra()

    if os.path.exists(CORPUS_DB):
        os.remove(CORPUS_DB)

    conn = sqlite3.connect(CORPUS_DB)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode = OFF;")
    cur.execute("PRAGMA synchronous = OFF;")

    cur.execute("""
        CREATE TABLE cites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            work_id TEXT NOT NULL,
            obra_titol TEXT NOT NULL,
            ref TEXT NOT NULL,
            text_lat TEXT NOT NULL,
            text_eng TEXT DEFAULT '',
            score REAL DEFAULT 0.0
        );
    """)
    cur.execute("""
        CREATE VIRTUAL TABLE cites_fts USING fts5(
            text_clean,
            content='cites',
            content_rowid='id',
            tokenize='unicode61'
        );
    """)

    rows_cites = []
    vistos_paral_lel = set()
    corpus_paral_lel_per_obra = defaultdict(list)

    # 1. INDEXEM PRIMER EL CORPUS PARAL·LEL (té prioritat absoluta perquè inclou traducció)
    for ruta_p in para_files:
        print(f"1/2. Indexant corpus paral·lel: {ruta_p}...")
        with open(ruta_p, "r", encoding="utf-8") as f:
            for linia in f:
                linia = linia.strip()
                if not linia:
                    continue
                try:
                    obj = json.loads(linia)
                    wid = obj.get("work_id", "").strip()
                    ref = obj.get("ref", "").strip()
                    src = obj.get("src_text", "").strip()
                    tgt = obj.get("tgt_text", "").strip()
                    score = float(obj.get("score", 0.0))

                    if not wid or not src or src == "—":
                        continue

                    clau_txt = clau_comparacio(src)
                    if not clau_txt or (wid, clau_txt) in vistos_paral_lel:
                        continue

                    vistos_paral_lel.add((wid, clau_txt))
                    corpus_paral_lel_per_obra[wid].append(clau_txt)

                    obra_nom = formatar_obra(wid, cataleg_extra)
                    rows_cites.append((wid, obra_nom, ref, src, tgt, score))
                except Exception:
                    continue

    # Construïm un bloc de text per obra per comprovar si una frase ja hi és
    bloc_text_paral_lel = {
        wid: " || ".join(frases) for wid, frases in corpus_paral_lel_per_obra.items()
    }
    corpus_paral_lel_per_obra.clear()
    n_paral_lel = len(rows_cites)
    print(f"   -> {n_paral_lel:,} passatges paral·lels indexats.")

    # 2. INDEXEM NOMÉS LES ORACIONS DEL MONOLINGÜE QUE NO SÓN AL PARAL·LEL
    n_mono_afegits = 0
    n_mono_descartats = 0
    vistos_mono = set()

    for ruta_m in mono_files:
        print(f"2/2. Completant amb passatges exclusius del monolingüe: {ruta_m}...")
        with open(ruta_m, "r", encoding="utf-8") as f:
            for linia in f:
                linia = linia.strip()
                if not linia:
                    continue
                try:
                    obj = json.loads(linia)
                    wid = obj.get("work_id", "").strip()
                    ref = obj.get("ref", "").strip()
                    txt = obj.get("text", "").strip()

                    if not wid or not txt or txt == "—":
                        continue

                    clau_txt = clau_comparacio(txt)
                    if not clau_txt:
                        continue

                    # Si ja existeix exactament o forma part d'un segment paral·lel fusionat, la saltem
                    bloc_obra = bloc_text_paral_lel.get(wid, "")
                    if (wid, clau_txt) in vistos_paral_lel or (bloc_obra and clau_txt in bloc_obra):
                        n_mono_descartats += 1
                        continue

                    if (wid, clau_txt) in vistos_mono:
                        continue
                    vistos_mono.add((wid, clau_txt))

                    obra_nom = formatar_obra(wid, cataleg_extra)
                    rows_cites.append((wid, obra_nom, ref, txt, "", 0.0))
                    n_mono_afegits += 1
                except Exception:
                    continue

    print(
        f"   -> {n_mono_afegits:,} passatges monolingües exclusius afegits "
        f"({n_mono_descartats:,} duplicats o ja presents al paral·lel descartats)."
    )

    cur.executemany(
        "INSERT INTO cites (work_id, obra_titol, ref, text_lat, text_eng, score) VALUES (?, ?, ?, ?, ?, ?)",
        rows_cites
    )
    print("Construint índex FTS5 i compactant...")

    cur.execute("SELECT id, text_lat FROM cites;")
    fts_rows = [(r[0], normalitzar_text(r[1])) for r in cur.fetchall()]
    cur.executemany("INSERT INTO cites_fts (rowid, text_clean) VALUES (?, ?)", fts_rows)

    cur.execute("CREATE INDEX idx_cites_work ON cites(work_id);")
    cur.execute("INSERT INTO cites_fts(cites_fts) VALUES('optimize');")
    conn.commit()
    conn.isolation_level = None
    cur.execute("VACUUM;")
    conn.close()

    mida_mb = os.path.getsize(CORPUS_DB) / (1024 * 1024)
    print(f"\n✓ Base de dades de corpus '{CORPUS_DB}' generada correctament ({mida_mb:.2f} MB).")


if __name__ == "__main__":
    principal()
