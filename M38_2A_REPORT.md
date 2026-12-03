# M38.2a — Proporzioni dell’icona Windows

## Causa individuata

In M38.2, `apply_branding()` caricava `pdpdf.png` (1024 × 1374) come icona globale. La prova offscreen ha confermato che `QIcon` mantiene il rapporto d’aspetto del PNG e quindi restituisce una bitmap **rettangolare** anche quando la misura richiesta è quadrata. Nel backend Windows di Qt 6.11.2, la finestra riceve icone native piccola e grande. Il backend usa `actualSize()`, chiede la bitmap a DPR 1 con le dimensioni native e la converte in `HICON`. Un input rettangolare può quindi arrivare alla Shell e venire adattato alla misura di destinazione. Questo spiega il punto debole del percorso precedente. L’adattamento finale della taskbar sui due monitor resta da osservare su Windows. [QIcon](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QIcon.html) · [Backend Windows di Qt 6.11.2](https://github.com/qt/qtbase/blob/v6.11.2/src/plugins/platforms/windows/qwindowswindow.cpp#L3544-L3569)

| Scala | Richieste fisiche per 16 e 32 px logici | Bitmap dal PNG precedente | Bitmap dall’ICO |
| --- | --- | --- | --- |
| 100% | 16 × 16 e 32 × 32 | 11 × 16 e 23 × 32 | 16 × 16 e 32 × 32 |
| 125% | 20 × 20 e 40 × 40 | 14 × 20 e 29 × 40 | 20 × 20 e 40 × 40 |
| 150% | 24 × 24 e 48 × 48 | 17 × 24 e 35 × 48 | 24 × 24 e 48 × 48 |
| 200% | 32 × 32 e 64 × 64 | 23 × 32 e 47 × 64 | 32 × 32 e 64 × 64 |

## Soluzione e file modificati

- `src/pdf_annotator/app/branding.py` usa `pdpdf.ico` per `QApplication.setWindowIcon()`. La scansione del codice applicativo ha individuato questa sola assegnazione globale e nessuna assegnazione per finestra. Il test conferma che un `QWindow` eredita la stessa icona. Qt e il backend di piattaforma restano responsabili della selezione per DPI, senza gestori personalizzati per i monitor.
- `tests/test_packaging_resources.py` verifica l’ereditarietà dell’icona globale, i sette formati disponibili, la selezione a DPR diversi e il percorso di richiesta nativa, compresi margini trasparenti e centro opaco. Verifica inoltre la stessa risorsa nell’EXE configurato e nel bundle, insieme al plugin `qico.dll`.
- `M38_2A_REPORT.md` registra le verifiche di questa fase.

L’ICO era già quadrato in tutti i sette tagli (16, 24, 32, 48, 64, 128 e 256 px). Il test confronta il rapporto d’aspetto del simbolo con l’originale entro la tolleranza della rasterizzazione e verifica i margini, la trasparenza e la riproducibilità byte per byte. L’ICO, il PNG della schermata iniziale e le risorse della barra interna conservano i byte di M38.2. Dimensioni, colori e layout approvati restano invariati.

## Risultati dei test automatici

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
foreach ($auditScale in @('1','1.25','1.5','2')) {
    $env:QT_SCALE_FACTOR = $auditScale
    & .\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp "tmp/m38_2a-$auditScale" tests/test_packaging_resources.py -k 'resources_and_branding or ico_has_all or global_window_icon or windows_bundle_includes'
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
```

**4 passati e 7 deselezionati per ciascuna scala**, 16 esecuzioni superate in totale. **AT-M38-01 PASS** per caricamento, ereditarietà e resa dell’icona Qt offscreen. **AT-M38-02 PASS** per i controlli statici pertinenti allo spec e alle risorse. `git diff --check` superato e indice Git vuoto. Le modifiche M38.2 preesistenti restano nel working tree.

## Collaudo manuale sulla taskbar Windows

**NOT RUN.** A sessione avviata dai sorgenti, controllare la taskbar sul monitor principale, spostare la stessa finestra sul secondario con DPI differenti e riportarla sul primo. Verificare che il simbolo mantenga le stesse proporzioni durante il passaggio. Il controllo automatico riproduce le richieste Qt per le diverse scale. Il risultato della Shell durante lo spostamento è oggetto del collaudo dell’utente. Suite completa, build dell’EXE, automazione del desktop, commit, push e release fuori ambito.
