# fuPDF M36.2 — Recupero bidirezionale del contesto multimodale

## Esito

Il replay del job M36.1 applica **30 proposte su 31**, con un unico scarto e zero errori di applicazione. La proposta 23 corregge la prima occorrenza di `offine` a p. 257, con la motivazione nativa associata. La proposta 14 a p. 253 conserva il rifiuto `target_not_found_in_native_text`. M31.1 conferma **46 applicazioni su 46**, con localizzazioni e geometrie identiche. Il branch `codex/m36-multimodal-localization` parte da `ca26f51`.

## Condizioni di ammissibilità

- Il recupero interviene solo quando il controllo letterale del lato corrispondente fallisce nel run del candidato. A sinistra legge al massimo l’ultima riga di contenuto del run immediatamente precedente. A destra conserva la proiezione M31.1 della prima riga del run successivo.
- Il controllo condiviso richiede che la riga finale sia composta da un singolo marcatore tabulato e che il run successivo inizi con lo stesso testo. Ogni carattere, tabulazione inclusa, deve avere lo stesso quadrilatero. Le righe di confine e la riga di contenuto precedente devono condividere blocco e orientamento. Una seconda riga precedente composta dallo stesso marcatore rende il collegamento inammissibile.
- Il marcatore deve ricadere nella fascia della riga precedente. Un corpo della risposta staccato dal tab di oltre l’altezza del tab viene trattato come separato. I percorsi di controllo tra riga, marcatore e corpo devono essere liberi da separazioni grafiche. La grafica è letta su richiesta dal solo contenuto di pagina, così le annotazioni già applicate non cambiano la conferma live.
- Il confronto testuale vede una copia del marcatore e si ferma ai separatori strutturali. Gli stessi controlli di parola, contesto e unicità si applicano dopo il recupero. Il worker usa lo stesso `PageMatcher` sullo snapshot e sul documento live. Candidati, intervalli, quad e segmentazione ordinaria restano invariati.

