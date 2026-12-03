# M38.2 — Rebranding dell’applicazione a pdpdf

## Implementato

- `pdpdf` è il nome pubblico dell’applicazione. Il codice Python condivide un’unica costante per il nome Qt, il titolo, l’accessibilità, la schermata iniziale, il dialogo di errore, l’help CLI, i log di avvio e chiusura e il fallback autore delle nuove annotazioni manuali. L’autore Windows valido resta prioritario.
- La barra usa due immagini distinte in riquadri logici di 18 × 24 e 61 × 24 px, con 6 px di distanza. Qt mantiene il rapporto d’aspetto nel ridimensionamento. La schermata iniziale usa il PNG del simbolo, come l’icona globale Qt. La ricetta Windows usa l’ICO derivato dal solo simbolo. Palette, font e glifi degli strumenti conservano i valori della baseline.
- Le ricette Windows usano `pdpdf.spec`, `pdpdf.exe` e la cartella `pdpdf/`. Il workpath della build applicativa è separato dagli output precedenti. `FileDescription` e `ProductName` sono `pdpdf`, `OriginalFilename` è `pdpdf.exe`. Controlli di provenienza, inventario e contenuti ammettono le nuove risorse del bundle. La versione di progetto resta `0.20.2`. La prima release pubblica con questo nome è prevista come `v0.21.0` dopo l’internazionalizzazione.
- Per gli artefatti futuri, la procedura documenta `pdpdf-<versione>-windows-x64.zip`, `pdpdf-<versione>-windows-x64-sources.zip` e `pdpdf-source-<commit>.zip`. Restano le ricevute, gli hash, le licenze, gli avvisi e il legame col sorgente corrispondente.
- README, informativa privacy, guide correnti e metadati descrivono pdpdf e il rapporto con fuPDF. I link GitHub operativi conservano lo slug corrente fino a M38.4. [M38.1](M38_1_REPORT.md) conserva l’inventario e le evidenze con i percorsi locali personali redatti. I due report locali preesistenti sono rimasti intatti.

## Risorse grafiche

I quattro originali forniti sono stati copiati byte per byte in `src/pdf_annotator/assets/branding/`. L’ICO deriva dal PNG del simbolo e il test lo rigenera in memoria ottenendo gli stessi byte. Il bundle Windows carica i due PNG e l’ICO. Gli SVG sono master sorgente. [QIcon e gestione delle dimensioni](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QIcon.html)

| File | Formato e dimensioni | Uso |
| --- | --- | --- |
| `pdpdf.svg` | SVG, viewBox 412 × 552,857143 | Master del simbolo. |
| `pdpdf.png` | PNG trasparente, 1024 × 1374 px | Simbolo Qt, barra, schermata iniziale e generazione ICO. |
| `pdpdf-wordmark.svg` | SVG, viewBox 764 × 300 | Master del wordmark separato. |
| `pdpdf-wordmark.png` | PNG trasparente, 1024 × 402 px | Wordmark della barra. |
| `pdpdf.ico` | ICO con PNG a 32 bit, 16, 24, 32, 48, 64, 128 e 256 px quadrati | Risorsa Windows. SHA-256 `db3b50f111ef72604e349f9e950ee5cf5f220e1b84ac5122001fca683dd95559`. |

**Contrasto da riesaminare.** Sullo sfondo antracite `#1F232A`, misurando i pixel opachi del PNG, il blu `#145BA7` dà **2,32:1** e il corallo `#F16748` dà **5,09:1**. La porzione blu è poco leggibile alla scala della barra. I colori sono quelli dei file forniti. Resta il collaudo visivo manuale in Windows.

## Identificatori preservati e occorrenze residue

| Occorrenza | Motivo |
| --- | --- |
| `/fuPDFCorrection`, manifest v1 e profili `fuPDF-correction-v1` e `unverified-fuPDF-correction` | Riconoscimento e modifica delle correzioni esistenti, con motivazioni native e relazioni di gruppo. Preservati anche gli autori storici. |
| `%LOCALAPPDATA%\fuPDF\review-jobs`, schemi e ID dei job, `fuPDF/OpenAI` | Una sola radice per gli archivi esistenti e la stessa credenziale Windows. Nessuna migrazione o copia. |
| `fuPDF-m26.4-local-v1`, prefissi temporanei `.fupdf-text-`, `fupdf-review-` e `fupdf-derived-` | Identificatori tecnici esistenti, senza ruolo nel marchio pubblico. |
| `pdf_annotator`, `personal-pdf-annotator`, `pdf-annotator`, IPC e MIME degli appunti | Contratti tecnici mantenuti. Le directory dei motori PDF, del dominio e dei servizi sono identiche a HEAD. |
| `FUPDF_BUILD_MODE`, `FUPDF_SYSTEM_VC_RUNTIME`, `FUPDF_TEST_CORPUS`, `FUPDF_TEST_CORPUS_STRICT`, `FUPDF_TEST_ACROBAT_REFERENCE`, `FUPDF_M32_SCREENSHOTS`, `fupdf-suite-` e cache di sviluppo documentate | Invocazioni e fixture esistenti. |
| `%LOCALAPPDATA%\fuPDF\logs` e log precedenti | Dati storici intatti. I nuovi log si scrivono in `%LOCALAPPDATA%\pdpdf\logs` con ripiego `%TEMP%\pdpdf\logs`. |
| URL GitHub con `fuPDF`, note e download delle release precedenti, report, fixture e tre file grafici storici `fupdf.png`, `fupdf.ico` e `wordmark.png` | Continuità dei link operativi e provenienza storica. I vecchi file grafici restano consultabili dai report, fuori dagli elenchi di risorse della build Windows e del package Python. I testi di licenza e le attribuzioni storiche sono conservati. |

