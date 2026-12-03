# fuPDF M37.2 — Consolidamento e verifiche pre-release v0.20.2

## Commit consolidati

Branch `codex/m36-multimodal-localization`. L'utente ha approvato l'informativa
inglese e la strategia di minimizzazione degli estratti. L'approvazione è
registrata nel report M37.1a. [Informativa privacy](PRIVACY.md) ·
[Report M37.1](M37_1_REPORT.md) · [Report M37.1a](M37_1A_REPORT.md)

| Commit | Contenuto previsto per v0.20.2 |
| --- | --- |
| `264b9f7` | Recupero bidirezionale del contesto multimodale. |
| `1ee5887` | Ricomposizione controllata delle chiamate di codice a cavallo di un a capo. |
| `ce826c8` | Prompt multimodale modificato dall'utente, preservato byte per byte nel working tree. |
| `b70a986` | Consolidamento M37.1/M37.1a, sanitizzazione, avvisi della finestra, informativa inglese, README e changelog in preparazione. |

## Corpus reale e compatibilità

Sette documenti locali, di cui cinque con InDesign in `Creator`, inclusi
due PDF con radice proprietaria Enfocus. Tre intervalli di quattro pagine
per documento, selezionati a inizio, centro e fine, con contesto automatico.
Sono stati verificati i PDF decodificati dall'input inline della richiesta
simulata, usando il preparatore del worker e il serializzatore di produzione.
Il controllo ha confrontato il contenuto con lo snapshot locale.

| Documento (identificativo anonimo) | Pagine nel PDF | Batch verificati | Oggetti di annotazione conservati nei batch |
| --- | ---: | ---: | ---: |
| Editoriale dei replay | 19 | 3/3 | 0 |
| Editoriale annotato del replay M36.3 | 19 | 3/3 | 112 |
| Scolastico del corpus strict | 19 | 3/3 | 0 |
| Narrativa del corpus strict | 44 | 3/3 | 0 |
| Bozza del corpus strict | 12 | 3/3 | 0 |
| Editoriale Enfocus | 104 | 3/3 | 0 |
| Editoriale Enfocus | 226 | 3/3 | 0 |

**21/21 estratti preparati e verificati (100%).** Zero rifiuti e nessuna
incompatibilità osservata nel campione. Sulle pagine inviate coincidono
gli stream di contenuto decodificati, i caratteri del testo nativo con
geometria, MediaBox, CropBox, rotazione e il raster MuPDF a 54 dpi con e
senza annotazioni. Gli oggetti editoriali conservano campi, appearance e
relazioni native, confrontate indipendentemente dai numeri xref. Il
conteggio include oggetti nativi associati come i popup.

Mappe fisiche e ruoli bersaglio/contesto corretti. Hash di sorgenti e
snapshot invariati. Nessun trailer incrementale, dizionario Info,
identificativo PDF, XMP di catalogo o struttura tipizzata di allegato o
metadati nella scansione degli xref. La chiave di catalogo
`/FICL:Enfocus`, presente nei due sorgenti Enfocus, era assente dai sei
estratti. È un esito del percorso di selezione e riscrittura su questi
campioni. Il controllo dei casi con allegati espliciti e dei rifiuti
resta coperto dalle fixture sintetiche M37.1a.

## Replay offline

Per ciascun archivio sono stati ricostruiti i cinque batch originali.
Il worker ha preparato tutti gli estratti attraverso il nuovo percorso.
Le mappe sono state confrontate con quelle registrate. I file inseriti
nel payload simulato hanno superato la stessa verifica di fedeltà del
corpus. Le risposte validate archiviate sono state riprodotte sulla copia
di lavoro con localizzazione, conferma live, comando nativo e Save As.

| Replay | Estratti | Applicate | Confronto con M36.3 a riapertura |
| --- | ---: | ---: | --- |
| M31.1 | 5/5 | **46/46** | Prove di localizzazione, testo, geometrie e annotazioni native identici |
| M36.1 | 5/5 | **31/31** | Prove di localizzazione, testo, geometrie e annotazioni native identici |

**AT-MM-01/02 — PASS** per i replay offline e la persistenza verificata.
Le prove manuali Adobe Acrobat e InDesign restano **NOT RUN** per M37.2.
Le risposte archiviate verificano il percorso locale. La qualità delle
risposte del modello con il nuovo prompt richiede una verifica distinta.

