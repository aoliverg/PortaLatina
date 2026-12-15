# generarCLOSED.py
# -*- coding: utf-8 -*-
import os
import unicodedata
from collections import defaultdict

DIRS_CERCA = [".", "dades", "data", "recursos"]
OUTPUT_FILE = os.path.join("dades", "lat.closed") if os.path.isdir("dades") else "lat.closed"


def trobar_fitxer(nom: str) -> str | None:
    for d in DIRS_CERCA:
        ruta = os.path.join(d, nom)
        if os.path.exists(ruta):
            return ruta
    return None


def normalitzar(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.strip())
    net = "".join(c for c in nfkd if not unicodedata.combining(c))
    return net.lower().replace("v", "u").replace("j", "i").strip()


# ==============================================================================
# PLANTILLES DE FLEXIÓ NOMINAL I PRONOMINAL
# ==============================================================================
def declinar_1a_2a(arrel: str, es_er: bool = False, nom_masc: str = "", voc_masc: str = "") -> list:
    """Declina adjectius i participis de 1a classe (bonus, -a, -um / liber / pulcher)."""
    nm = nom_masc if es_er else arrel + "us"
    vm = voc_masc if voc_masc else (nom_masc if es_er else arrel + "e")
    return [
        (nm, "SG;NOM;MASC"), (vm, "SG;VOC;MASC"), (arrel + "um", "SG;ACC;MASC"),
        (arrel + "ī", "SG;GEN;MASC"), (arrel + "ō", "SG;DAT;MASC"), (arrel + "ō", "SG;ABL;MASC"),
        (arrel + "a", "SG;NOM;FEM"), (arrel + "a", "SG;VOC;FEM"), (arrel + "am", "SG;ACC;FEM"),
        (arrel + "ae", "SG;GEN;FEM"), (arrel + "ae", "SG;DAT;FEM"), (arrel + "ā", "SG;ABL;FEM"),
        (arrel + "um", "SG;NOM;NEUT"), (arrel + "um", "SG;VOC;NEUT"), (arrel + "um", "SG;ACC;NEUT"),
        (arrel + "ī", "SG;GEN;NEUT"), (arrel + "ō", "SG;DAT;NEUT"), (arrel + "ō", "SG;ABL;NEUT"),
        (arrel + "ī", "PL;NOM;MASC"), (arrel + "ī", "PL;VOC;MASC"), (arrel + "ōs", "PL;ACC;MASC"),
        (arrel + "ōrum", "PL;GEN;MASC"), (arrel + "īs", "PL;DAT;MASC"), (arrel + "īs", "PL;ABL;MASC"),
        (arrel + "ae", "PL;NOM;FEM"), (arrel + "ae", "PL;VOC;FEM"), (arrel + "ās", "PL;ACC;FEM"),
        (arrel + "ārum", "PL;GEN;FEM"), (arrel + "īs", "PL;DAT;FEM"), (arrel + "īs", "PL;ABL;FEM"),
        (arrel + "a", "PL;NOM;NEUT"), (arrel + "a", "PL;VOC;NEUT"), (arrel + "a", "PL;ACC;NEUT"),
        (arrel + "ōrum", "PL;GEN;NEUT"), (arrel + "īs", "PL;DAT;NEUT"), (arrel + "īs", "PL;ABL;NEUT"),
    ]


def declinar_1a_2a_plural(arrel: str) -> list:
    """Declina adjectius i numerals que només tenen plural (centenae, distributius)."""
    return [
        (arrel + "ī", "PL;NOM;MASC"), (arrel + "ī", "PL;VOC;MASC"), (arrel + "ōs", "PL;ACC;MASC"),
        (arrel + "ōrum", "PL;GEN;MASC"), (arrel + "īs", "PL;DAT;MASC"), (arrel + "īs", "PL;ABL;MASC"),
        (arrel + "ae", "PL;NOM;FEM"), (arrel + "ae", "PL;VOC;FEM"), (arrel + "ās", "PL;ACC;FEM"),
        (arrel + "ārum", "PL;GEN;FEM"), (arrel + "īs", "PL;DAT;FEM"), (arrel + "īs", "PL;ABL;FEM"),
        (arrel + "a", "PL;NOM;NEUT"), (arrel + "a", "PL;VOC;NEUT"), (arrel + "a", "PL;ACC;NEUT"),
        (arrel + "ōrum", "PL;GEN;NEUT"), (arrel + "īs", "PL;DAT;NEUT"), (arrel + "īs", "PL;ABL;NEUT"),
    ]


def declinar_3a_2term(arrel: str) -> list:
    """Declina adjectius de 2a classe de 2 terminacions (tipus fortis, -e / qualis, -e)."""
    return [
        (arrel + "is", "SG;NOM;MASC+FEM"), (arrel + "is", "SG;VOC;MASC+FEM"),
        (arrel + "e", "SG;NOM;NEUT"), (arrel + "e", "SG;VOC;NEUT"),
        (arrel + "em", "SG;ACC;MASC+FEM"), (arrel + "e", "SG;ACC;NEUT"),
        (arrel + "is", "SG;GEN;MASC+FEM+NEUT"), (arrel + "ī", "SG;DAT;MASC+FEM+NEUT"),
        (arrel + "ī", "SG;ABL;MASC+FEM+NEUT"), (arrel + "e", "SG;ABL;MASC+FEM+NEUT"),
        (arrel + "ēs", "PL;NOM;MASC+FEM"), (arrel + "ēs", "PL;VOC;MASC+FEM"),
        (arrel + "ia", "PL;NOM;NEUT"), (arrel + "ia", "PL;VOC;NEUT"),
        (arrel + "ēs", "PL;ACC;MASC+FEM"), (arrel + "īs", "PL;ACC;MASC+FEM"),
        (arrel + "ia", "PL;ACC;NEUT"), (arrel + "ium", "PL;GEN;MASC+FEM+NEUT"),
        (arrel + "ibus", "PL;DAT;MASC+FEM+NEUT"), (arrel + "ibus", "PL;ABL;MASC+FEM+NEUT"),
    ]


def declinar_comparatiu(arrel: str) -> list:
    """Declina comparatius sintètics (tipus altior, altius; melior, melius - 3a cons.)."""
    return [
        (arrel + "ior", "SG;NOM;MASC+FEM"), (arrel + "ior", "SG;VOC;MASC+FEM"),
        (arrel + "ius", "SG;NOM;NEUT"), (arrel + "ius", "SG;VOC;NEUT"),
        (arrel + "iōrem", "SG;ACC;MASC+FEM"), (arrel + "ius", "SG;ACC;NEUT"),
        (arrel + "iōris", "SG;GEN;MASC+FEM+NEUT"), (arrel + "iōrī", "SG;DAT;MASC+FEM+NEUT"),
        (arrel + "iōre", "SG;ABL;MASC+FEM+NEUT"), (arrel + "iōrī", "SG;ABL;MASC+FEM+NEUT"),
        (arrel + "iōrēs", "PL;NOM;MASC+FEM"), (arrel + "iōrēs", "PL;VOC;MASC+FEM"),
        (arrel + "iōra", "PL;NOM;NEUT"), (arrel + "iōra", "PL;VOC;NEUT"),
        (arrel + "iōrēs", "PL;ACC;MASC+FEM"), (arrel + "iōra", "PL;ACC;NEUT"),
        (arrel + "iōrum", "PL;GEN;MASC+FEM+NEUT"),
        (arrel + "iōribus", "PL;DAT;MASC+FEM+NEUT"), (arrel + "iōribus", "PL;ABL;MASC+FEM+NEUT"),
    ]


def declinar_participi_present(nom_sg: str, arrel_nt: str) -> list:
    """Declina participis de present (tipus amans, amantis - 3a declinació tema en -i)."""
    return [
        (nom_sg, "SG;NOM;MASC+FEM+NEUT"), (nom_sg, "SG;VOC;MASC+FEM+NEUT"),
        (arrel_nt + "em", "SG;ACC;MASC+FEM"), (nom_sg, "SG;ACC;NEUT"),
        (arrel_nt + "is", "SG;GEN;MASC+FEM+NEUT"), (arrel_nt + "ī", "SG;DAT;MASC+FEM+NEUT"),
        (arrel_nt + "e", "SG;ABL;MASC+FEM+NEUT"), (arrel_nt + "ī", "SG;ABL;MASC+FEM+NEUT"),
        (arrel_nt + "ēs", "PL;NOM;MASC+FEM"), (arrel_nt + "ia", "PL;NOM;NEUT"),
        (arrel_nt + "ēs", "PL;VOC;MASC+FEM"), (arrel_nt + "ia", "PL;VOC;NEUT"),
        (arrel_nt + "ēs", "PL;ACC;MASC+FEM"), (arrel_nt + "īs", "PL;ACC;MASC+FEM"),
        (arrel_nt + "ia", "PL;ACC;NEUT"), (arrel_nt + "ium", "PL;GEN;MASC+FEM+NEUT"),
        (arrel_nt + "ibus", "PL;DAT;MASC+FEM+NEUT"), (arrel_nt + "ibus", "PL;ABL;MASC+FEM+NEUT"),
    ]


