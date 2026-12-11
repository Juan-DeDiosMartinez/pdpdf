# M41.1e — Riduzione delle superfici chiare

## Interventi

- I margini laterali sotto la barra superiore, il margine inferiore,
  la barra di stato e il fondo delle scrollbar di lavoro usano
  l’antracite `#41413D` del visualizzatore PDF. La transizione dalla
  fascia azzurra continua a seguire la geometria del pannello delle schede.
- Il contatore e i messaggi di stato usano l’avorio `#FCF8E3`.
  L’indicatore della revisione usa avorio sul fondo antracite e nero sui
  fondi chiari già previsti per hover e pressione. La barra mantiene
  22 px logici nella configurazione ordinaria e si adatta a 26 px con
  l’indicatore della revisione nelle misure Qt offscreen.
- Le scrollbar di lavoro conservano maniglia e pulsanti avorio,
  contorni e ombra neri e i colori interattivi esistenti. Quattro
  PNG trasparenti disegnati nel nero del tema `#151515` sostituiscono
  le frecce Qt, che usavano una tonalità diversa. I glifi mantengono
  il riquadro di 7 × 7 px logici e le aree cliccabili Qt.
- L’azzurro della barra superiore, la palette avorio, la tipografia
  e la schermata iniziale conservano l’aspetto approvato. Le regole
  delle scrollbar sono limitate ai controlli già contrassegnati come
  appartenenti alla finestra di lavoro.

## File interessati

- `src/pdf_annotator/app/theme.py` applica le variazioni cromatiche con
  i colori esistenti.
- `src/pdf_annotator/assets/scrollbar/` contiene i quattro glifi.
  `pyproject.toml`, `packaging/windows/pdpdf.spec` e
  `packaging/windows/build_environment.py` li includono e li verificano
  nella distribuzione.
- `tests/test_document_chrome_m17a2.py`, `tests/test_ui_localization.py`
  e `tests/test_packaging_resources.py` verificano superfici,
  transizioni, scrollbar e inclusione dei glifi.

## Verifiche mirate

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_document_chrome_m17a2.py tests/test_ui_localization.py tests/test_packaging_resources.py -k 'contextual_chrome or scrollbar_end_buttons or main_frame_and_page_count or windows_bundle_includes'
git diff --check
git diff --cached --exit-code
~~~

**Esito:** 12 test passati, 88 deselezionati, in 20,80 s.

- **Cornice e barra di stato.** Campionamento dei colori, allineamento
  sui due lati, leggibilità del contatore e dell’indicatore di revisione,
  altezza della barra e transizioni in italiano e inglese al 100%, 125%,
  150% e 200%.
- **Scrollbar.** Colori di pista, maniglia, frecce e pulsanti, hover e
  pressione, confronto delle geometrie Qt, scatti e trascinamento su
  entrambi gli assi.
- **Risorse e Git.** Inclusione dei PNG verificata staticamente nella
  ricetta e nel package Python. Branch `codex/m41-1-redesign`,
  indice vuoto e modifiche precedenti conservate.

## Collaudo manuale

**NOT RUN** per la resa nativa sul desktop Windows. Suite completa e
compilazione dell’EXE fuori dal perimetro.

Dalla radice del progetto in PowerShell, con la `.venv` esistente.

~~~powershell
& '.\.venv\Scripts\python.exe' -m pdf_annotator
~~~

- Aprire un PDF e confrontare margini, sfondo del visualizzatore, barra
  di stato e piste delle scrollbar. Controllare il contatore e, se
  presente, l’indicatore della revisione.
- Aumentare lo zoom per mostrare entrambe le barre di scorrimento. Provare
  frecce e maniglie, anche con scaling Windows al 125%.
- Ridimensionare, massimizzare e ripristinare per controllare la
  giunzione azzurro–antracite sui due lati. Chiudere l’ultimo documento
  per verificare il ritorno alla schermata iniziale.
