# extensions_portalatina.py
# -*- coding: utf-8 -*-
import os
import sys

def _obtenir_ruta_db(nom_fitxer: str = "diccionari.db") -> str:
    """Resol la ruta de diccionari.db compatible amb Python i PyInstaller."""
    ruta_cwd = os.path.abspath(nom_fitxer)
    if os.path.exists(ruta_cwd):
        return ruta_cwd
    if getattr(sys, "frozen", False):
        dir_base = os.path.dirname(os.path.abspath(sys.executable))
        ruta_base = os.path.join(dir_base, nom_fitxer)
        if os.path.exists(ruta_base):
            return ruta_base
        if hasattr(sys, "_MEIPASS"):
            ruta_rec = os.path.join(sys._MEIPASS, nom_fitxer)
            if os.path.exists(ruta_rec):
                return ruta_rec
        return ruta_base
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), nom_fitxer)

DB_FILE = _obtenir_ruta_db("diccionari.db")
import re
import sqlite3
import unicodedata
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QRadioButton, QButtonGroup,
    QLabel, QTextBrowser, QComboBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction


def _ruta_bd(nom: str) -> str:
    import __main__
    fn = getattr(__main__, "resoldre_ruta_fitxer", None)
    if callable(fn):
        return fn(nom, preferir_extern=True)
    return nom


def _tr(clau: str, *args) -> str:
    """Crida la funció global tr() del mòdul principal si està carregada."""
    import __main__
    fn_tr = getattr(__main__, "tr", None)
    if callable(fn_tr):
        return fn_tr(clau, *args)
    return clau


def norm_cerca(text: str) -> str:
    """Normalitza text (sense accents/màcrons, minúscules, v->u, j->i)."""
    if not isinstance(text, str):
        return ""
    nfkd = unicodedata.normalize("NFKD", text.strip())
    net = "".join(c for c in nfkd if not unicodedata.combining(c))
    return net.lower().replace("v", "u").replace("j", "i").strip()


def norm_glossa(text: str) -> str:
    """Normalitza text en llengües modernes (sense accents, minúscules) per a cerca inversa."""
    if not isinstance(text, str):
        return ""
    nfkd = unicodedata.normalize("NFKD", text.strip())
    net = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", net.lower()).strip()


def assegurar_index_invers(conn: sqlite3.Connection):
    """Crea una taula auxiliar indexada per a cerques inverses (ca/es/en -> llatí) si no existeix."""
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='glosses_inverses';")
    if cur.fetchone():
        return

    cur.execute("""
        CREATE TABLE glosses_inverses (
            clau_clean TEXT NOT NULL,
            lang TEXT NOT NULL,
            pos TEXT NOT NULL,
            glossa_clean TEXT NOT NULL
        );
    """)
    cur.execute("PRAGMA table_info(glosses);")
    cols = {r[1] for r in cur.fetchall()}
    if "lang" in cols:
        cur.execute("SELECT clau_clean, lang, pos, glossa FROM glosses;")
        rows = [(r[0], r[1], r[2], norm_glossa(r[3])) for r in cur.fetchall() if r[0] and r[3]]
    else:
        cur.execute("SELECT clau_clean, pos, glossa FROM glosses;")
        rows = [(r[0], "en", r[1], norm_glossa(r[2])) for r in cur.fetchall() if r[0] and r[2]]

    cur.executemany("INSERT INTO glosses_inverses VALUES (?, ?, ?, ?);", rows)
    cur.execute("CREATE INDEX idx_glosses_inv_lang ON glosses_inverses(lang, glossa_clean);")
    conn.commit()


import re

import re
import sqlite3
from collections import defaultdict
import unicodedata

def normalitzar_text(text: str) -> str:
    """Elimina macrons, accents i breus; converteix v->u, j->i i passa a minúscules."""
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


import re
import sqlite3
from collections import defaultdict