# ==============================================================================
# 1. PRONOMS, CORRELATIUS I ADJECTIUS PRONOMINALS
# ==============================================================================
def generar_pronoms() -> list:
    entrades = []

    def afegir(lema, pos, llista_formes):
        for forma, morf in llista_formes:
            entrades.append((lema, forma, f"{pos};{morf}"))

    # 1.1 Pronoms personals i reflexiu (amb -cum, -met i reduplicats)
    afegir("egō", "PRON", [
        ("egō", "SG;NOM"), ("egomet", "SG;NOM"), ("mē", "SG;ACC"), ("mēmet", "SG;ACC"), ("mēmē", "SG;ACC"),
        ("meī", "SG;GEN"), ("mihi", "SG;DAT"), ("mī", "SG;DAT"), ("mē", "SG;ABL"), ("mēcum", "SG;ABL"),
        ("nōs", "PL;NOM"), ("nōsmet", "PL;NOM"), ("nōs", "PL;ACC"), ("nostrum", "PL;GEN"), ("nostrī", "PL;GEN"),
        ("nōbīs", "PL;DAT"), ("nōbīs", "PL;ABL"), ("nōbīscum", "PL;ABL")
    ])
    afegir("tū", "PRON", [
        ("tū", "SG;NOM"), ("tūte", "SG;NOM"), ("tūtemet", "SG;NOM"), ("tē", "SG;ACC"), ("tēmet", "SG;ACC"), ("tētē", "SG;ACC"),
        ("tuī", "SG;GEN"), ("tibi", "SG;DAT"), ("tē", "SG;ABL"), ("tēcum", "SG;ABL"),
        ("vōs", "PL;NOM"), ("vōsmet", "PL;NOM"), ("vōs", "PL;ACC"), ("vestrum", "PL;GEN"), ("vestrī", "PL;GEN"),
        ("vōbīs", "PL;DAT"), ("vōbīs", "PL;ABL"), ("vōbīscum", "PL;ABL")
    ])
    afegir("suī", "PRON", [
        ("sē", "SG;ACC"), ("sēsē", "SG;ACC"), ("sēmet", "SG;ACC"), ("suī", "SG;GEN"), ("sibi", "SG;DAT"),
        ("sē", "SG;ABL"), ("sēsē", "SG;ABL"), ("sēcum", "SG;ABL"),
        ("sē", "PL;ACC"), ("sēsē", "PL;ACC"), ("suī", "PL;GEN"), ("sibi", "PL;DAT"),
        ("sē", "PL;ABL"), ("sēcum", "PL;ABL")
    ])

    # 1.2 Possessius (meus, tuus, suus, noster, vester, incloent -pte/-met)
    for lema_p, arrel_p, es_er, nm, vm in [
        ("meus", "me", False, "", "mī"),
        ("tuus", "tu", False, "", ""),
        ("suus", "su", False, "", ""),
        ("noster", "nostr", True, "noster", "noster"),
        ("vester", "vestr", True, "vester", "vester"),
    ]:
        formes_p = declinar_1a_2a(arrel_p, es_er, nm, vm)
        if lema_p == "meus":
            formes_p.extend([("meāpte", "SG;ABL;FEM"), ("meōpte", "SG;ABL;MASC+NEUT"), ("meōmet", "SG;ABL;MASC+NEUT")])
        elif lema_p == "tuus":
            formes_p.extend([("tuāpte", "SG;ABL;FEM"), ("tuōpte", "SG;ABL;MASC+NEUT"), ("tuīsmet", "PL;DAT+ABL;MASC+FEM+NEUT")])
        elif lema_p == "suus":
            formes_p.extend([("suāpte", "SG;ABL;FEM"), ("suōpte", "SG;ABL;MASC+NEUT"), ("suāmet", "SG;ABL;FEM")])
        afegir(lema_p, "ADJ;PRON", formes_p)

    # 1.3 Demostratius (hic, iste, ille, is, ipse, idem)
    afegir("hic", "PRON", [
        ("hic", "SG;NOM;MASC"), ("haec", "SG;NOM;FEM"), ("hoc", "SG;NOM;NEUT"),
        ("hunc", "SG;ACC;MASC"), ("hanc", "SG;ACC;FEM"), ("hoc", "SG;ACC;NEUT"),
        ("huius", "SG;GEN;MASC+FEM+NEUT"), ("huic", "SG;DAT;MASC+FEM+NEUT"),
        ("hōc", "SG;ABL;MASC"), ("hāc", "SG;ABL;FEM"), ("hōc", "SG;ABL;NEUT"),
        ("hī", "PL;NOM;MASC"), ("hae", "PL;NOM;FEM"), ("haec", "PL;NOM;NEUT"),
        ("hōs", "PL;ACC;MASC"), ("hās", "PL;ACC;FEM"), ("haec", "PL;ACC;NEUT"),
        ("hōrum", "PL;GEN;MASC+NEUT"), ("hārum", "PL;GEN;FEM"), ("hīs", "PL;DAT+ABL;MASC+FEM+NEUT")
    ])

    for lema_d, arrel_d, nom_m, nom_n in [
        ("iste", "ist", "iste", "istud"),
        ("ille", "ill", "ille", "illud"),
        ("ipse", "ips", "ipse", "ipsum")
    ]:
        afegir(lema_d, "PRON", [
            (nom_m, "SG;NOM;MASC"), (arrel_d + "a", "SG;NOM;FEM"), (nom_n, "SG;NOM;NEUT"),
            (arrel_d + "um", "SG;ACC;MASC"), (arrel_d + "am", "SG;ACC;FEM"), (nom_n, "SG;ACC;NEUT"),
            (arrel_d + "īus", "SG;GEN;MASC+FEM+NEUT"), (arrel_d + "ī", "SG;DAT;MASC+FEM+NEUT"),
            (arrel_d + "ō", "SG;ABL;MASC+NEUT"), (arrel_d + "ā", "SG;ABL;FEM"),
            (arrel_d + "ī", "PL;NOM;MASC"), (arrel_d + "ae", "PL;NOM;FEM"), (arrel_d + "a", "PL;NOM;NEUT"),
            (arrel_d + "ōs", "PL;ACC;MASC"), (arrel_d + "ās", "PL;ACC;FEM"), (arrel_d + "a", "PL;ACC;NEUT"),
            (arrel_d + "ōrum", "PL;GEN;MASC+NEUT"), (arrel_d + "ārum", "PL;GEN;FEM"),
            (arrel_d + "īs", "PL;DAT+ABL;MASC+FEM+NEUT")
        ])

    afegir("is", "PRON", [
        ("is", "SG;NOM;MASC"), ("ea", "SG;NOM;FEM"), ("id", "SG;NOM;NEUT"),
        ("eum", "SG;ACC;MASC"), ("eam", "SG;ACC;FEM"), ("id", "SG;ACC;NEUT"),
        ("eius", "SG;GEN;MASC+FEM+NEUT"), ("eī", "SG;DAT;MASC+FEM+NEUT"),
        ("eō", "SG;ABL;MASC+NEUT"), ("eā", "SG;ABL;FEM"),
        ("eī", "PL;NOM;MASC"), ("iī", "PL;NOM;MASC"), ("ī", "PL;NOM;MASC"),
        ("eae", "PL;NOM;FEM"), ("ea", "PL;NOM;NEUT"),
        ("eōs", "PL;ACC;MASC"), ("eās", "PL;ACC;FEM"), ("ea", "PL;ACC;NEUT"),
        ("eōrum", "PL;GEN;MASC+NEUT"), ("eārum", "PL;GEN;FEM"),
        ("eīs", "PL;DAT+ABL;MASC+FEM+NEUT"), ("iīs", "PL;DAT+ABL;MASC+FEM+NEUT"), ("īs", "PL;DAT+ABL;MASC+FEM+NEUT")
    ])

    afegir("īdem", "PRON", [
        ("īdem", "SG;NOM;MASC"), ("eadem", "SG;NOM;FEM"), ("idem", "SG;NOM;NEUT"),
        ("eundem", "SG;ACC;MASC"), ("eandem", "SG;ACC;FEM"), ("idem", "SG;ACC;NEUT"),
        ("eiusdem", "SG;GEN;MASC+FEM+NEUT"), ("eīdem", "SG;DAT;MASC+FEM+NEUT"),
        ("eōdem", "SG;ABL;MASC+NEUT"), ("eādem", "SG;ABL;FEM"),
        ("eīdem", "PL;NOM;MASC"), ("iīdem", "PL;NOM;MASC"), ("īdem", "PL;NOM;MASC"),
        ("eaedem", "PL;NOM;FEM"), ("eadem", "PL;NOM;NEUT"),
        ("eōsdem", "PL;ACC;MASC"), ("eāsdem", "PL;ACC;FEM"), ("eadem", "PL;ACC;NEUT"),
        ("eōrundem", "PL;GEN;MASC+NEUT"), ("eārundem", "PL;GEN;FEM"),
        ("eīsdem", "PL;DAT+ABL;MASC+FEM+NEUT"), ("iīsdem", "PL;DAT+ABL;MASC+FEM+NEUT"), ("īsdem", "PL;DAT+ABL;MASC+FEM+NEUT")
    ])

    # 1.4 Relatius, interrogatius i compostos indefinits de qui / quis
    base_qui = [
        ("quī", "SG;NOM;MASC"), ("quae", "SG;NOM;FEM"), ("quod", "SG;NOM;NEUT"),
        ("quem", "SG;ACC;MASC"), ("quam", "SG;ACC;FEM"), ("quod", "SG;ACC;NEUT"),
        ("cuius", "SG;GEN;MASC+FEM+NEUT"), ("cui", "SG;DAT;MASC+FEM+NEUT"),
        ("quō", "SG;ABL;MASC+NEUT"), ("quā", "SG;ABL;FEM"),
        ("quī", "PL;NOM;MASC"), ("quae", "PL;NOM;FEM"), ("quae", "PL;NOM;NEUT"),
        ("quōs", "PL;ACC;MASC"), ("quās", "PL;ACC;FEM"), ("quae", "PL;ACC;NEUT"),
        ("quōrum", "PL;GEN;MASC+NEUT"), ("quārum", "PL;GEN;FEM"),
        ("quibus", "PL;DAT+ABL;MASC+FEM+NEUT")
    ]
    afegir("quī", "PRON", base_qui + [("quīcum", "SG;ABL;MASC+FEM+NEUT"), ("quibuscum", "PL;DAT+ABL;MASC+FEM+NEUT")])

    afegir("quis", "PRON", base_qui + [
        ("quis", "SG;NOM;MASC+FEM"), ("qua", "SG;NOM;FEM"), ("quid", "SG;NOM+ACC;NEUT"), ("qua", "PL;NOM+ACC;NEUT")
    ])

    # Compostos amb sufix invariable
    for lema_c, sufix in [
        ("quīcumque", "cumque"), ("quisque", "que"), ("quispiam", "piam"),
        ("quisquam", "quam"), ("quīvīs", "vīs"), ("quīlibet", "libet"), ("quisnam", "nam")
    ]:
        formes_comp = []
        base_estesa = base_qui + [("quis", "SG;NOM;MASC+FEM"), ("quid", "SG;NOM+ACC;NEUT")]
        for f, m in base_estesa:
            if lema_c == "quīcumque" and f in ["quis", "quid"]:
                continue
            if lema_c in ["quisque", "quispiam", "quisquam", "quisnam"] and f == "quī" and "SG" in m:
                continue
            f_sense_macron = normalitzar(f).replace("u", "v") if f.startswith("qu") else f
            f_nova = f_sense_macron + sufix
            if f == "quid" and sufix == "quam":
                formes_comp.append(("quicquam", m))
            formes_comp.append((f_nova, m))
        afegir(lema_c, "PRON", formes_comp)

    # Compostos amb prefix (aliquis, ecquis, numquis)
    for lema_pref, pref in [("aliquis", "ali"), ("ecquis", "ec"), ("numquis", "num")]:
        afegir(lema_pref, "PRON", [
            (pref + "quis", "SG;NOM;MASC+FEM"), (pref + "quī", "SG;NOM;MASC"), (pref + "qua", "SG;NOM;FEM"),
            (pref + "quid", "SG;NOM+ACC;NEUT"), (pref + "quod", "SG;NOM+ACC;NEUT"),
            (pref + "quem", "SG;ACC;MASC"), (pref + "quam", "SG;ACC;FEM"),
            (pref + "cuius", "SG;GEN;MASC+FEM+NEUT"), (pref + "cui", "SG;DAT;MASC+FEM+NEUT"),
            (pref + "quō", "SG;ABL;MASC+NEUT"), (pref + "quā", "SG;ABL;FEM"),
            (pref + "quī", "PL;NOM;MASC"), (pref + "quae", "PL;NOM;FEM"), (pref + "qua", "PL;NOM+ACC;NEUT"),
            (pref + "quōs", "PL;ACC;MASC"), (pref + "quās", "PL;ACC;FEM"),
            (pref + "quōrum", "PL;GEN;MASC+NEUT"), (pref + "quārum", "PL;GEN;FEM"),
            (pref + "quibus", "PL;DAT+ABL;MASC+FEM+NEUT")
        ])

    # Quidam
    afegir("quīdam", "PRON", [
        ("quīdam", "SG;NOM;MASC"), ("quaedam", "SG;NOM;FEM"), ("quiddam", "SG;NOM+ACC;NEUT"), ("quoddam", "SG;NOM+ACC;NEUT"),
        ("quendam", "SG;ACC;MASC"), ("quandam", "SG;ACC;FEM"),
        ("cuiusdam", "SG;GEN;MASC+FEM+NEUT"), ("cuidam", "SG;DAT;MASC+FEM+NEUT"),
        ("quōdam", "SG;ABL;MASC+NEUT"), ("quādam", "SG;ABL;FEM"),
        ("quīdam", "PL;NOM;MASC"), ("quaedam", "PL;NOM;FEM"), ("quaedam", "PL;NOM+ACC;NEUT"),
        ("quōsdam", "PL;ACC;MASC"), ("quāsdam", "PL;ACC;FEM"),
        ("quōrundam", "PL;GEN;MASC+NEUT"), ("quārundam", "PL;GEN;FEM"),
        ("quibusdam", "PL;DAT+ABL;MASC+FEM+NEUT")
    ])

    # Quisquis
    afegir("quisquis", "PRON", [
        ("quisquis", "SG;NOM;MASC+FEM"), ("quidquid", "SG;NOM+ACC;NEUT"), ("quicquid", "SG;NOM+ACC;NEUT"),
        ("cuiuscuius", "SG;GEN;MASC+FEM+NEUT"), ("cuicui", "SG;DAT;MASC+FEM+NEUT"),
        ("quōquō", "SG;ABL;MASC+NEUT"), ("quāquā", "SG;ABL;FEM"), ("quibusquibus", "PL;DAT+ABL;MASC+FEM+NEUT")
    ])

    # Unusquisque (doble flexió simultània: unus + quisque)
    afegir("ūnusquisque", "PRON", [
        ("ūnusquisque", "SG;NOM;MASC"), ("ūnaquaeque", "SG;NOM;FEM"),
        ("ūnumquidque", "SG;NOM+ACC;NEUT"), ("ūnumquodque", "SG;NOM+ACC;NEUT"),
        ("ūnumquemque", "SG;ACC;MASC"), ("ūnamquamque", "SG;ACC;FEM"),
        ("ūnīuscuiusque", "SG;GEN;MASC+FEM+NEUT"), ("ūnicuiusque", "SG;GEN;MASC+FEM+NEUT"),
        ("ūnicuique", "SG;DAT;MASC+FEM+NEUT"),
        ("ūnōquōque", "SG;ABL;MASC+NEUT"), ("ūnāquāque", "SG;ABL;FEM")
    ])

    # 1.5 Adjectius pronominals (genitiu en -ius, datiu en -i)
    for lema_pr, arrel_pr, nom_m, nom_n, te_pl in [
        ("ūnus", "ūn", "ūnus", "ūnum", True),
        ("sōlus", "sōl", "sōlus", "sōlum", True),
        ("tōtus", "tōt", "tōtus", "tōtum", True),
        ("ūllus", "ūll", "ūllus", "ūllum", True),
        ("nūllus", "nūll", "nūllus", "nūllum", True),
        ("alius", "ali", "alius", "aliud", True),
        ("alter", "alter", "alter", "alterum", True),
        ("uter", "utr", "uter", "utrum", True),
        ("neuter", "neutr", "neuter", "neutrum", True)
    ]:
        f_list = [
            (nom_m, "SG;NOM;MASC"), (arrel_pr + "a", "SG;NOM;FEM"), (nom_n, "SG;NOM;NEUT"),
            (arrel_pr + "um", "SG;ACC;MASC"), (arrel_pr + "am", "SG;ACC;FEM"), (nom_n, "SG;ACC;NEUT"),
            (arrel_pr + "īus", "SG;GEN;MASC+FEM+NEUT"), (arrel_pr + "ī", "SG;DAT;MASC+FEM+NEUT"),
            (arrel_pr + "ō", "SG;ABL;MASC+NEUT"), (arrel_pr + "ā", "SG;ABL;FEM")
        ]
        if te_pl:
            f_list.extend([
                (arrel_pr + "ī", "PL;NOM;MASC"), (arrel_pr + "ae", "PL;NOM;FEM"), (arrel_pr + "a", "PL;NOM;NEUT"),
                (arrel_pr + "ōs", "PL;ACC;MASC"), (arrel_pr + "ās", "PL;ACC;FEM"), (arrel_pr + "a", "PL;ACC;NEUT"),
                (arrel_pr + "ōrum", "PL;GEN;MASC+NEUT"), (arrel_pr + "ārum", "PL;GEN;FEM"),
                (arrel_pr + "īs", "PL;DAT+ABL;MASC+FEM+NEUT")
            ])
        afegir(lema_pr, "PRON", f_list)

    # Compostos d'uter (uterque, utervis, uterlibet) i alteruter
    for lema_u, suf_u in [("uterque", "que"), ("utervīs", "vīs"), ("uterlibet", "libet")]:
        afegir(lema_u, "PRON", [
            ("uter" + suf_u, "SG;NOM;MASC"), ("utra" + suf_u, "SG;NOM;FEM"), ("utrum" + suf_u, "SG;NOM+ACC;NEUT"),
            ("utrum" + suf_u, "SG;ACC;MASC"), ("utram" + suf_u, "SG;ACC;FEM"),
            ("utrīus" + suf_u, "SG;GEN;MASC+FEM+NEUT"), ("utrī" + suf_u, "SG;DAT;MASC+FEM+NEUT"),
            ("utrō" + suf_u, "SG;ABL;MASC+NEUT"), ("utrā" + suf_u, "SG;ABL;FEM"),
            ("utrī" + suf_u, "PL;NOM;MASC"), ("utrae" + suf_u, "PL;NOM;FEM"), ("utra" + suf_u, "PL;NOM+ACC;NEUT"),
            ("utrōs" + suf_u, "PL;ACC;MASC"), ("utrās" + suf_u, "PL;ACC;FEM"),
            ("utrōrum" + suf_u, "PL;GEN;MASC+NEUT"), ("utrārum" + suf_u, "PL;GEN;FEM"),
            ("utrīs" + suf_u, "PL;DAT+ABL;MASC+FEM+NEUT")
        ])

    afegir("alteruter", "PRON", [
        ("alteruter", "SG;NOM;MASC"), ("alterutra", "SG;NOM;FEM"), ("alterutrum", "SG;NOM+ACC;NEUT"),
        ("alterutrum", "SG;ACC;MASC"), ("alterutram", "SG;ACC;FEM"),
        ("alterutrīus", "SG;GEN;MASC+FEM+NEUT"), ("alterutrī", "SG;DAT;MASC+FEM+NEUT"),
        ("alterutrō", "SG;ABL;MASC+NEUT"), ("alterutrā", "SG;ABL;FEM")
    ])

    # Negatius defectius (nemo, nihil, nihilum)
    afegir("nēmō", "PRON", [
        ("nēmō", "SG;NOM;MASC+FEM"), ("nēminem", "SG;ACC;MASC+FEM"),
        ("nēminis", "SG;GEN;MASC+FEM"), ("nēminī", "SG;DAT;MASC+FEM"), ("nēmine", "SG;ABL;MASC+FEM")
    ])
    afegir("nihil", "PRON", [
        ("nihil", "SG;NOM+ACC;NEUT"), ("nīl", "SG;NOM+ACC;NEUT"),
        ("nihilum", "SG;NOM+ACC;NEUT"), ("nihilī", "SG;GEN;NEUT"), ("nihilō", "SG;DAT+ABL;NEUT")
    ])

    # 1.6 Correlatius (talis/qualis, tantus/quantus, tot/quot)
    for lema_q, arrel_q in [("tālis", "tāl"), ("quālis", "quāl")]:
        afegir(lema_q, "ADJ;PRON", declinar_3a_2term(arrel_q))
    for lema_qc, suf_qc in [("quāliscumque", "cumque"), ("quālislibet", "libet")]:
        afegir(lema_qc, "ADJ;PRON", [(f + suf_qc, m) for f, m in declinar_3a_2term("qual")])

    for lema_t, arrel_t in [("tantus", "tant"), ("quantus", "quant")]:
        afegir(lema_t, "ADJ;PRON", declinar_1a_2a(arrel_t))
    for lema_tc, suf_tc in [("quantuscumque", "cumque"), ("quantuslibet", "libet")]:
        afegir(lema_tc, "ADJ;PRON", [(f + suf_tc, m) for f, m in declinar_1a_2a("quant")])

    for inv_corr in ["tot", "quot", "quotquot", "quotcumque", "aliquot"]:
        afegir(inv_corr, "PRON", [(inv_corr, "PL;NOM+ACC+GEN+DAT+ABL;MASC+FEM+NEUT")])

    return entrades