Il codice è nei moduli `review_localization_text.py`, `review_localization.py` e `review_application.py` del worker. La fixture mirata è in `tests/m21_review_fixtures.py`. Revisione testuale, prompt, contratto delle proposte e motore delle annotazioni sono invariati. L’audit M36.1 rimane nella documentazione locale. [Report M31.1](M31_1_REPORT.md) · [Documentazione PyMuPDF](https://pymupdf.readthedocs.io/en/latest/functions.html#Page.get_bboxlog)

## Replay e verifica a riapertura

I replay usano i cinque risultati validati di ciascun archivio e verificano l’uguaglianza con le proposte aggregate. Lo snapshot rigenerato dai byte originali ha 19 pagine e SHA-256 `568985125adb0db8e0f4139cd4620e30829c96016d6341d8bb60433ed5603020`, uguale ai due manifest. I frame in memoria esercitano localizzazione, controllo dei conflitti, conferma live, dispatcher nativo, lookup e Save As del worker produttivo, compresi il validatore di salvataggio e la riapertura. Il PDF sorgente mantiene SHA-256 `c7cbcbe0afcd1527e2d0a5a9a26b20218e45e4cdb93f07cafe9cc5939c150a85`.

| Revisione | Applicate con `ca26f51` | Applicate con M36.2 | Verifica |
|---|---:|---:|---|
| M31.1 | 46/46 | 46/46 | Tutte le prove di localizzazione e tutti gli stati live coincidono con la base e con il replay finale di M31.1. |
| M36.1 | 29/31 | 30/31 | Le 29 prove riuscite restano identiche. La 14 conserva stato e motivo. La 23 passa da due candidati senza conferme a due candidati con una conferma. |

Il confronto dei quattro PDF riaperti attesta contenuto di pagina, RAWDICT del solo contenuto, CropBox, rotazione e raster senza annotazioni invariati sulle 19 pagine. Le annotazioni originali e quelle già presenti nei due replay di base mantengono tipo, testo, rettangoli, vertici, risposte associate e presenza del popup. Per la sola proposta 23 il PDF aggiunge un intervento nativo composto dal commento di sostituzione `offline`, dal contrassegno `/StrikeOut` e dalla risposta `/R` associata con testo `Manca la lettera l nel termine «offline».` Il contrassegno coincide con il run 25, intervallo `[3, 9)`, quad con rettangolo `(119.055, 522.265, 141.555, 532.867)` pt. Il rendering Poppler della p. 257 mostra i due `offine` contrassegnati su righe distinte.

Il PDF per la verifica indipendente è nella directory ignorata `tmp/m36_2/m36-after/`, con nome `fuPDF-M36.2-revisione-annotata.pdf` e SHA-256 `bb1c5517b4dfcf985c169258d456c35cea5ff82ba90bab0f5f63d6da21b446e3`.

**Verifica indipendente PASS**, come indicato nella richiesta di consolidamento M36.3.

## Test positivi e negativi

La fixture positiva a sinistra conserva i due candidati e conferma solo A con l’enunciato della domanda. Intervallo e quad di A coincidono con la ricerca senza recupero. Il caso positivo a destra continua a confermare il bersaglio con la risposta successiva. Le fixture negative coprono coordinate diverse del marcatore e del tab, blocco e orientamento diversi, domanda o risposta in una colonna distinta, riquadri separati, barriere orizzontali e verticali, marcatore differente, duplicazioni consecutive senza corpo e contesto destro contraddittorio. Due candidati compatibili anche dopo il recupero conservano `ambiguous` e `context_not_unique`.

## Prestazioni

Tempi in secondi, misurati sullo stesso sorgente e sugli stessi archivi in Python 3.14.10 e PyMuPDF 1.28.2. La localizzazione è la somma delle 46 o 31 richieste di prova sullo snapshot. L’applicazione comprende tale somma, controllo conflitti, riconferma, mutazioni e lookup. Save As è misurato a parte.

| Replay | Localizzazione base → M36.2 | Applicazione base → M36.2 | Save As base → M36.2 |
|---|---:|---:|---:|
| M31.1 | 5,83 → 5,74 | 22,25 → 21,74 | 1,32 → 1,30 |
| M36.1 | 3,72 → 3,62 | 13,38 → 13,29 | 1,23 → 1,38 |

Un controllo separato localizza le proposte raggruppate per pagina sullo stesso snapshot. La mediana di cinque passaggi, dopo un riscaldamento, passa da **2,410 a 2,418 s** per M31.1 (+0,3%) e da **1,865 a 1,985 s** per M36.1 (+6,4%). Questa misura isola estrazione e matching. Il replay completo M36.2 include una mutazione in più sul secondo archivio. I tempi del replay completo sono osservazioni singole e risentono del carico locale.

## Comandi e accettazione

- Con `PYTHONPATH=tmp/m36_2/base/src;.` sulla base e `PYTHONPATH=src;.` per M36.2, `& .venv/Scripts/python.exe -B -X utf8 tmp/m36_2/replay.py m31 before` e `m36 before`, poi `m31 after` e `m36 after` → **PASS** per tutti e quattro i replay.
- `& .venv/Scripts/python.exe -B -X utf8 tmp/m36_2/verify.py` con `PYTHONPATH=src;.` → **PASS** per confronti di geometria, motivazione e contenuto alla riapertura.
- Con gli stessi `PYTHONPATH` dei replay, `& .venv/Scripts/python.exe -B -X utf8 tmp/m36_2/benchmark.py before` e `after` → cinque misure utili per archivio e versione, mediane riportate sopra.
- `pdftoppm -f 17 -l 17 -r 120 -png tmp/m36_2/m36-after/fuPDF-M36.2-revisione-annotata.pdf tmp/m36_2/annotata` → ispezione visiva della pagina stampata 257 completata.
- Con `QT_QPA_PLATFORM=offscreen`, `& .venv/Scripts/python.exe -B -m pytest -q -p tests.pytest_no_pdf_engine --basetemp tmp/m36_2/pytest_marker_final tests/test_review_application.py -k repeated_label` → **1 passato**. La fixture contiene il controllo positivo bidirezionale e i singoli casi negativi.
- Con `QT_QPA_PLATFORM=offscreen`, `& .venv/Scripts/python.exe -B -m pytest -xq --tb=short -p tests.pytest_no_pdf_engine --basetemp tmp/m36_2/pytest_final tests/test_review_application.py tests/test_review_snapshot.py tests/test_textual_review_application.py tests/test_editorial_localization.py` → **46 passati**. Il primo tentativo nel sandbox è stato interrotto. La ripetizione ha usato IPC locale autorizzata e risposte simulate.
- **AT-MM-01/02 PASS** per le verifiche di questa milestone. Gate manuali Acrobat e InDesign **NOT RUN**.
- `git diff --check` → **PASS**. Indice Git vuoto. PDF e artefatti diagnostici sono esclusi da Git. Nessuna chiamata API, suite completa, build, avvio dell’EXE, automazione del desktop, commit, push o release.

## Limitazioni

Il recupero attraversa un solo confine con un marcatore ripetuto e riconoscibile. Risposte staccate, contesti su più confini e riquadri con grafica poco risolvibile possono restare ambigui. Il controllo grafico usa rettangoli del contenuto e può scartare situazioni in cui la separazione apparente è un effetto di una forma complessa. La ricomposizione della chiamata JavaScript è riservata a M36.3.