## Misure prestazionali

I 21 batch del corpus sono stati misurati una volta per percorso. La base
riproduce il salvataggio precedente con la stessa selezione di pagine.
Il nuovo tempo comprende preparazione, riscrittura e verifica interna del
worker. Sono esclusi cattura dello snapshot, serializzazione della
richiesta e confronto diagnostico successivo.

| Misura | Prima | Con sanitizzazione |
| --- | ---: | ---: |
| Tempo mediano per estratto | 18,53 ms | 122,47 ms |
| Tempo massimo per estratto | 73,91 ms | 292,34 ms |
| Dimensione mediana | 305.080 byte | 252.865 byte |
| Dimensione totale | 7.820.570 byte | 6.652.653 byte |

Nel campione il totale diminuisce del 14,9%. La mediana di preparazione
aumenta di circa 104 ms. I due replay hanno preparato gli stessi cinque
estratti, da 159.622 a 444.276 byte ciascuno, con tempi osservati tra
60,36 e 212,76 ms.

## Regressioni finali

I cinque input del corpus strict sono disponibili e leggibili in
`tmp/test-corpus-full`. Il percorso è ignorato da Git. La sola raccolta
di `tests.run_suite` ha raccolto **1.708 casi GUI e senza motore** e
**37 casi PDF engine** in processi pytest distinti. I sei casi dipendenti
dal corpus e i cinque casi della guardia d'isolamento sono passati
(**11 passati**). **Suite completa strict — PASS**, come confermato
dall'utente in M37.3a dopo averla eseguita personalmente. Conteggi
finali e durata non sono stati comunicati.

Dalla radice del repository, in PowerShell, il comando per il collaudo
completo è:

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
$env:FUPDF_TEST_CORPUS = (Resolve-Path -LiteralPath 'tmp/test-corpus-full').Path
$env:FUPDF_TEST_CORPUS_STRICT = '1'
New-Item -ItemType Directory -Force -Path 'tmp/suite-v0.20.2' | Out-Null
$env:TEMP = (Resolve-Path -LiteralPath 'tmp/suite-v0.20.2').Path
$env:TMP = $env:TEMP
& .\.venv\Scripts\python.exe -B -m tests.run_suite
```

## Comandi eseguiti e igiene Git

```powershell
$env:PYTHONPATH = 'src;.'
& .\.venv\Scripts\python.exe -B -u -X utf8 tmp/m37_2/audit.py
& .\.venv\Scripts\python.exe -B -u -X utf8 tmp/m37_2/replay.py m31 after
& .\.venv\Scripts\python.exe -B -u -X utf8 tmp/m37_2/replay.py m36 after
& .\.venv\Scripts\python.exe -B -X utf8 tmp/m37_2/compare.py
& .\.venv\Scripts\python.exe -B -m tests.run_suite --collect-only
& .\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp tmp/m37_2/strict `
  tests/test_pytest_no_pdf_engine.py `
  tests/test_document_ir.py::test_real_prova_exact_m24_equivalence_and_offsets `
  tests/test_m24_dehyphenation.py::test_school_all_pages_code_and_localization `
  tests/test_m24_dehyphenation.py::test_novel_json_preserves_words_order_and_expressive_spacing `
  tests/test_m24_paragraphs.py::test_real_documents_order_spacing_and_55_joins `
  tests/test_m24_paragraphs.py::test_prova_twelve_pages_known_missed_boundaries `
  tests/test_structured_text.py::test_real_44_page_document
git diff --check
git diff --cached --exit-code
```

Per i replay e i test IPC, `TEMP` e `TMP` puntavano a `tmp/m37_2`.
Gli script diagnostici, i PDF prodotti e le misure dettagliate sono
locali. I commit contengono file di codice, fixture sintetiche e
documentazione. La scansione dei file consolidati ha riconosciuto una
credenziale simulata già presente in un test. Nessun PDF privato, log di
revisione, archivio di proposte o credenziale effettiva è stato incluso.
Il report privato M36.1 resta fuori da Git. L'indice è vuoto.

Durante M37.2 l'agente ha eseguito solo le verifiche mirate e di
raccolta. Nessuna chiamata API reale, build, modifica della versione,
push, merge, release o lavoro di internazionalizzazione in M37.2.