# ==============================================================================
# 2. SISTEMA COMPLET DELS NUMERALS (Cardinals, Ordinals, Distributius, Adverbis)
# ==============================================================================
def generar_numerals() -> list:
    entrades = []

    def afegir(lema, pos, llista_formes):
        for forma, morf in llista_formes:
            entrades.append((lema, forma, f"{pos};{morf}"))

    # Duals i unitats declinables
    afegir("duo", "NUM", [
        ("duo", "PL;NOM;MASC+NEUT"), ("duae", "PL;NOM;FEM"),
        ("duōs", "PL;ACC;MASC"), ("duo", "PL;ACC;MASC+NEUT"), ("duās", "PL;ACC;FEM"),
        ("duōrum", "PL;GEN;MASC+NEUT"), ("duārum", "PL;GEN;FEM"),
        ("duōbus", "PL;DAT+ABL;MASC+NEUT"), ("duābus", "PL;DAT+ABL;FEM")
    ])
    afegir("ambō", "NUM", [
        ("ambō", "PL;NOM;MASC+NEUT"), ("ambae", "PL;NOM;FEM"),
        ("ambōs", "PL;ACC;MASC"), ("ambō", "PL;ACC;MASC+NEUT"), ("ambās", "PL;ACC;FEM"),
        ("ambōrum", "PL;GEN;MASC+NEUT"), ("ambārum", "PL;GEN;FEM"),
        ("ambōbus", "PL;DAT+ABL;MASC+NEUT"), ("ambābus", "PL;DAT+ABL;FEM")
    ])
    afegir("trēs", "NUM", [
        ("trēs", "PL;NOM+ACC;MASC+FEM"), ("tria", "PL;NOM+ACC;NEUT"),
        ("trium", "PL;GEN;MASC+FEM+NEUT"), ("tribus", "PL;DAT+ABL;MASC+FEM+NEUT")
    ])
    afegir("mīlle", "NUM", [
        ("mīlle", "SG;NOM+ACC+GEN+DAT+ABL;MASC+FEM+NEUT"),
        ("mīlia", "PL;NOM+VOC+ACC;NEUT"), ("mīllia", "PL;NOM+VOC+ACC;NEUT"),
        ("mīlium", "PL;GEN;NEUT"), ("mīllium", "PL;GEN;NEUT"),
        ("mīlibus", "PL;DAT+ABL;NEUT"), ("mīllibus", "PL;DAT+ABL;NEUT")
    ])

    # Centenes declinables (200 - 900)
    for cent_lema, cent_arrel in [
        ("ducentī", "ducent"), ("trecentī", "trecent"), ("quadringentī", "quadringent"),
        ("quīngentī", "quīngent"), ("sescentī", "sescent"), ("septingentī", "septingent"),
        ("octingentī", "octingent"), ("nōngentī", "nōngent")
    ]:
        afegir(cent_lema, "NUM", declinar_1a_2a_plural(cent_arrel))

    # Cardinals indeclinables (4 - 100)
    cardinals_inv = [
        "quattuor", "quīnque", "sex", "septem", "octō", "novem", "decem",
        "ūndecim", "duodecim", "tredecim", "quattuordecim", "quīndecim",
        "sēdecim", "septendecim", "duodēvīgintī", "ūndēvīgintī",
        "vīgintī", "trīgintā", "quadrāgintā", "quīnquāgintā",
        "sexāgintā", "septuāgintā", "octōgintā", "nōnāgintā", "centum"
    ]
    for c_inv in cardinals_inv:
        afegir(c_inv, "NUM", [(c_inv, "PL;NOM+ACC+GEN+DAT+ABL;MASC+FEM+NEUT")])

    # Ordinals (1r - 1000è)
    ordinals = [
        ("prīmus", "prīm"), ("secundus", "secund"), ("tertius", "terti"),
        ("quārtus", "quārt"), ("quīntus", "quīnt"), ("sextus", "sext"),
        ("septimus", "septim"), ("octāvus", "octāv"), ("nōnus", "nōn"),
        ("decimus", "decim"), ("ūndecimus", "ūndecim"), ("duodecimus", "duodecim"),
        ("duodēvīcēsimus", "duodēvīcēsim"), ("ūndēvīcēsimus", "ūndēvīcēsim"),
        ("vīcēsimus", "vīcēsim"), ("trīcēsimus", "trīcēsim"),
        ("quadrāgēsimus", "quadrāgēsim"), ("quīnquāgēsimus", "quīnquāgēsim"),
        ("sexāgēsimus", "sexāgēsim"), ("septuāgēsimus", "septuāgēsim"),
        ("octōgēsimus", "octōgēsim"), ("nōnāgēsimus", "nōnāgēsim"),
        ("centēsimus", "centēsim"), ("mīllēsimus", "mīllēsim")
    ]
    for ord_lema, ord_arrel in ordinals:
        afegir(ord_lema, "ADJ;NUM", declinar_1a_2a(ord_arrel))

    # Distributius (singuli, bini, terni...)
    distributius = [
        ("singulī", "singul"), ("bīnī", "bīn"), ("ternī", "tern"), ("trīnī", "trīn"),
        ("quaternī", "quatern"), ("quīnī", "quīn"), ("sēnī", "sēn"),
        ("septēnī", "septēn"), ("octōnī", "octōn"), ("novēnī", "novēn"),
        ("dēnī", "dēn"), ("vīcēnī", "vīcēn"), ("trīcēnī", "trīcēn"),
        ("centēnī", "centēn"), ("mīllēnī", "mīllēn")
    ]
    for dist_lema, dist_arrel in distributius:
        afegir(dist_lema, "ADJ;NUM", declinar_1a_2a_plural(dist_arrel))

    # Adverbis numerals
    adv_num = [
        "semel", "bis", "ter", "quater", "quīnquiēs", "sexiēs", "septiēs",
        "octiēs", "noviēs", "deciēs", "vīciēs", "trīciēs", "centiēs", "mīliēs"
    ]
    for adv_n in adv_num:
        afegir(adv_n, "ADV;NUM", [(adv_n, "INVAR")])

    return entrades