## Risultati dei test

Comandi dalla radice del checkout. Durante le prove con worker, `TEMP` e `TMP` puntavano a una directory di lavoro ignorata da Git. I test Qt usano `QT_QPA_PLATFORM=offscreen` ed eventi sintetici in processo.

```powershell
New-Item -ItemType Directory -Force -Path tmp/m38_2 | Out-Null
$env:QT_QPA_PLATFORM = 'offscreen'
$env:TEMP = (Resolve-Path -LiteralPath 'tmp/m38_2').Path
$env:TMP = $env:TEMP

& .\.venv\Scripts\python.exe -B -I packaging/windows/prepare.py
& .\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp tmp/m38_2/base tests/test_packaging_resources.py tests/test_packaging_environment.py tests/test_packaging_bootstrap.py tests/test_windows_author.py tests/test_windows_credentials.py tests/test_review_store.py tests/test_protocol.py tests/test_annotation_clipboard_m91.py tests/test_welcome_panel_m33_3.py tests/test_document_chrome_m17a2.py
& .\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp tmp/m38_2/final-packaging tests/test_packaging_bootstrap.py tests/test_packaging_resources.py
& .\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp tmp/m38_2/legacy tests/test_motivated_corrections_m192.py tests/test_derived_documents.py

foreach ($auditScale in @('1','1.25','1.5')) {
    $env:QT_SCALE_FACTOR = $auditScale
    & .\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp "tmp/m38_2/dpi-$auditScale" tests/test_document_chrome_m17a2.py::test_document_chrome_uses_one_menu_and_tab_row_without_legacy_toolbar tests/test_welcome_panel_m33_3.py
}

& .\.venv\Scripts\python.exe -B -m pdf_annotator --help
```

| Controllo | Esito |
| --- | --- |
| Qt, packaging statico, bootstrap, autore, vault simulato, ledger, IPC e appunti | **87 passati**. Ricontrollo finale packaging e bootstrap **16 passati**, inclusa la nuova verifica del ripiego dei log. Help CLI espone `usage: pdpdf`. |
| DPI Qt a 100%, 125% e 150% | **5 passati per scala**. Geometria, proporzioni, trasparenze, allineamento e apertura della schermata iniziale. |
| Correzioni native, motivazioni e derivazione | **61 passati**. Separatamente è stato generato un PDF con Replace e motivazione con i sorgenti della candidata fuPDF `19dbd67`. Il test esistente di riapertura ha usato una copia di quel PDF con i sorgenti pdpdf. Riconoscimento, cancellazione, undo, Save As con identico inventario nativo e redo sono passati. |
| Controlli statici finali | Originali grafici confrontati byte per byte, sintassi PowerShell verificata e `git diff --check` superato. Indice vuoto. |
| Tentativi iniziali | Una prima esecuzione dei gruppi è stata fermata in setup perché mancava la directory padre di `--basetemp`. La ripetizione con la directory creata ha prodotto gli esiti sopra. Nella verifica fra versioni, il venv del candidato era privo di pytest e la prima fixture di riapertura aveva una firma incompleta. Le prove sono passate con il venv di test del checkout e la firma corretta. |

**Accettazione.** AT-M38-01 PASS per layout e identità offscreen, con il difetto di contrasto indicato e qualifica visiva Windows **NOT RUN**. AT-M38-02 PASS per ricette, test statici e risorse, con build e PE finale **NOT RUN**. AT-M38-03 PASS sui casi automatizzati, incluso il PDF prodotto dai sorgenti fuPDF. AT-M38-04 PASS per regressioni locali e vault simulato, con dati reali dell’utente **NOT RUN**. AT-M38-05–08 **NOT RUN**. Questa fase non include la suite completa, build EXE, automazione del desktop, prove Adobe, migrazioni, pubblicazione o internazionalizzazione.

## Collaudo manuale dai sorgenti

Avviare dalla radice del checkout, in una normale sessione Windows.

```powershell
$env:PYTHONPATH = 'src'
& .\.venv\Scripts\python.exe -B -m pdf_annotator
```

Alle scale Windows 100%, 125% e 150% verificare simbolo, wordmark e leggibilità del blu sulla barra, anche con finestra stretta. Controllare la schermata iniziale, aprire un PDF fuPDF di prova con motivazione e usare **Salva con nome** su una copia per il confronto. La qualifica dell’icona Shell e delle risorse PE richiede la candidata compilata della fase successiva.
