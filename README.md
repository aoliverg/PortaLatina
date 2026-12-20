# Porta Latīna

[Català](#català) | [English](#english) | [Español](#español) | [Français](#français) | [Latina](#latina)

---

## Català

**Porta Latīna** és una aplicació d'escriptori lliure (GNU-GPL v.3) i multilingüe (`ca`, `es`, `en`, `fr`, `la`) desenvolupada en **Python** i **PyQt6** per a l'estudi filològic, morfològic i sintàctic del llatí.

### Funcionalitats principals (6 pestanyes)
1. **Informació Morfològica:** Cerca directa en llatí (amb grafia `u`/`v` i `i`/`j` indistinta) o **cerca inversa** des del català, castellà i anglès. Mostra enunciats canònics amb màcrons, categoria, declinació/conjugació, segmentació morfèmica, glosses multilingües i un *Mode filològic / avançat* per a variants arcaiques, medievals, famílies lèxiques i sinònims (Popma).
2. **Flexió Canònica:** Taules completes de declinació (substantius, adjectius, pronoms, numerals) i conjugació verbal (formes personals i nominals, incloent-hi *sum*).
3. **Lewis & Short (Diccionari):** Accés en local als articles complets de *Lewis & Short* (1879), *Lewis Elementary* (1890) i *Blatt* medieval (1997).
4. **Exemples d'ús:** Cerca ràpida (FTS5) sobre `corpus.db` amb passatges reals de la literatura clàssica (i traducció anglesa alineada quan hi és disponible), permetent cercar per *tot el paradigma* o per *forma exacta*.
5. **Anàlisi d'Oracions (LatinCy):** Anàlisi morfosintàctica automàtica amb **spaCy / LatinCy** (lema clicable, UPOS, morfologia i dependències sintàctiques).
6. **Traducció (Ollama):** Traducció i comentari gramatical opcional mitjançant models LLM locals o remots (**Ollama**), amb *prompt* configurable a `config.yaml` i opció d'injectar l'anàlisi prèvia de LatinCy.

Totes les pestanyes inclouen navegació hipertextual (doble clic sobre qualsevol mot) i exportació a **Text pla** o **LaTeX**.

### Instal·lació ràpida
* **Executables (Releases):** Descarrega el paquet per a **Windows**, **macOS** o **Linux** des de [Releases](https://github.com/aoliverg/portalatina/releases) i assegura't que `diccionari.db`, `corpus.db`, `config.yaml` i `i18n.properties` siguin al mateix directori.
* **Des del codi font (Python 3.10+):**
  ```bash
  git clone [https://github.com/aoliverg/portalatina.git](https://github.com/aoliverg/portalatina.git)
  cd portalatina
  pip install PyQt6 spacy pyyaml
  python3 PortaLatina.py
  ```
  *(Cal descarregar `diccionari.db` i `corpus.db` des de Releases, o bé generar-los localment amb `generarCLOSED.py`, `generarBD.py` i `generarCorpus.py`).*

### Configuració (`config.yaml`) i Ollama
* `interficie.idioma`: Idioma de la interfície (`ca`, `es`, `en`, `fr`, `la`), que s'actualitza automàticament en canviar-lo des del selector superior.
* `spacy.model`: Model de LatinCy (`la_core_web_sm/md/lg/trf`) amb descàrrega automàtica (`auto_install: true`).
* `traduccio_llm`: Configuració opcional d'**Ollama** (local o remot via `url`, `model`, `thinking`, `prompt`, `prompt_glossa`).

---

## English

**Porta Latīna** is a free, open-source (GNU-GPL v.3) multilingual desktop application (`ca`, `es`, `en`, `fr`, `la`) built with **Python** and **PyQt6** for the philological, morphological, and syntactic study of Latin.

### Main Features (6 Tabs)
1. **Morphological Info:** Direct Latin lookup (agnostic to `u`/`v` and `i`/`j` spelling) or **reverse search** from Catalan, Spanish, and English. Displays principal parts with macrons, part of speech, declension/conjugation, morphemic segmentation, multilingual glosses, and a *Philological / advanced mode* for archaic/medieval variants, lexical families, and synonyms (Popma).
2. **Canonical Inflection:** Full declension tables (nouns, adjectives, pronouns, numerals) and verb conjugation tables (finite and non-finite forms, including *sum*).
3. **Lewis & Short (Dictionary):** Offline access to full entries from *Lewis & Short* (1879), *Lewis Elementary* (1890), and medieval *Blatt* (1997).
4. **Usage Examples:** Fast FTS5 search over `corpus.db` retrieving real classical passages (with aligned English translations when available), supporting *full paradigm* or *exact form* search.
5. **Sentence Analysis (LatinCy):** Automatic morphosyntactic parsing powered by **spaCy / LatinCy** (clickable lemmas, UPOS, morphology, and syntactic dependencies).
6. **Translation (Ollama):** Optional translation and grammatical commentary via local or remote LLMs (**Ollama**), with customizable prompts in `config.yaml` and optional injection of prior LatinCy analysis.

Every tab supports hypertext word lookup (double-click any word) and one-click export to **Plain Text** or **LaTeX**.

### Quick Install
* **Executables (Releases):** Download the **Windows**, **macOS**, or **Linux** package from [Releases](https://github.com/aoliverg/portalatina/releases) and keep `diccionari.db`, `corpus.db`, `config.yaml`, and `i18n.properties` in the same folder.
* **From source (Python 3.10+):**
  ```bash
  git clone [https://github.com/aoliverg/portalatina.git](https://github.com/aoliverg/portalatina.git)
  cd portalatina
  pip install PyQt6 spacy pyyaml
  python3 PortaLatina.py
  ```
  *(Download `diccionari.db` and `corpus.db` from Releases, or build them locally using `generarCLOSED.py`, `generarBD.py`, and `generarCorpus.py`).*

### Configuration (`config.yaml`) & Ollama
* `interficie.idioma`: UI language (`ca`, `es`, `en`, `fr`, `la`), persisted automatically when changed from the top selector.
* `spacy.model`: LatinCy model (`la_core_web_sm/md/lg/trf`) with automatic download (`auto_install: true`).
* `traduccio_llm`: Optional **Ollama** settings (local or remote `url`, `model`, `thinking`, `prompt`, `prompt_glossa`).

---

## Español

**Porta Latīna** es una aplicación de escritorio libre (GNU-GPL v.3) y multilingüe (`ca`, `es`, `en`, `fr`, `la`) desarrollada en **Python** y **PyQt6** para el estudio filológico, morfológico y sintáctico del latín.

### Funcionalidades principales (6 pestañas)
1. **Información Morfológica:** Búsqueda directa en latín (indistinta para `u`/`v` e `i`/`j`) o **búsqueda inversa** desde catalán, español e inglés. Muestra enunciados canónicos con macrones, categoría, declinación/conjugación, segmentación morfémica, glosas multilingües y un *Modo filológico / avanzado* para variantes arcaicas, medievales, familias léxicas y sinónimos (Popma).
2. **Flexión Canónica:** Tablas completas de declinación (sustantivos, adjetivos, pronombres, numerales) y conjugación verbal (formas personales y nominales, incluido *sum*).
3. **Lewis & Short (Diccionario):** Consulta local de los artículos completos de *Lewis & Short* (1879), *Lewis Elementary* (1890) y *Blatt* medieval (1997).
4. **Ejemplos de uso:** Búsqueda rápida (FTS5) sobre `corpus.db` con pasajes reales de la literatura clásica (y traducción inglesa alineada cuando está disponible), por *todo el paradigma* o por *forma exacta*.
5. **Análisis de Oraciones (LatinCy):** Análisis morfosintáctico automático con **spaCy / LatinCy** (lema clicable, UPOS, morfología y dependencias sintácticas).
6. **Traducción (Ollama):** Traducción y comentario gramatical opcional mediante modelos LLM locales o remotos (**Ollama**), con *prompt* configurable en `config.yaml` e inyección opcional del análisis de LatinCy.

Todas las pestañas permiten navegación hipertextual (doble clic sobre cualquier palabra) y exportación a **Texto plano** o **LaTeX**.

### Instalación rápida
* **Ejecutables (Releases):** Descarga el paquete para **Windows**, **macOS** o **Linux** desde [Releases](https://github.com/aoliverg/portalatina/releases) y mantén `diccionari.db`, `corpus.db`, `config.yaml` e `i18n.properties` en el mismo directorio.
* **Desde el código fuente (Python 3.10+):**
  ```bash
  git clone [https://github.com/aoliverg/portalatina.git](https://github.com/aoliverg/portalatina.git)
  cd portalatina
  pip install PyQt6 spacy pyyaml
  python3 PortaLatina.py
  ```
  *(Descarga `diccionari.db` y `corpus.db` desde Releases, o genéralos localmente con `generarCLOSED.py`, `generarBD.py` y `generarCorpus.py`).*

### Configuración (`config.yaml`) y Ollama
* `interficie.idioma`: Idioma de la interfaz (`ca`, `es`, `en`, `fr`, `la`), que se guarda automáticamente al cambiarlo desde la barra superior.
* `spacy.model`: Modelo de LatinCy (`la_core_web_sm/md/lg/trf`) con descarga automática (`auto_install: true`).
* `traduccio_llm`: Configuración opcional de **Ollama** (local o remoto mediante `url`, `model`, `thinking`, `prompt`, `prompt_glossa`).

---

## Français

**Porta Latīna** est une application de bureau libre (GNU-GPL v.3) et multilingue (`ca`, `es`, `en`, `fr`, `la`) développée en **Python** et **PyQt6** pour l'étude philologique, morphologique et syntaxique du latin.

### Fonctionnalités principales (6 onglets)
1. **Infos Morphologiques :** Recherche directe en latin (indifférente à `u`/`v` et `i`/`j`) ou **recherche inverse** depuis le catalan, l'espagnol et l'anglais. Affiche les temps primitifs avec macrons, la catégorie, la déclinaison/conjugaison, la segmentation morphémique, les gloses multilingues et un *Mode philologique / avancé* (variantes archaïques/médiévales, familles lexicales, synonymes de Popma).
2. **Flexion Canonique :** Tableaux complets de déclinaison (noms, adjectifs, pronoms, numéraux) et de conjugaison verbale (formes personnelles et nominales, y compris *sum*).
3. **Lewis & Short (Dictionnaire) :** Consultation locale des articles complets du *Lewis & Short* (1879), du *Lewis Elementary* (1890) et du *Blatt* médiéval (1997).
4. **Exemples d'emploi :** Recherche rapide (FTS5) dans `corpus.db` avec des passages réels de la littérature classique (et traduction anglaise alignée si disponible), par *tout le paradigme* ou par *forme exacte*.
5. **Analyse de Phrases (LatinCy) :** Analyse morphosyntaxique automatique avec **spaCy / LatinCy** (lemme cliquable, UPOS, morphologie et dépendances syntaxiques).
6. **Traduction (Ollama) :** Traduction et commentaire grammatical optionnels via des LLM locaux ou distants (**Ollama**), avec *prompt* personnalisable dans `config.yaml` et injection optionnelle de l'analyse LatinCy.

Chaque onglet offre une navigation hypertexte (double-clic sur n'importe quel mot) et une exportation en **Texte brut** ou **LaTeX**.

### Installation rapide
* **Exécutables (Releases) :** Téléchargez le paquet pour **Windows**, **macOS** ou **Linux** depuis [Releases](https://github.com/aoliverg/portalatina/releases) et placez `diccionari.db`, `corpus.db`, `config.yaml` et `i18n.properties` dans le même dossier.
* **Depuis le code source (Python 3.10+) :**
  ```bash
  git clone [https://github.com/aoliverg/portalatina.git](https://github.com/aoliverg/portalatina.git)
  cd portalatina
  pip install PyQt6 spacy pyyaml
  python3 PortaLatina.py
  ```
  *(Téléchargez `diccionari.db` et `corpus.db` depuis Releases, ou générez-les localement avec `generarCLOSED.py`, `generarBD.py` et `generarCorpus.py`).*

### Configuration (`config.yaml`) et Ollama
* `interficie.idioma` : Langue de l'interface (`ca`, `es`, `en`, `fr`, `la`), sauvegardée automatiquement lors du changement dans la barre supérieure.
* `spacy.model` : Modèle LatinCy (`la_core_web_sm/md/lg/trf`) avec téléchargement automatique (`auto_install: true`).
* `traduccio_llm` : Paramètres optionnels d'**Ollama** (`url` locale ou distante, `model`, `thinking`, `prompt`, `prompt_glossa`).

---

## Latina

**Porta Latīna** est programma mensale liberum (GNU-GPL v.3) et multilingue (`ca`, `es`, `en`, `fr`, `la`) in **Python** et **PyQt6** confectum ad studia philologica, morphologica et syntactica linguae Latinae.

### Munera praecipua (6 tabulae)
1. **Morphologia:** Inquisitio directa Latine (sine discrimine inter `u`/`v` et `i`/`j`) aut **inquisitio inversa** ex Catalana, Hispanica et Anglica. Ostendit enuntiationem canonicam cum macronibus, categoriam, declinationem/coniugationem, segmentationem, glossas multilingues et *Modum philologicum / provectum* (formae archaicae/mediaevales, familiae verborum et synonyma Popmae).
2. **Flexio Canonica:** Tabulae plenae declinationis (nomina, adiectiva, pronomina, numeralia) et coniugationis (formae personales et nominales, *sum* incluso).
3. **Lewis & Short (Lexicon):** Aditus localis ad articulos plenos lexici *Lewis & Short* (1879), *Lewis Elementary* (1890) et *Blatt* mediaevalis (1997).
4. **Exempla Usus:** Inquisitio celeris (FTS5) in `corpus.db` cum locis classicis (et interpretatione Anglica ubi praesto est), sive per *totum paradigma* sive per *solam formam exactam*.
5. **Analysis Sententiarum (LatinCy):** Analysis morphosyntactica automatica per **spaCy / LatinCy** (lemma electibile, UPOS, morphologia et dependentiae syntacticae).
6. **Interpretatio (Ollama):** Interpretatio et commentarius grammaticus ad libitum per exemplaria LLM localia aut remota (**Ollama**), cum mandato in `config.yaml` mutabili et insertione facultativa analysis LatinCy.

Omnes tabulae navigationem hypertextualem (bis premendo quodlibet verbum) et exportationem in **Textum Simplicem** aut **LaTeX** praebent.

### Institutio celeris
* **Programmara executabilia (Releases):** Deduc fasciculum pro **Windows**, **macOS** vel **Linux** ex [Releases](https://github.com/aoliverg/portalatina/releases) et serva `diccionari.db`, `corpus.db`, `config.yaml` et `i18n.properties` in eodem repositorio.
* **Ex codice fonte (Python 3.10+):**
  ```bash
  git clone [https://github.com/aoliverg/portalatina.git](https://github.com/aoliverg/portalatina.git)
  cd portalatina
  pip install PyQt6 spacy pyyaml
  python3 PortaLatina.py
  ```
  *(Deduc `diccionari.db` et `corpus.db` ex Releases, aut ea localiter construe per `generarCLOSED.py`, `generarBD.py` et `generarCorpus.py`).*

### Configuratio (`config.yaml`) et Ollama
* `interficie.idioma`: Lingua interfaciei (`ca`, `es`, `en`, `fr`, `la`), quae sponte in `config.yaml` servatur cum mutatur.
* `spacy.model`: Exemplar LatinCy (`la_core_web_sm/md/lg/trf`) cum deductione automatica (`auto_install: true`).
* `traduccio_llm`: Optiones ad libitum pro **Ollama** (`url` localis vel remota, `model`, `thinking`, `prompt`, `prompt_glossa`).