# ==============================================================================
# 3. VERBS IRREGULARS, COMPOSTOS DE SUM, DEFECTIUS I IMPERSONALS
# ==============================================================================
def generar_verbs_irregulars_i_defectius() -> list:
    entrades = []

    def afegir(lema, llista_formes):
        for forma, morf in llista_formes:
            entrades.append((lema, forma, f"V;{morf}"))

    def conjugar_tema_perfet(lema: str, tema_pfv: str):
        pers_pfv = [("ī", "1;SG"), ("istī", "2;SG"), ("it", "3;SG"), ("imus", "1;PL"), ("istis", "2;PL"), ("ērunt", "3;PL"), ("ēre", "3;PL")]
        pers_gen = [("m", "1;SG"), ("s", "2;SG"), ("t", "3;SG"), ("mus", "1;PL"), ("tis", "2;PL"), ("nt", "3;PL")]
        pers_fut = [("ō", "1;SG"), ("is", "2;SG"), ("it", "3;SG"), ("imus", "1;PL"), ("itis", "2;PL"), ("int", "3;PL")]
        pers_sbj = [("m", "1;SG"), ("s", "2;SG"), ("t", "3;SG"), ("mus", "1;PL"), ("tis", "2;PL"), ("nt", "3;PL")]

        for d, p in pers_pfv:
            afegir(lema, [(tema_pfv + d, f"IND;PFV;ACT;{p}")])
        for d, p in pers_gen:
            afegir(lema, [(tema_pfv + "era" + d, f"IND;PRF;ACT;{p}")])
        for d, p in pers_fut:
            afegir(lema, [(tema_pfv + "er" + d, f"IND;FUT;PRF;ACT;{p}")])
        for d, p in pers_sbj:
            afegir(lema, [(tema_pfv + "eri" + d, f"SBJV;PFV;ACT;{p}")])
            afegir(lema, [(tema_pfv + "isse" + d, f"SBJV;PRF;ACT;{p}")])
        afegir(lema, [(tema_pfv + "isse", "NFIN;PFV;ACT")])

    # 3.1 SUM i els seus 11 compostos (absum, adsum, desum, insum, intersum, obsum, possum, praesum, prosum, subsum, supersum)
    compostos_sum = [
        ("sum", "", "", "fu", True),
        ("absum", "ab", "ab", "āfu", True),
        ("adsum", "ad", "ad", "adfu", False),
        ("dēsum", "dē", "dē", "dēfu", False),
        ("īnsum", "īn", "īn", "īnfu", False),
        ("intersum", "inter", "inter", "interfu", False),
        ("obsum", "ob", "ob", "obfu", False),
        ("praesum", "prae", "prae", "praefu", True),
        ("prōsum", "prō", "prōd", "prōfu", False),
        ("subsum", "sub", "sub", "", False),
        ("supersum", "super", "super", "superfu", False),
    ]
    for lema_s, pref_c, pref_v, tema_pfv, te_ptcp_prs in compostos_sum:
        afegir(lema_s, [
            (pref_c + "sum", "IND;PRS;ACT;1;SG"), (pref_v + "es", "IND;PRS;ACT;2;SG"),
            (pref_v + "est", "IND;PRS;ACT;3;SG"), (pref_c + "sumus", "IND;PRS;ACT;1;PL"),
            (pref_v + "estis", "IND;PRS;ACT;2;PL"), (pref_c + "sunt", "IND;PRS;ACT;3;PL"),
            (pref_v + "eram", "IND;IPFV;ACT;1;SG"), (pref_v + "erās", "IND;IPFV;ACT;2;SG"),
            (pref_v + "erat", "IND;IPFV;ACT;3;SG"), (pref_v + "erāmus", "IND;IPFV;ACT;1;PL"),
            (pref_v + "erātis", "IND;IPFV;ACT;2;PL"), (pref_v + "erant", "IND;IPFV;ACT;3;PL"),
            (pref_v + "erō", "IND;FUT;ACT;1;SG"), (pref_v + "eris", "IND;FUT;ACT;2;SG"),
            (pref_v + "erit", "IND;FUT;ACT;3;SG"), (pref_v + "erimus", "IND;FUT;ACT;1;PL"),
            (pref_v + "eritis", "IND;FUT;ACT;2;PL"), (pref_v + "erunt", "IND;FUT;ACT;3;PL"),
            (pref_c + "sim", "SBJV;PRS;ACT;1;SG"), (pref_c + "sīs", "SBJV;PRS;ACT;2;SG"),
            (pref_c + "sit", "SBJV;PRS;ACT;3;SG"), (pref_c + "sīmus", "SBJV;PRS;ACT;1;PL"),
            (pref_c + "sītis", "SBJV;PRS;ACT;2;PL"), (pref_c + "sint", "SBJV;PRS;ACT;3;PL"),
            (pref_v + "essem", "SBJV;IPFV;ACT;1;SG"), (pref_v + "essēs", "SBJV;IPFV;ACT;2;SG"),
            (pref_v + "esset", "SBJV;IPFV;ACT;3;SG"), (pref_v + "essēmus", "SBJV;IPFV;ACT;1;PL"),
            (pref_v + "essētis", "SBJV;IPFV;ACT;2;PL"), (pref_v + "essent", "SBJV;IPFV;ACT;3;PL"),
            (pref_v + "es", "IMP;PRS;ACT;2;SG"), (pref_v + "este", "IMP;PRS;ACT;2;PL"),
            (pref_v + "estō", "IMP;FUT;ACT;2;SG"), (pref_v + "estō", "IMP;FUT;ACT;3;SG"),
            (pref_v + "estōte", "IMP;FUT;ACT;2;PL"), (pref_c + "suntō", "IMP;FUT;ACT;3;PL"),
            (pref_v + "esse", "NFIN;PRS;ACT"),
        ])
        if tema_pfv:
            conjugar_tema_perfet(lema_s, tema_pfv)
            afegir(lema_s, [(pref_c + "fore", "NFIN;FUT;ACT")])
        if lema_s == "sum":
            afegir("sum", [
                ("forem", "SBJV;IPFV;ACT;1;SG"), ("forēs", "SBJV;IPFV;ACT;2;SG"), ("foret", "SBJV;IPFV;ACT;3;SG"),
                ("forēmus", "SBJV;IPFV;ACT;1;PL"), ("forētis", "SBJV;IPFV;ACT;2;PL"), ("forent", "SBJV;IPFV;ACT;3;PL"),
            ])
            for f_dec, m_dec in declinar_1a_2a("futūr"):
                entrades.append(("sum", f_dec, f"V;V.PTCP;FUT;ACT;{m_dec}"))
        if te_ptcp_prs and lema_s != "sum":
            nom_p = "absēns" if lema_s == "absum" else "praesēns"
            arr_p = "absent" if lema_s == "absum" else "praesent"
            for f_dec, m_dec in declinar_participi_present(nom_p, arr_p):
                entrades.append((lema_s, f_dec, f"V;V.PTCP;PRS;ACT;{m_dec}"))

    # 3.2 POSSUM (pot- + sum)
    afegir("possum", [
        ("possum", "IND;PRS;ACT;1;SG"), ("potes", "IND;PRS;ACT;2;SG"), ("potest", "IND;PRS;ACT;3;SG"),
        ("possumus", "IND;PRS;ACT;1;PL"), ("potestis", "IND;PRS;ACT;2;PL"), ("possunt", "IND;PRS;ACT;3;PL"),
        ("poteram", "IND;IPFV;ACT;1;SG"), ("poterās", "IND;IPFV;ACT;2;SG"), ("poterat", "IND;IPFV;ACT;3;SG"),
        ("poterāmus", "IND;IPFV;ACT;1;PL"), ("poterātis", "IND;IPFV;ACT;2;PL"), ("poterant", "IND;IPFV;ACT;3;PL"),
        ("poterō", "IND;FUT;ACT;1;SG"), ("poteris", "IND;FUT;ACT;2;SG"), ("poterit", "IND;FUT;ACT;3;SG"),
        ("poterimus", "IND;FUT;ACT;1;PL"), ("poteritis", "IND;FUT;ACT;2;PL"), ("poterunt", "IND;FUT;ACT;3;PL"),
        ("possim", "SBJV;PRS;ACT;1;SG"), ("possīs", "SBJV;PRS;ACT;2;SG"), ("possit", "SBJV;PRS;ACT;3;SG"),
        ("possīmus", "SBJV;PRS;ACT;1;PL"), ("possītis", "SBJV;PRS;ACT;2;PL"), ("possint", "SBJV;PRS;ACT;3;PL"),
        ("possem", "SBJV;IPFV;ACT;1;SG"), ("possēs", "SBJV;IPFV;ACT;2;SG"), ("posset", "SBJV;IPFV;ACT;3;SG"),
        ("possēmus", "SBJV;IPFV;ACT;1;PL"), ("possētis", "SBJV;IPFV;ACT;2;PL"), ("possent", "SBJV;IPFV;ACT;3;PL"),
        ("posse", "NFIN;PRS;ACT"),
    ])
    conjugar_tema_perfet("possum", "potu")

    # 3.3 VOLO, NOLO, MALO
    afegir("volō", [
        ("volō", "IND;PRS;ACT;1;SG"), ("vīs", "IND;PRS;ACT;2;SG"), ("vult", "IND;PRS;ACT;3;SG"),
        ("volumus", "IND;PRS;ACT;1;PL"), ("vultis", "IND;PRS;ACT;2;PL"), ("volunt", "IND;PRS;ACT;3;PL"),
        ("volēbam", "IND;IPFV;ACT;1;SG"), ("volēbās", "IND;IPFV;ACT;2;SG"), ("volēbat", "IND;IPFV;ACT;3;SG"),
        ("volēbāmus", "IND;IPFV;ACT;1;PL"), ("volēbātis", "IND;IPFV;ACT;2;PL"), ("volēbant", "IND;IPFV;ACT;3;PL"),
        ("volam", "IND;FUT;ACT;1;SG"), ("volēs", "IND;FUT;ACT;2;SG"), ("volet", "IND;FUT;ACT;3;SG"),
        ("volēmus", "IND;FUT;ACT;1;PL"), ("volētis", "IND;FUT;ACT;2;PL"), ("volent", "IND;FUT;ACT;3;PL"),
        ("velim", "SBJV;PRS;ACT;1;SG"), ("velīs", "SBJV;PRS;ACT;2;SG"), ("velit", "SBJV;PRS;ACT;3;SG"),
        ("velīmus", "SBJV;PRS;ACT;1;PL"), ("velītis", "SBJV;PRS;ACT;2;PL"), ("velint", "SBJV;PRS;ACT;3;PL"),
        ("vellem", "SBJV;IPFV;ACT;1;SG"), ("vellēs", "SBJV;IPFV;ACT;2;SG"), ("vellet", "SBJV;IPFV;ACT;3;SG"),
        ("vellēmus", "SBJV;IPFV;ACT;1;PL"), ("vellētis", "SBJV;IPFV;ACT;2;PL"), ("vellent", "SBJV;IPFV;ACT;3;PL"),
        ("velle", "NFIN;PRS;ACT"),
    ])
    conjugar_tema_perfet("volō", "volu")
    for f_dec, m_dec in declinar_participi_present("volēns", "volent"):
        entrades.append(("volō", f_dec, f"V;V.PTCP;PRS;ACT;{m_dec}"))

    afegir("nōlō", [
        ("nōlō", "IND;PRS;ACT;1;SG"), ("nōn vīs", "IND;PRS;ACT;2;SG"), ("nōn vult", "IND;PRS;ACT;3;SG"),
        ("nōlumus", "IND;PRS;ACT;1;PL"), ("nōn vultis", "IND;PRS;ACT;2;PL"), ("nōlunt", "IND;PRS;ACT;3;PL"),
        ("nōlēbam", "IND;IPFV;ACT;1;SG"), ("nōlēbās", "IND;IPFV;ACT;2;SG"), ("nōlēbat", "IND;IPFV;ACT;3;SG"),
        ("nōlēbāmus", "IND;IPFV;ACT;1;PL"), ("nōlēbātis", "IND;IPFV;ACT;2;PL"), ("nōlēbant", "IND;IPFV;ACT;3;PL"),
        ("nōlam", "IND;FUT;ACT;1;SG"), ("nōlēs", "IND;FUT;ACT;2;SG"), ("nōlet", "IND;FUT;ACT;3;SG"),
        ("nōlēmus", "IND;FUT;ACT;1;PL"), ("nōlētis", "IND;FUT;ACT;2;PL"), ("nōlent", "IND;FUT;ACT;3;PL"),
        ("nōlim", "SBJV;PRS;ACT;1;SG"), ("nōlīs", "SBJV;PRS;ACT;2;SG"), ("nōlit", "SBJV;PRS;ACT;3;SG"),
        ("nōlīmus", "SBJV;PRS;ACT;1;PL"), ("nōlītis", "SBJV;PRS;ACT;2;PL"), ("nōlint", "SBJV;PRS;ACT;3;PL"),
        ("nōllem", "SBJV;IPFV;ACT;1;SG"), ("nōllēs", "SBJV;IPFV;ACT;2;SG"), ("nōllet", "SBJV;IPFV;ACT;3;SG"),
        ("nōllēmus", "SBJV;IPFV;ACT;1;PL"), ("nōllētis", "SBJV;IPFV;ACT;2;PL"), ("nōllent", "SBJV;IPFV;ACT;3;PL"),
        ("nōlī", "IMP;PRS;ACT;2;SG"), ("nōlīte", "IMP;PRS;ACT;2;PL"),
        ("nōlītō", "IMP;FUT;ACT;2;SG"), ("nōlītō", "IMP;FUT;ACT;3;SG"),
        ("nōlītōte", "IMP;FUT;ACT;2;PL"), ("nōluntō", "IMP;FUT;ACT;3;PL"),
        ("nōlle", "NFIN;PRS;ACT"),
    ])
    conjugar_tema_perfet("nōlō", "nōlu")
    for f_dec, m_dec in declinar_participi_present("nōlēns", "nōlent"):
        entrades.append(("nōlō", f_dec, f"V;V.PTCP;PRS;ACT;{m_dec}"))

    afegir("mālō", [
        ("mālō", "IND;PRS;ACT;1;SG"), ("māvīs", "IND;PRS;ACT;2;SG"), ("māvult", "IND;PRS;ACT;3;SG"),
        ("mālumus", "IND;PRS;ACT;1;PL"), ("māvultis", "IND;PRS;ACT;2;PL"), ("mālunt", "IND;PRS;ACT;3;PL"),
        ("mālēbam", "IND;IPFV;ACT;1;SG"), ("mālēbās", "IND;IPFV;ACT;2;SG"), ("mālēbat", "IND;IPFV;ACT;3;SG"),
        ("mālēbāmus", "IND;IPFV;ACT;1;PL"), ("mālēbātis", "IND;IPFV;ACT;2;PL"), ("mālēbant", "IND;IPFV;ACT;3;PL"),
        ("mālam", "IND;FUT;ACT;1;SG"), ("mālēs", "IND;FUT;ACT;2;SG"), ("mālet", "IND;FUT;ACT;3;SG"),
        ("mālēmus", "IND;FUT;ACT;1;PL"), ("mālētis", "IND;FUT;ACT;2;PL"), ("mālent", "IND;FUT;ACT;3;PL"),
        ("mālim", "SBJV;PRS;ACT;1;SG"), ("mālīs", "SBJV;PRS;ACT;2;SG"), ("mālit", "SBJV;PRS;ACT;3;SG"),
        ("mālīmus", "SBJV;PRS;ACT;1;PL"), ("mālītis", "SBJV;PRS;ACT;2;PL"), ("mālint", "SBJV;PRS;ACT;3;PL"),
        ("māllem", "SBJV;IPFV;ACT;1;SG"), ("māllēs", "SBJV;IPFV;ACT;2;SG"), ("māllet", "SBJV;IPFV;ACT;3;SG"),
        ("māllēmus", "SBJV;IPFV;ACT;1;PL"), ("māllētis", "SBJV;IPFV;ACT;2;PL"), ("māllent", "SBJV;IPFV;ACT;3;PL"),
        ("mālle", "NFIN;PRS;ACT"),
    ])
    conjugar_tema_perfet("mālō", "mālu")

    # 3.4 FERO (activa i passiva)
    afegir("ferō", [
        ("ferō", "IND;PRS;ACT;1;SG"), ("fers", "IND;PRS;ACT;2;SG"), ("fert", "IND;PRS;ACT;3;SG"),
        ("ferimus", "IND;PRS;ACT;1;PL"), ("fertis", "IND;PRS;ACT;2;PL"), ("ferunt", "IND;PRS;ACT;3;PL"),
        ("ferēbam", "IND;IPFV;ACT;1;SG"), ("ferēbās", "IND;IPFV;ACT;2;SG"), ("ferēbat", "IND;IPFV;ACT;3;SG"),
        ("ferēbāmus", "IND;IPFV;ACT;1;PL"), ("ferēbātis", "IND;IPFV;ACT;2;PL"), ("ferēbant", "IND;IPFV;ACT;3;PL"),
        ("feram", "IND;FUT;ACT;1;SG"), ("ferēs", "IND;FUT;ACT;2;SG"), ("feret", "IND;FUT;ACT;3;SG"),
        ("ferēmus", "IND;FUT;ACT;1;PL"), ("ferētis", "IND;FUT;ACT;2;PL"), ("ferent", "IND;FUT;ACT;3;PL"),
        ("feram", "SBJV;PRS;ACT;1;SG"), ("ferās", "SBJV;PRS;ACT;2;SG"), ("ferat", "SBJV;PRS;ACT;3;SG"),
        ("ferāmus", "SBJV;PRS;ACT;1;PL"), ("ferātis", "SBJV;PRS;ACT;2;PL"), ("ferant", "SBJV;PRS;ACT;3;PL"),
        ("ferrem", "SBJV;IPFV;ACT;1;SG"), ("ferrēs", "SBJV;IPFV;ACT;2;SG"), ("ferret", "SBJV;IPFV;ACT;3;SG"),
        ("ferrēmus", "SBJV;IPFV;ACT;1;PL"), ("ferrētis", "SBJV;IPFV;ACT;2;PL"), ("ferrent", "SBJV;IPFV;ACT;3;PL"),
        ("fer", "IMP;PRS;ACT;2;SG"), ("ferte", "IMP;PRS;ACT;2;PL"),
        ("fertō", "IMP;FUT;ACT;2;SG"), ("fertō", "IMP;FUT;ACT;3;SG"), ("fertōte", "IMP;FUT;ACT;2;PL"), ("feruntō", "IMP;FUT;ACT;3;PL"),
        ("feror", "IND;PRS;PASS;1;SG"), ("ferris", "IND;PRS;PASS;2;SG"), ("ferre", "IND;PRS;PASS;2;SG"),
        ("fertur", "IND;PRS;PASS;3;SG"), ("ferimur", "IND;PRS;PASS;1;PL"), ("feriminī", "IND;PRS;PASS;2;PL"), ("feruntur", "IND;PRS;PASS;3;PL"),
        ("ferēbar", "IND;IPFV;PASS;1;SG"), ("ferēbāris", "IND;IPFV;PASS;2;SG"), ("ferēbātur", "IND;IPFV;PASS;3;SG"),
        ("ferēbāmur", "IND;IPFV;PASS;1;PL"), ("ferēbāminī", "IND;IPFV;PASS;2;PL"), ("ferēbantur", "IND;IPFV;PASS;3;PL"),
        ("ferar", "IND;FUT;PASS;1;SG"), ("ferēris", "IND;FUT;PASS;2;SG"), ("ferētur", "IND;FUT;PASS;3;SG"),
        ("ferēmur", "IND;FUT;PASS;1;PL"), ("ferēminī", "IND;FUT;PASS;2;PL"), ("ferentur", "IND;FUT;PASS;3;PL"),
        ("ferar", "SBJV;PRS;PASS;1;SG"), ("ferāris", "SBJV;PRS;PASS;2;SG"), ("ferātur", "SBJV;PRS;PASS;3;SG"),
        ("ferāmur", "SBJV;PRS;PASS;1;PL"), ("ferāminī", "SBJV;PRS;PASS;2;PL"), ("ferantur", "SBJV;PRS;PASS;3;PL"),
        ("ferrer", "SBJV;IPFV;PASS;1;SG"), ("ferrēris", "SBJV;IPFV;PASS;2;SG"), ("ferrētur", "SBJV;IPFV;PASS;3;SG"),
        ("ferrēmur", "SBJV;IPFV;PASS;1;PL"), ("ferrēminī", "SBJV;IPFV;PASS;2;PL"), ("ferrentur", "SBJV;IPFV;PASS;3;PL"),
        ("ferre", "NFIN;PRS;ACT"), ("ferrī", "NFIN;PRS;PASS"),
        ("lātum", "LGSPEC1;ACC"), ("lātū", "LGSPEC1;ABL"),
    ])
    conjugar_tema_perfet("ferō", "tul")
    for f_dec, m_dec in declinar_participi_present("ferēns", "ferent"):
        entrades.append(("ferō", f_dec, f"V;V.PTCP;PRS;ACT;{m_dec}"))
    for f_dec, m_dec in declinar_1a_2a("lāt"):
        entrades.append(("ferō", f_dec, f"V;V.PTCP;PFV;PASS;{m_dec}"))
    for f_dec, m_dec in declinar_1a_2a("lātūr"):
        entrades.append(("ferō", f_dec, f"V;V.PTCP;FUT;ACT;{m_dec}"))
    for f_dec, m_dec in declinar_1a_2a("ferend"):
        entrades.append(("ferō", f_dec, f"V;V.PTCP;FUT;PASS;{m_dec}"))

    # 3.5 EO, QUEO, NEQUEO
    afegir("eō", [
        ("eō", "IND;PRS;ACT;1;SG"), ("īs", "IND;PRS;ACT;2;SG"), ("it", "IND;PRS;ACT;3;SG"),
        ("īmus", "IND;PRS;ACT;1;PL"), ("ītis", "IND;PRS;ACT;2;PL"), ("eunt", "IND;PRS;ACT;3;PL"),
        ("ībam", "IND;IPFV;ACT;1;SG"), ("ībās", "IND;IPFV;ACT;2;SG"), ("ībat", "IND;IPFV;ACT;3;SG"),
        ("ībāmus", "IND;IPFV;ACT;1;PL"), ("ībātis", "IND;IPFV;ACT;2;PL"), ("ībant", "IND;IPFV;ACT;3;PL"),
        ("ībō", "IND;FUT;ACT;1;SG"), ("ībis", "IND;FUT;ACT;2;SG"), ("ībit", "IND;FUT;ACT;3;SG"),
        ("ībimus", "IND;FUT;ACT;1;PL"), ("ībitis", "IND;FUT;ACT;2;PL"), ("ībunt", "IND;FUT;ACT;3;PL"),
        ("eam", "SBJV;PRS;ACT;1;SG"), ("eās", "SBJV;PRS;ACT;2;SG"), ("eat", "SBJV;PRS;ACT;3;SG"),
        ("eāmus", "SBJV;PRS;ACT;1;PL"), ("eātis", "SBJV;PRS;ACT;2;PL"), ("eant", "SBJV;PRS;ACT;3;PL"),
        ("īrem", "SBJV;IPFV;ACT;1;SG"), ("īrēs", "SBJV;IPFV;ACT;2;SG"), ("īret", "SBJV;IPFV;ACT;3;SG"),
        ("īrēmus", "SBJV;IPFV;ACT;1;PL"), ("īrētis", "SBJV;IPFV;ACT;2;PL"), ("īrent", "SBJV;IPFV;ACT;3;PL"),
        ("ī", "IMP;PRS;ACT;2;SG"), ("īte", "IMP;PRS;ACT;2;PL"),
        ("ītō", "IMP;FUT;ACT;2;SG"), ("ītō", "IMP;FUT;ACT;3;SG"), ("ītōte", "IMP;FUT;ACT;2;PL"), ("euntō", "IMP;FUT;ACT;3;PL"),
        ("ītur", "IND;PRS;PASS;3;SG"), ("ībātur", "IND;IPFV;PASS;3;SG"), ("itum est", "IND;PFV;PASS;3;SG"),
        ("īre", "NFIN;PRS;ACT"), ("īrī", "NFIN;PRS;PASS"), ("īsse", "NFIN;PFV;ACT"), ("īvisse", "NFIN;PFV;ACT"),
        ("itum", "LGSPEC1;ACC"), ("itū", "LGSPEC1;ABL"),
        ("eundum", "V.MSDR;ACC"), ("eundī", "V.MSDR;GEN"), ("eundō", "V.MSDR;DAT"), ("eundō", "V.MSDR;ABL"),
    ])
    conjugar_tema_perfet("eō", "īv")
    conjugar_tema_perfet("eō", "i")
    for f_dec, m_dec in declinar_participi_present("iēns", "eunt"):
        entrades.append(("eō", f_dec, f"V;V.PTCP;PRS;ACT;{m_dec}"))
    for f_dec, m_dec in declinar_1a_2a("itūr"):
        entrades.append(("eō", f_dec, f"V;V.PTCP;FUT;ACT;{m_dec}"))

    # 3.6 FIO (pasiva de facio)
    afegir("fīō", [
        ("fīō", "IND;PRS;ACT;1;SG"), ("fīs", "IND;PRS;ACT;2;SG"), ("fit", "IND;PRS;ACT;3;SG"),
        ("fīmus", "IND;PRS;ACT;1;PL"), ("fītis", "IND;PRS;ACT;2;PL"), ("fīunt", "IND;PRS;ACT;3;PL"),
        ("fīēbam", "IND;IPFV;ACT;1;SG"), ("fīēbās", "IND;IPFV;ACT;2;SG"), ("fīēbat", "IND;IPFV;ACT;3;SG"),
        ("fīēbāmus", "IND;IPFV;ACT;1;PL"), ("fīēbātis", "IND;IPFV;ACT;2;PL"), ("fīēbant", "IND;IPFV;ACT;3;PL"),
        ("fīam", "IND;FUT;ACT;1;SG"), ("fīēs", "IND;FUT;ACT;2;SG"), ("fīet", "IND;FUT;ACT;3;SG"),
        ("fīēmus", "IND;FUT;ACT;1;PL"), ("fīētis", "IND;FUT;ACT;2;PL"), ("fīent", "IND;FUT;ACT;3;PL"),
        ("fīam", "SBJV;PRS;ACT;1;SG"), ("fīās", "SBJV;PRS;ACT;2;SG"), ("fīat", "SBJV;PRS;ACT;3;SG"),
        ("fīāmus", "SBJV;PRS;ACT;1;PL"), ("fīātis", "SBJV;PRS;ACT;2;PL"), ("fīant", "SBJV;PRS;ACT;3;PL"),
        ("fierem", "SBJV;IPFV;ACT;1;SG"), ("fierēs", "SBJV;IPFV;ACT;2;SG"), ("fieret", "SBJV;IPFV;ACT;3;SG"),
        ("fierēmus", "SBJV;IPFV;ACT;1;PL"), ("fierētis", "SBJV;IPFV;ACT;2;PL"), ("fierent", "SBJV;IPFV;ACT;3;PL"),
        ("fierī", "NFIN;PRS;PASS"),
    ])

    # 3.7 Verbs defectius (memini, odi, novi, coepi, inquam, aio, for, salve, ave, vale, quaeso)
    for lema_def, tema_def in [("meminī", "memin"), ("ōdī", "ōd"), ("nōvī", "nōv"), ("coepī", "coep")]:
        conjugar_tema_perfet(lema_def, tema_def)
    afegir("meminī", [("mementō", "IMP;FUT;ACT;2;SG"), ("mementōte", "IMP;FUT;ACT;2;PL")])

    afegir("inquam", [
        ("inquam", "IND;PRS;ACT;1;SG"), ("inquis", "IND;PRS;ACT;2;SG"), ("inquit", "IND;PRS;ACT;3;SG"),
        ("inquimus", "IND;PRS;ACT;1;PL"), ("inquiunt", "IND;PRS;ACT;3;PL"),
        ("inquiēbat", "IND;IPFV;ACT;3;SG"), ("inquiēs", "IND;FUT;ACT;2;SG"), ("inquiet", "IND;FUT;ACT;3;SG"),
        ("inquistī", "IND;PFV;ACT;2;SG"), ("inquit", "IND;PFV;ACT;3;SG")
    ])
    afegir("āiō", [
        ("āiō", "IND;PRS;ACT;1;SG"), ("ais", "IND;PRS;ACT;2;SG"), ("ait", "IND;PRS;ACT;3;SG"), ("āiunt", "IND;PRS;ACT;3;PL"),
        ("āiēbam", "IND;IPFV;ACT;1;SG"), ("āiēbās", "IND;IPFV;ACT;2;SG"), ("āiēbat", "IND;IPFV;ACT;3;SG"),
        ("āiās", "SBJV;PRS;ACT;2;SG"), ("āiat", "SBJV;PRS;ACT;3;SG"), ("āiant", "SBJV;PRS;ACT;3;PL")
    ])
    afegir("for", [
        ("fātur", "IND;PRS;PASS;3;SG"), ("fābor", "IND;FUT;PASS;1;SG"), ("fābitur", "IND;FUT;PASS;3;SG"),
        ("fāre", "IMP;PRS;PASS;2;SG"), ("fārī", "NFIN;PRS;PASS"), ("fātū", "LGSPEC1;ABL"),
        ("fandī", "V.MSDR;GEN"), ("fandō", "V.MSDR;DAT"), ("fandō", "V.MSDR;ABL")
    ])
    afegir("salveō", [("salvē", "IMP;PRS;ACT;2;SG"), ("salvēte", "IMP;PRS;ACT;2;PL")])
    afegir("aveō", [("avē", "IMP;PRS;ACT;2;SG"), ("avēte", "IMP;PRS;ACT;2;PL")])
    afegir("valeō", [("valē", "IMP;PRS;ACT;2;SG"), ("valēte", "IMP;PRS;ACT;2;PL")])
    afegir("quaesō", [("quaesō", "IND;PRS;ACT;1;SG"), ("quaesumus", "IND;PRS;ACT;1;PL")])

    # 3.8 Impersonals
    for imp_lema, imp_formes in [
        ("oportet", ["oportet", "oportēbat", "oportēbit", "oportuit", "oporteat", "oportēret", "oportēre"]),
        ("licet", ["licet", "licēbat", "licēbit", "licuit", "licitum est", "liceat", "licēret", "licēre"]),
        ("libet", ["libet", "libēbat", "libēbit", "libuit", "libitum est", "libeat", "libēret", "libēre"]),
        ("decet", ["decet", "decēbat", "decēbit", "decuit", "deceat", "decēret", "decēre"]),
        ("paenitet", ["paenitet", "paenitēbat", "paenitēbit", "paenituit", "paeniteat", "paenitēret", "paenitēre"]),
        ("pudet", ["pudet", "pudēbat", "pudēbit", "puduit", "pudeat", "pudēret", "pudēre"]),
        ("piget", ["piget", "pigēbat", "pigēbit", "piguit", "pigeat", "pigēret", "pigēre"]),
        ("taedet", ["taedet", "taedēbat", "taeduit", "pertaesum est", "taedeat", "taedēret", "taedēre"]),
        ("miseret", ["miseret", "miserēbat", "miseruit", "misereat", "miserēret", "miserēre"]),
        ("pluit", ["pluit", "pluēbat", "pluet", "plūvit", "pluat", "plueret", "pluere"]),
        ("ningit", ["ningit", "ningēbat", "ninget", "nīnxit", "ningat", "ningeret", "ningere"]),
        ("tonat", ["tonat", "tonābat", "tonābit", "tonuit", "tonet", "tonāret", "tonāre"]),
    ]:
        afegir(imp_lema, [(f, "IND;PRS;ACT;3;SG") for f in imp_formes])

    return entrades


