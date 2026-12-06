# M39.2 — Infrastruttura di internazionalizzazione

**4 dicembre 2026 · Versione locale `0.20.2`**

**Collaudo manuale M39.2: PASS, confermato dall’utente all’avvio di M39.3.** Il rapporto conserva l’esito storico e il perimetro di implementazione di M39.2.

La prima tranche rende disponibili **Visualizza → Lingua** e **View → Language**. Le opzioni sono **Automatico / Automatic**, **Italiano** ed **English**. La spunta mostra la preferenza salvata. La voce informativa mostra la lingua effettiva della sessione, anche quando il caricamento è ricaduto sull’inglese. Una conferma nella barra di stato comunica l’applicazione al prossimo avvio normale.

## Consolidamento di M38.4 e M39.1

La rinomina e l’aggiornamento della descrizione e dei topic su GitHub sono stati eseguiti dall’utente. L’utente ha approvato l’audit M39.1 e le decisioni per questa fase: Qt con TS/QM, inglese sorgente e fallback, italiano e inglese iniziali, preferenze di sistema ordinate, effetto al prossimo avvio, traduzione degli errori in presentazione e selettori Windows nativi. Il consolidamento è registrato nei documenti del working tree. [M38.4](M38_4_REPORT.md) · [M39.1](M39_1_REPORT.md) · [Roadmap](ROADMAP.md#m392--infrastruttura-di-internazionalizzazione)

Per le fasi successive sono registrati l’autore `pdpdf AI` per le nuove annotazioni previa verifica di compatibilità, i suffissi `_estratto.pdf` e `_extracted.pdf`, la qualificazione di entrambi i profili IA su documenti italiani, inglesi e misti e il criterio di modificare le euristiche solo di fronte a problemi riprodotti.

## Architettura implementata

- **Avvio e fallback.** Dopo `QApplication`, il launcher apre le preferenze, risolve la lingua e installa i `QTranslator` prima di creare la finestra o mostrare un errore delle risorse di bootstrap. I traduttori restano in vita per il ciclo di esecuzione e vengono rimossi alla fine. L’italiano carica `qtbase_it.qm` da `QLibraryInfo.TranslationsPath` e `pdpdf_it.qm` dal package. Quando uno dei due è assente, illeggibile, vuoto o danneggiato in modo rilevabile da Qt, la sessione mostra i testi inglesi sorgente e usa `pdpdf_en.qm` per i plurali se disponibile. Anche senza il QM inglese il conteggio sorgente `Pages: %n` resta leggibile. [Localizzazione Qt](https://doc.qt.io/qt-6/localization.html) · [QTranslator](https://doc.qt.io/qtforpython-6.11/PySide6/QtCore/QTranslator.html)
- **Locale di presentazione.** `Automatico` consulta `QLocale.system().uiLanguages()` nell’ordine restituito. Una variante come `it-CH` usa il catalogo italiano con locale `it_CH`; `en-GB` usa l’inglese con `en_GB`. Le preferenze manuali usano `it_IT` oppure `en_US`. Il fallback per un elenco senza lingue supportate o un catalogo italiano inutilizzabile è `en_US`. La locale appartiene alla sessione UI e non viene impostata come default globale per parsing, calcoli o serializzazione. [QLocale](https://doc.qt.io/qtforpython-6.11/PySide6/QtCore/QLocale.html)
- **Preferenze.** `QSettings.IniFormat` usa `%LOCALAPPDATA%\pdpdf\settings.ini` con sezione `[ui]` e chiave `language`. I valori persistenti sono `auto`, `it` ed `en`. File o chiave assenti, errore di lettura e valore non ammesso danno `auto`. Un salvataggio esplicito può ripristinare un INI malformato se Qt riesce a riscriverlo. La conferma richiede una scrittura sincronizzata e rileggibile. In caso di errore la spunta torna alla preferenza precedente con un messaggio localizzato. Il file è pronto per altre chiavi QSettings e usa una posizione separata dall’archivio review e dal vault Windows. [QSettings](https://doc.qt.io/qtforpython-6.11/PySide6/QtCore/QSettings.html)
- **Sessione corrente.** Cambiare scelta salva un valore nell’INI. L’applicazione della lingua è responsabilità del prossimo avvio. Apertura delle schede, revisione, chiusura, ricerca e salvataggio usano i flussi già esistenti. I titoli di menu, azioni, schermata iniziale, selettore, contatore pagine e tre errori del bootstrap costituiscono la tranche di prova. I testi Qt standard seguono il catalogo installato. I controlli interni dei selettori nativi seguono la lingua di Windows.

## Cataloghi e procedura

- `pdpdf_it.ts` contiene **29 voci attive**. `pdpdf_en.ts` contiene **una voce numerus**. I rispettivi QM sono presenti nel package. Il sorgente inglese copre le voci non plurali della tranche.
- Usare `self.tr("...")` nei widget e `QCoreApplication.translate("ContestoStabile", "...")` nelle funzioni. Con PySide6 6.11.2 la prova di estrazione ha riconosciuto il numerus da `self.tr("Pages: %n", None, count)`. Usare questo pattern per i plurali Qt correnti. Per gli altri argomenti usare placeholder nominati come `{language}` e applicare `.format()` dopo il lookup. La formattazione della locale, quando necessaria, precede la sostituzione del valore. I parametri tecnici mantengono le rappresentazioni esistenti.
- `update` usa una lista ordinata dei sorgenti Python di produzione, `-locations none` e `-pluralonly` per l’inglese. `compile` controlla la completezza, le forme plurali e i placeholder e usa `lrelease -fail-on-unfinished -fail-on-invalid`. `check` confronta l’estrazione in copia temporanea, con fine riga normalizzati, e i QM ricompilati byte per byte. L’avvio usa direttamente i QM presenti, con percorsi relativi al package. [Documentazione lupdate](https://doc.qt.io/qt-6/linguist-lupdate.html) · [Documentazione lrelease](https://doc.qt.io/qt-6/linguist-lrelease.html)
- Per aggiungere una lingua, registrare il codice, l’autonimo e la locale in `app/localization.py` e il numero di forme plurali nel validatore `packaging/translations.py`. Eseguire `update`, tradurre il nuovo TS, compilare e verificare. Verificare che PySide6 distribuisca il corrispondente `qtbase_<codice>.qm`. Il menu e le ricette di inclusione derivano dai dati disponibili. [Guida per la manutenzione](CONTRIBUTING.md#cataloghi-di-traduzione)

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python packaging/translations.py update
& .\.venv\Scripts\pyside6-linguist.exe src/pdf_annotator/translations/pdpdf_it.ts
& $python packaging/translations.py compile
& $python packaging/translations.py check
```

## File modificati

| File | Scopo |
| --- | --- |
| `src/pdf_annotator/app/localization.py`, `preferences.py` | Registro, risoluzione e caricamento Qt, ciclo dei traduttori e persistenza INI. |
| `src/pdf_annotator/main.py`, `app/branding.py`, `app/canonical_fonts.py` | Installazione prima del bootstrap e messaggi delle risorse applicative. |
| `src/pdf_annotator/app/main_window.py`, `annotation_sidebar.py`, `welcome_panel.py` | Sottomenu lingua, menu principali, titolo del dock, schermata iniziale, placeholder e plurali di esempio. |
| `src/pdf_annotator/translations/pdpdf_{en,it}.{ts,qm}` | Cataloghi sorgenti e risorse runtime compilate. |
| `packaging/translations.py`, `packaging/windows/pdpdf.spec`, `pyproject.toml` | Toolchain e inclusione nel package e nella ricetta Windows. In `pyproject.toml` la modifica M39.2 riguarda solo le risorse. |
| `tests/test_localization.py`, `test_document_chrome_m17a2.py`, `test_document_lifecycle.py`, `test_welcome_panel_m33_3.py`, `test_packaging_resources.py` | Test mirati, asserzioni sui testi sorgente della tranche e controllo dei dati Windows. |
| `M39_1_REPORT.md`, `ROADMAP.md`, `CONTRIBUTING.md`, `M39_2_REPORT.md` | Approvazioni, decisioni successive, istruzioni e verifica. |

Le modifiche documentali M38.4, i suoi URL canonici in `pyproject.toml` e i report locali M36.1 e M37.3a erano già presenti all’inizio della fase.

## Test e accettazione

| Comando | Esito |
| --- | --- |
| `& .\.venv\Scripts\python.exe packaging/translations.py update` | PASS. Estrazione Python effettiva con Linguist 6.11.2. |
| `& .\.venv\Scripts\python.exe packaging/translations.py compile` | PASS. Una traduzione inglese e 29 italiane compilate. |
| `& .\.venv\Scripts\python.exe packaging/translations.py check` | PASS. Estrazione ripetibile e QM identici. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/test_localization.py` | **30 passati** con Qt `offscreen`. Preferenze dei test isolate, verifica negativa di placeholder, forme plurali e voci incomplete. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/test_document_chrome_m17a2.py tests/test_document_lifecycle.py tests/test_welcome_panel_m33_3.py tests/test_packaging_resources.py` | **66 passati**, un caso fermato da `WinError 5` nella chiamata `os.link` della fixture. Qt `offscreen` e `LOCALAPPDATA` temporaneo. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/test_document_lifecycle.py::test_concurrent_duplicates_case_dotdot_and_hardlink --basetemp $m39TestDir` | **1 passato** ripetendo il solo caso fuori dal sandbox, con fixture in `tmp` e `LOCALAPPDATA` isolato. Lo stesso comando nel sandbox riproduceva il blocco all’hard link. |
| `git diff --check` e `git diff --cached --exit-code` | PASS. Indice vuoto. |

- **AT-I18N-01 — PASS sulla parte automatizzata.** Risoluzione IT/EN con varianti, preferenze secondarie supportate, fallback, precedenza manuale, lettura e scrittura delle preferenze, caricamento dei traduttori, avvio senza cataloghi, testo di bootstrap localizzato e plurali 0, 1, 2 e 10.001. Il percorso di avvio è stato esercitato in Qt offscreen con connessioni Python bloccate e impostazioni temporanee.
- **AT-I18N-02 — PASS sulla parte automatizzabile.** Due PDF aperti, uno sporco, ricerca avviata e revisione simulata attiva. La scelta non chiude le schede e viene letta alla nuova inizializzazione. Verificati annullamento della chiusura, salvataggio reale durante un cambio di preferenza e successiva uscita normale. Il confronto visivo su Windows e la riapertura di un processo desktop restano da collaudare manualmente.
- **NOT RUN.** Suite completa, build dell’EXE, automazione desktop, chiamate API reali, push, release, gate manuali Windows/Adobe e `AT-M38-05`. Packaging verificato staticamente. M39.3 resta una fase separata e la traduzione inglese è parziale. Le 529 occorrenze dell’audit rimangono il riferimento per la copertura sistematica. Prompt, autori delle annotazioni, suffissi e motori PDF conservano il comportamento attuale.

## Collaudo manuale da sorgente

Dalla radice del repository con la `.venv` prevista dal progetto, usa un `LOCALAPPDATA` temporaneo. Al primo avvio, verifica **Automatico** e la lingua effettiva. Apri un PDF di prova, scegli l’altra lingua e conferma che la schermata in corso rimanga nella lingua di partenza. Chiudi normalmente rispettando le conferme e riapri con lo stesso percorso temporaneo. Al secondo avvio verifica il selettore, la schermata iniziale, i menu, il conteggio di un PDF a pagina singola e la lingua dei controlli Windows nativi.

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python packaging/translations.py check
$previousLocalAppData = $env:LOCALAPPDATA
$env:LOCALAPPDATA = Join-Path ([IO.Path]::GetTempPath()) ('pdpdf-m39-2-' + [Guid]::NewGuid().ToString('N'))
try {
    & $python -m pdf_annotator
    & $python -m pdf_annotator
} finally {
    $env:LOCALAPPDATA = $previousLocalAppData
}
```