def cercar_lemes_per_traduccio(text_cercat: str, lang: str, limit: int = 12) -> list[str]:
    """Cerca inversa estricta NOMÉS als diccionaris fiables (Kaikki i Collatinus)."""
    q = normalitzar_text(text_cercat)
    if not q:
        return []

    patro_paraula = re.compile(rf"\b{re.escape(q)}\b")

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    # Filtre estricte: NOMÉS Kaikki i Collatinus (ignora Whitaker, py-words, etc.)
    cur.execute(
        "SELECT clau_clean, glossa, font FROM glosses WHERE lang = ? AND font IN ('Kaikki', 'Collatinus');",
        (lang,)
    )
    candidats = defaultdict(int)

    for lema_raw, glossa_raw, font in cur.fetchall():
        lema_clean = normalitzar_text(re.sub(r"\d+$", "", lema_raw))
        if not lema_clean:
            continue

        glossa_norm = normalitzar_text(glossa_raw)
        if q not in glossa_norm:
            continue
        if not patro_paraula.search(glossa_norm):
            continue

        parts = [p.strip() for p in re.split(r"[;,·/()]", glossa_norm) if p.strip()]

        if glossa_norm == q:
            puntuacio = 10000          # Coincidència exacta de tota la glossa
        elif parts and parts[0] == q:
            puntuacio = 7000           # Primer equivalent directe
        elif q in parts:
            puntuacio = 5000           # Equivalent directe secundari
        else:
            # Si no és una coincidència directa d'accepció, la descartem per evitar soroll
            continue

        if puntuacio > candidats[lema_clean]:
            candidats[lema_clean] = puntuacio

    if not candidats:
        conn.close()
        return []

    # Recuperem el 'lema' real amb màcrons/v de la taula 'formes'
    placeholders = ",".join("?" for _ in candidats)
    cur.execute(
        f"SELECT lema, forma_clean, tag, MAX(freq) FROM formes WHERE forma_clean IN ({placeholders}) GROUP BY lema, forma_clean;",
        list(candidats.keys())
    )
    mapa_lema_real = {}
    freqs = defaultdict(int)
    millor_prioritat_lema = defaultdict(lambda: -1)

    for lema_real, f_clean, tag_f, f_val in cur.fetchall():
        lema_real_clean = normalitzar_text(lema_real)
        f_val_num = f_val or 0

        es_lema_exacte = 1 if lema_real_clean == f_clean else 0
        es_no_ptcp = 0 if ("PTCP" in (tag_f or "") or "V.PTCP" in (tag_f or "")) else 1
        prioritat = (es_lema_exacte * 10) + (es_no_ptcp * 5)

        if (
            f_clean not in mapa_lema_real
            or prioritat > millor_prioritat_lema[f_clean]
            or (prioritat == millor_prioritat_lema[f_clean] and f_val_num > freqs[f_clean])
        ):
            mapa_lema_real[f_clean] = lema_real
            millor_prioritat_lema[f_clean] = prioritat

        if f_val_num > freqs[f_clean]:
            freqs[f_clean] = f_val_num

    # Ordenem només els que tenen lema real a 'formes' (o si no, el net)
    for lema_clean in list(candidats.keys()):
        if lema_clean in mapa_lema_real:
            candidats[lema_clean] += min(499, freqs.get(lema_clean, 0) // 10)
        else:
            del candidats[lema_clean]

    top_clean = [
        lema_c for lema_c, _ in sorted(candidats.items(), key=lambda x: -x[1])[:limit]
    ]
    resultats = []
    vistos = set()
    for lc in top_clean:
        l_final = mapa_lema_real[lc]
        if l_final not in vistos:
            vistos.add(l_final)
            resultats.append(l_final)

    conn.close()
    return resultats
    
def _trobar_layout_widget(layout_arrel, widget_objectiu):
    """Cerca recursivament el sub-layout exacte que conté widget_objectiu."""
    if layout_arrel is None:
        return None
    if layout_arrel.indexOf(widget_objectiu) >= 0:
        return layout_arrel
    for i in range(layout_arrel.count()):
        item = layout_arrel.itemAt(i)
        if item and item.layout():
            trobat = _trobar_layout_widget(item.layout(), widget_objectiu)
            if trobat is not None:
                return trobat
    return None


class GestorExemplesCorpus:
    """Gestiona la cerca d'exemples reals a corpus.db per lema o per forma exacta."""

    def __init__(self, app):
        self.app = app
        self.ultim_terme = ""
        self.ultims_lemes = []
        self.ultimes_formes_per_lema = {}

        self.tab_widget = QWidget()
        layout = QVBoxLayout(self.tab_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        barra_opcions = QHBoxLayout()
        self.lbl_mode = QLabel(_tr("ex.scope.label"))
        self.rb_lema = QRadioButton(_tr("ex.scope.lemma"))
        self.rb_forma = QRadioButton(_tr("ex.scope.form"))
        self.rb_lema.setChecked(True)

        self.grup_mode = QButtonGroup(self.tab_widget)
        self.grup_mode.addButton(self.rb_lema)
        self.grup_mode.addButton(self.rb_forma)

        self.rb_lema.toggled.connect(self.actualitzar_vista)

        barra_opcions.addWidget(self.lbl_mode)
        barra_opcions.addWidget(self.rb_lema)
        barra_opcions.addWidget(self.rb_forma)
        barra_opcions.addStretch()

        self.browser_exemples = QTextBrowser()
        self.browser_exemples.setOpenExternalLinks(False)

        layout.addLayout(barra_opcions)
        layout.addWidget(self.browser_exemples)

    def retraduir(self):
        self.lbl_mode.setText(_tr("ex.scope.label"))
        self.rb_lema.setText(_tr("ex.scope.lemma"))
        self.rb_forma.setText(_tr("ex.scope.form"))
        self.actualitzar_vista()

    def establir_context(self, terme: str, lemes: list[str], lemes_formes: dict):
        self.ultim_terme = terme
        self.ultims_lemes = lemes
        self.ultimes_formes_per_lema = lemes_formes
        self.actualitzar_vista()

    def _ressaltar_html(self, text: str, formes_set: set[str]) -> str:
        def _rep(m):
            mot = m.group(0)
            if norm_cerca(mot) in formes_set:
                return (
                    f"<span style='background-color:#fff3cd;color:#664d03;"
                    f"font-weight:bold;padding:0 3px;border-radius:3px;'>{mot}</span>"
                )
            return mot

        return re.sub(r"[A-Za-zĀāĒēĪīŌōŪūȲȳĂăĔĕĬĭŎŏŬŭ]+", _rep, text)

    def actualitzar_vista(self):
        corpus_db = _ruta_bd("corpus.db")
        if not os.path.exists(corpus_db):
            self.browser_exemples.setHtml(
                "<div style='padding:15px;font-family:Segoe UI,sans-serif;color:#856404;"
                "background:#fff3cd;border:1px solid #ffeeba;border-radius:6px;'>"
                f"{_tr('ex.db.missing')}"
                "</div>"
            )
            return

        if not self.ultim_terme:
            return

        per_lema = self.rb_lema.isChecked()
        formes_cerca = set()

        if per_lema and self.ultims_lemes:
            for l in self.ultims_lemes[:4]:
                formes_cerca.add(norm_cerca(l))
                for f, _ in self.ultimes_formes_per_lema.get(l, []):
                    fn = norm_cerca(f)
                    if fn and fn.isalpha():
                        formes_cerca.add(fn)
        else:
            formes_cerca.add(norm_cerca(self.ultim_terme))

        formes_llista = sorted(f for f in formes_cerca if len(f) >= 1)[:90]
        if not formes_llista:
            return

        query_fts = " OR ".join(f'"{f}"' for f in formes_llista)

        try:
            conn = sqlite3.connect(corpus_db)
            cur = conn.cursor()
            cur.execute("""
                SELECT c.obra_titol, c.ref, c.text_lat, c.text_eng, c.score
                FROM cites_fts f
                JOIN cites c ON c.id = f.rowid
                WHERE cites_fts MATCH ?
                ORDER BY (CASE WHEN c.text_eng != '' THEN 1 ELSE 0 END) DESC, c.score DESC
                LIMIT 60;
            """, (query_fts,))
            files = cur.fetchall()
            conn.close()
        except Exception as e:
            self.browser_exemples.setHtml(f"<p style='color:red;'>Error corpus.db: {e}</p>")
            return

        abast_txt = (
            _tr("ex.scope.lemma.short", len(formes_llista))
            if per_lema else _tr("ex.scope.form.short", self.ultim_terme)
        )
        html = (
            "<div style='font-family:Segoe UI,Arial,sans-serif;padding:10px;line-height:1.55;'>"
            f"<h3 style='color:#1f2328;border-bottom:2px solid #0969da;padding-bottom:6px;'>"
            f"{_tr('ex.title', self.ultim_terme, abast_txt, len(files))}</h3>"
        )
        plain_lines = [_tr("ex.export.header", self.ultim_terme, abast_txt) + "\n"]
        latex_lines = [f"\\section*{{{_tr('ex.latex.title')}: \\textit{{{self.ultim_terme}}}}}"]

        if not files:
            html += f"<p style='color:#6c757d;'><i>{_tr('ex.notfound')}</i></p>"
        else:
            for idx, (obra, ref, lat, eng, score) in enumerate(files, 1):
                lat_fmt = self._ressaltar_html(lat, formes_cerca)
                html += (
                    "<div style='margin-bottom:14px;padding:10px 12px;background:#f8f9fa;"
                    "border-left:3px solid #0d6efd;border-radius:4px;'>"
                    f"<div style='font-size:12.5px;color:#0a58ca;font-weight:bold;margin-bottom:4px;'>"
                    f"{idx}. {obra} <span style='color:#6c757d;font-weight:normal;'>({ref})</span></div>"
                    f"<div style='font-size:14.5px;color:#212529;font-family:Georgia,serif;'>{lat_fmt}</div>"
                )
                plain_lines.append(f"{idx}. {obra} ({ref})\n   LAT: {lat}")
                latex_lines.append(f"\\begin{{quote}}\n\\textbf{{{obra}}} ({ref}): \\textit{{{lat}}}")

                if eng:
                    html += (
                        f"<div style='margin-top:5px;font-size:13px;color:#495057;font-style:italic;'>"
                        f"➔ {eng}</div>"
                    )
                    plain_lines.append(f"   ENG: {eng}")
                    latex_lines.append(f"\\\\\n«{eng}»")
                latex_lines.append("\\end{quote}")
                html += "</div>"

        html += "</div>"
        self.browser_exemples.setHtml(html)
        self.app.export_exemples = {
            "plain": "\n".join(plain_lines),
            "latex": "\n".join(latex_lines),
        }


def instal_lar_extensions(app):
    """
    Connecta a la instància principal de DiccionariLatinApp:
      1. Selector d'idioma de cerca (Llatí / Català / Castellà / Anglès)
      2. Pestanya 'Exemples d'ús' (corpus.db)
      3. Selecció/doble clic de paraules en qualsevol pestanya -> cerca instantània
      4. Actualització automàtica d'idioma en canviar la llengua de la interfície
    """
    # 1. Selector d'idioma d'entrada inserit dins del QHBoxLayout exacte de input_cerca
    app.combo_lang_cerca = QComboBox()
    app.combo_lang_cerca.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
    app.combo_lang_cerca.setStyleSheet("padding: 5px 8px; font-size: 13px; font-weight: 600;")
    for codi in ("la", "ca", "es", "en"):
        app.combo_lang_cerca.addItem(_tr(f"search.lang.{codi}"), codi)
    app.combo_lang_cerca.setToolTip(_tr("search.lang.tooltip"))

    layout_fila_cerca = _trobar_layout_widget(app.layout(), app.input_cerca)
    if layout_fila_cerca is not None:
        idx_input = layout_fila_cerca.indexOf(app.input_cerca)
        layout_fila_cerca.insertWidget(idx_input, app.combo_lang_cerca)

    # 2. Nova pestanya "Exemples d'ús"
    app.export_exemples = {"plain": "", "latex": ""}
    app.gestor_exemples = GestorExemplesCorpus(app)
    pos_tab = min(3, app.tabs.count())
    app.tabs.insertTab(pos_tab, app.gestor_exemples.tab_widget, _tr("tab.exemples"))

    # 3. Enganxem la retraducció de la UI quan l'usuari canvia l'idioma superior
    def _retraducir_extensions():
        idx_tab = app.tabs.indexOf(app.gestor_exemples.tab_widget)
        if idx_tab >= 0:
            app.tabs.setTabText(idx_tab, _tr("tab.exemples"))
        for i, codi in enumerate(("la", "ca", "es", "en")):
            app.combo_lang_cerca.setItemText(i, _tr(f"search.lang.{codi}"))
        app.combo_lang_cerca.setToolTip(_tr("search.lang.tooltip"))
        app.gestor_exemples.retraduir()

    orig_fn = getattr(app, "retradueix_interficie", None)
    if callable(orig_fn):
        def _wrapped(*args, **kwargs):
            res = orig_fn(*args, **kwargs)
            _retraducir_extensions()
            return res
        app.retradueix_interficie = _wrapped

    # 4. Selecció de paraula en qualsevol QTextBrowser -> cercar al diccionari
    def _cercar_mot_seleccionat(mot_raw: str):
        mot = re.sub(
            r"^[^A-Za-zĀāĒēĪīŌōŪūȲȳĂăĔĕĬĭŎŏŬŭ]+|[^A-Za-zĀāĒēĪīŌōŪūȲȳĂăĔĕĬĭŎŏŬŭ]+$",
            "",
            mot_raw.strip()
        )
        if len(mot) < 2 or not any(c.isalpha() for c in mot):
            return
        app.combo_lang_cerca.setCurrentIndex(0)
        app.input_cerca.setText(mot)
        app.mostrar_informacio(mot)

    def _connectar_browser(browser: QTextBrowser):
        orig_double_click = browser.mouseDoubleClickEvent

        def _on_double_click(event):
            orig_double_click(event)
            cursor = browser.textCursor()
            sel = cursor.selectedText().strip()
            if sel and " " not in sel:
                QTimer.singleShot(10, lambda: _cercar_mot_seleccionat(sel))

        browser.mouseDoubleClickEvent = _on_double_click

        browser.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        def _on_context_menu(pos):
            menu = browser.createStandardContextMenu()
            sel = browser.textCursor().selectedText().strip()
            if sel and len(sel.split()) == 1:
                act = QAction(_tr("ex.ctx.search", sel), menu)
                act.triggered.connect(lambda: _cercar_mot_seleccionat(sel))
                menu.insertAction(menu.actions()[0] if menu.actions() else None, act)
                menu.insertSeparator(menu.actions()[1])
            menu.exec(browser.mapToGlobal(pos))

        browser.customContextMenuRequested.connect(_on_context_menu)

    for attr_name in (
        "browser_info", "browser_flexio", "browser_perseus",
        "browser_oracio", "browser_traduccio"
    ):
        br = getattr(app, attr_name, None)
        if isinstance(br, QTextBrowser):
            _connectar_browser(br)
    _connectar_browser(app.gestor_exemples.browser_exemples)