# ==============================================================================
# 4. PREPOSICIONS, CONJUNCIONS I PARTÍCULES (amb règim sintàctic explícit)
# ==============================================================================
def generar_invariables() -> list:
    entrades = []

    # Preposicions d'acusatiu
    prep_acc = [
        "ad", "adversus", "adversum", "ante", "apud", "circā", "circum", "cis", "citrā",
        "contrā", "ergā", "extrā", "īnfrā", "inter", "intrā", "iūxtā", "ob", "penes",
        "per", "post", "praeter", "prope", "propter", "secundum", "suprā", "trāns", "ultrā", "versus"
    ]
    for p in prep_acc:
        entrades.append((p, p, "PREP;ACC"))

    # Preposicions d'ablatiu
    prep_abl = ["ā", "ab", "abs", "absque", "cōram", "cum", "dē", "ē", "ex", "palam", "prae", "prō", "sine"]
    for p in prep_abl:
        entrades.append((p, p, "PREP;ABL"))

    # Preposicions d'acusatiu i ablatiu
    for p in ["in", "sub", "super", "subter"]:
        entrades.append((p, p, "PREP;ACC;ABL"))

    # Posposicions de genitiu
    for p in ["causā", "grātiā"]:
        entrades.append((p, p, "PREP;GEN"))

    # Conjuncions coordinants
    conj_coord = [
        "et", "ac", "atque", "-que", "nec", "neque", "aut", "vel", "-ve", "sīve", "seu",
        "sed", "at", "autem", "vērum", "vērō", "tamen", "attamen", "nam", "namque",
        "enim", "etenim", "ergō", "igitur", "itaque", "proinde", "quārē", "quamobrem"
    ]
    for c in conj_coord:
        entrades.append((c, c, "CONJ;COORD"))

    # Conjuncions subordinants i partícules interrogatives
    conj_sub = [
        "ut", "utī", "nē", "quīn", "quōminus", "quod", "quia", "quoniam", "sīquidem",
        "cum", "ubi", "postquam", "posteāquam", "antequam", "priusquam", "dum", "dōnec", "quoad",
        "simulac", "simul", "sī", "nisi", "nī", "sīn", "dummodo", "modo",
        "quamquam", "quamvīs", "etsī", "etiamsī", "tametsī", "licet",
        "velut", "velutī", "sīcut", "sīcutī", "tamquam", "quasi", "quemadmodum",
        "utrum", "an", "annon", "necne", "num", "nōnne", "-ne", "utinam"
    ]
    for c in conj_sub:
        entrades.append((c, c, "CONJ;SUBORD"))

    return entrades


# ==============================================================================
# 5. SUBSTANTIUS IRREGULARS I COMPARATIUS/SUPERLATIUS DE REFERÈNCIA
# ==============================================================================
def generar_irregulars_nominals() -> list:
    entrades = []

    def afegir(lema, pos, llista_formes):
        for forma, morf in llista_formes:
            entrades.append((lema, forma, f"{pos};{morf}"))

    # Vīs, vīs (força)
    afegir("vīs", "N", [
        ("vīs", "SG;NOM;FEM"), ("vim", "SG;ACC;FEM"), ("vīs", "SG;GEN;FEM"), ("vī", "SG;ABL;FEM"),
        ("vīrēs", "PL;NOM;FEM"), ("vīrēs", "PL;VOC;FEM"), ("vīrēs", "PL;ACC;FEM"),
        ("vīrium", "PL;GEN;FEM"), ("vīribus", "PL;DAT;FEM"), ("vīribus", "PL;ABL;FEM")
    ])

    # Iuppiter, Iovis
    afegir("Iuppiter", "N", [
        ("Iuppiter", "SG;NOM;MASC"), ("Iuppiter", "SG;VOC;MASC"), ("Iovem", "SG;ACC;MASC"),
        ("Iovis", "SG;GEN;MASC"), ("Iovī", "SG;DAT;MASC"), ("Iove", "SG;ABL;MASC")
    ])

    # Bōs, bovis (bou)
    afegir("bōs", "N", [
        ("bōs", "SG;NOM;MASC+FEM"), ("bōs", "SG;VOC;MASC+FEM"), ("bovem", "SG;ACC;MASC+FEM"),
        ("bovis", "SG;GEN;MASC+FEM"), ("bovī", "SG;DAT;MASC+FEM"), ("bove", "SG;ABL;MASC+FEM"),
        ("bovēs", "PL;NOM;MASC+FEM"), ("bovēs", "PL;VOC;MASC+FEM"), ("bovēs", "PL;ACC;MASC+FEM"),
        ("boum", "PL;GEN;MASC+FEM"), ("būbus", "PL;DAT;MASC+FEM"), ("bōbus", "PL;DAT;MASC+FEM"),
        ("būbus", "PL;ABL;MASC+FEM"), ("bōbus", "PL;ABL;MASC+FEM")
    ])

    # Domus, -ūs / -ī (casa, amb locatiu domī)
    afegir("domus", "N", [
        ("domus", "SG;NOM;FEM"), ("domus", "SG;VOC;FEM"), ("domum", "SG;ACC;FEM"),
        ("domūs", "SG;GEN;FEM"), ("domī", "SG;GEN;FEM"), ("domuī", "SG;DAT;FEM"), ("domō", "SG;DAT;FEM"),
        ("domō", "SG;ABL;FEM"), ("domū", "SG;ABL;FEM"),
        ("domūs", "PL;NOM;FEM"), ("domūs", "PL;VOC;FEM"), ("domōs", "PL;ACC;FEM"), ("domūs", "PL;ACC;FEM"),
        ("domuum", "PL;GEN;FEM"), ("domōrum", "PL;GEN;FEM"), ("domibus", "PL;DAT;FEM"), ("domibus", "PL;ABL;FEM")
    ])

    # Deus, -ī
    afegir("deus", "N", [
        ("deus", "SG;NOM;MASC"), ("deus", "SG;VOC;MASC"), ("deum", "SG;ACC;MASC"),
        ("deī", "SG;GEN;MASC"), ("deō", "SG;DAT;MASC"), ("deō", "SG;ABL;MASC"),
        ("dī", "PL;NOM;MASC"), ("diī", "PL;NOM;MASC"), ("deī", "PL;NOM;MASC"),
        ("dī", "PL;VOC;MASC"), ("diī", "PL;VOC;MASC"), ("deī", "PL;VOC;MASC"),
        ("deōs", "PL;ACC;MASC"), ("deōrum", "PL;GEN;MASC"), ("deum", "PL;GEN;MASC"),
        ("dīs", "PL;DAT;MASC"), ("diīs", "PL;DAT;MASC"), ("deīs", "PL;DAT;MASC"),
        ("dīs", "PL;ABL;MASC"), ("diīs", "PL;ABL;MASC"), ("deīs", "PL;ABL;MASC")
    ])

    # Iter, itineris (politemàtic)
    afegir("iter", "N", [
        ("iter", "SG;NOM;NEUT"), ("iter", "SG;VOC;NEUT"), ("iter", "SG;ACC;NEUT"),
        ("itineris", "SG;GEN;NEUT"), ("itinerī", "SG;DAT;NEUT"), ("itinere", "SG;ABL;NEUT"),
        ("itinera", "PL;NOM;NEUT"), ("itinera", "PL;VOC;NEUT"), ("itinera", "PL;ACC;NEUT"),
        ("itinerum", "PL;GEN;NEUT"), ("itineribus", "PL;DAT;NEUT"), ("itineribus", "PL;ABL;NEUT")
    ])

    # Comparatius i superlatius irregulars de referència
    for lema_adj, arr_comp, arr_sup in [
        ("bonus", "mel", "optim"),
        ("malus", "pē", "pessim"),
        ("magnus", "mā", "maxim"),
        ("parvus", "min", "minim"),
    ]:
        afegir(lema_adj, "ADJ", declinar_comparatiu(arr_comp))
        afegir(lema_adj, "ADJ", declinar_1a_2a(arr_sup))

    return entrades


# ==============================================================================
# 6. EXPANSIÓ DE FORMES NOMINALS VERBALS A PARTIR DEL CORPUS BASE 'lat'
# ==============================================================================
def generar_formes_verbals_derivades() -> list:
    ruta_lat = trobar_fitxer("lat")
    if not ruta_lat:
        print("Avís: No s'ha trobat el fitxer base 'lat'. Només es generaran classes tancades.")
        return []

    verbs = defaultdict(list)
    with open(ruta_lat, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 3:
                lema, forma, tag = parts[0].strip(), parts[1].strip(), parts[2].strip()
                if tag.startswith("V;") or "PTCP" in tag or "NFIN" in tag or "V.MSDR" in tag:
                    verbs[lema].append((forma, tag))

    noves_entrades = []

    for lema, formes in verbs.items():
        inf_prs = None
        ptcp_prs = None
        ptcp_pfv = None
        ptcp_fut = None
        gerundiu = None
        pfv_1sg = None

        for forma, tag in formes:
            toks = set(tag.replace("|", ";").split(";"))
            if "NFIN" in toks and "PRS" in toks and "ACT" in toks:
                inf_prs = forma
            elif ("PTCP" in toks or "V.PTCP" in tag) and "PRS" in toks:
                if forma.endswith(("ns", "ns")):
                    ptcp_prs = forma
            elif ("PTCP" in toks or "V.PTCP" in tag) and ("PFV" in toks or "PST" in toks) and "PASS" in toks:
                if forma.endswith(("us", "a", "um")):
                    ptcp_pfv = forma[:-2] + "us"
            elif ("PTCP" in toks or "V.PTCP" in tag) and "FUT" in toks and "ACT" in toks:
                if forma.endswith(("ūrus", "ūra", "ūrum", "urus", "ura", "urum")):
                    ptcp_fut = forma[:-2] + "us"
            elif "V.MSDR" in tag or ("FUT" in toks and "PASS" in toks and "PTCP" in toks):
                if forma.endswith(("ndus", "nda", "ndum", "ndī", "ndō", "ndi", "ndo")):
                    base_nd = forma[:-2] if forma.endswith(("us", "um")) else forma[:-1]
                    if base_nd.endswith("nd"):
                        gerundiu = base_nd + "us"
            elif {"IND", "PFV", "ACT", "1", "SG"}.issubset(toks):
                pfv_1sg = forma

        if inf_prs and not ptcp_prs:
            inf_net = normalitzar(inf_prs)
            if inf_net.endswith("are"):
                ptcp_prs = inf_prs[:-3] + "āns"
            elif inf_net.endswith("ere") and normalitzar(lema).endswith("eo"):
                ptcp_prs = inf_prs[:-3] + "ēns"
            elif inf_net.endswith("ire"):
                ptcp_prs = inf_prs[:-3] + "iēns"
            elif inf_net.endswith("ere"):
                tema = inf_prs[:-3]
                ptcp_prs = (tema + "iēns") if normalitzar(lema).endswith("io") else (tema + "ēns")

        if ptcp_prs and not gerundiu and ptcp_prs.endswith(("ns", "ns")):
            gerundiu = ptcp_prs[:-2] + "ndus"

        if ptcp_pfv and not ptcp_fut and ptcp_pfv.endswith("us"):
            ptcp_fut = ptcp_pfv[:-2] + "ūrus"

        if ptcp_prs and ptcp_prs.endswith(("ns", "ns")):
            arrel_nt = ptcp_prs[:-2] + "nt"
            for f_dec, m_dec in declinar_participi_present(ptcp_prs, arrel_nt):
                noves_entrades.append((lema, f_dec, f"V;V.PTCP;PRS;ACT;{m_dec}"))

        if ptcp_pfv and ptcp_pfv.endswith("us"):
            arrel_pfv = ptcp_pfv[:-2]
            for f_dec, m_dec in declinar_1a_2a(arrel_pfv):
                noves_entrades.append((lema, f_dec, f"V;V.PTCP;PFV;PASS;{m_dec}"))
            for suf_inf in ("um esse", "am esse", "ōs esse", "ās esse", "a esse"):
                noves_entrades.append((lema, arrel_pfv + suf_inf, "V;NFIN;PFV;PASS"))
            noves_entrades.append((lema, arrel_pfv + "um īrī", "V;NFIN;FUT;PASS"))

        if ptcp_fut and ptcp_fut.endswith("us"):
            arrel_fut = ptcp_fut[:-2]
            for f_dec, m_dec in declinar_1a_2a(arrel_fut):
                noves_entrades.append((lema, f_dec, f"V;V.PTCP;FUT;ACT;{m_dec}"))
            for suf_inf in ("um esse", "am esse", "ōs esse", "ās esse", "a esse"):
                noves_entrades.append((lema, arrel_fut + suf_inf, "V;NFIN;FUT;ACT"))

        if gerundiu and gerundiu.endswith("us"):
            arrel_nd = gerundiu[:-2]
            for f_dec, m_dec in declinar_1a_2a(arrel_nd):
                noves_entrades.append((lema, f_dec, f"V;V.PTCP;FUT;PASS;{m_dec}"))
            noves_entrades.append((lema, arrel_nd + "um esse", "V;NFIN;FUT;PASS"))
            noves_entrades.append((lema, arrel_nd + "um", "V;V.MSDR;ACC"))
            noves_entrades.append((lema, arrel_nd + "ī", "V;V.MSDR;GEN"))
            noves_entrades.append((lema, arrel_nd + "ō", "V;V.MSDR;DAT"))
            noves_entrades.append((lema, arrel_nd + "ō", "V;V.MSDR;ABL"))

        if pfv_1sg and pfv_1sg.endswith(("ī", "i")):
            noves_entrades.append((lema, pfv_1sg[:-1] + "isse", "V;NFIN;PFV;ACT"))

    return noves_entrades


def main():
    print("1/5. Generant pronoms, correlatius i compostos...")
    totes = generar_pronoms()
    print(f"   -> {len(totes):,} formes pronominals.")

    print("2/5. Generant numerals (cardinals, ordinals, distributius, adverbis)...")
    nums = generar_numerals()
    totes.extend(nums)
    print(f"   -> {len(nums):,} formes numerals.")

    print("3/5. Generant verbs irregulars, compostos de sum, defectius i impersonals...")
    irr_v = generar_verbs_irregulars_i_defectius()
    totes.extend(irr_v)
    print(f"   -> {len(irr_v):,} formes verbals irregulars/defectives.")

    print("4/5. Generant preposicions (amb règim), conjuncions i irregulars nominals...")
    inv = generar_invariables() + generar_irregulars_nominals()
    totes.extend(inv)
    print(f"   -> {len(inv):,} formes invariables i irregulars nominals.")

    print("5/5. Expandint participis, gerundius i infinitius analítics des de 'lat'...")
    verbals = generar_formes_verbals_derivades()
    totes.extend(verbals)
    print(f"   -> {len(verbals):,} formes nominals verbals.")

    vistos = set()
    linies_uniques = []
    for lema, forma, tag in totes:
        clau = (lema, forma, tag)
        if clau not in vistos:
            vistos.add(clau)
            linies_uniques.append(f"{lema}\t{forma}\t{tag}\n")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.writelines(linies_uniques)

    print(f"\n✓ Fitxer '{OUTPUT_FILE}' generat amb {len(linies_uniques):,} registres únics.")
    print("Ara executa 'python3 generarBD.py' per actualitzar 'diccionari.db'.")


if __name__ == "__main__":
    main()
