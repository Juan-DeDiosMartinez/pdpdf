# M41.1c — Rifinitura dei dettagli grafici

## Interventi

- I margini laterali e inferiore, la barra di stato da lavoro, la palette
  laterale e il fondo delle scrollbar del visualizzatore e del pannello
  annotazioni condividono l’avorio `#FCF8E3`. I margini e la palette usavano
  già il colore centrale. La schermata iniziale conserva il fondo
  antracite e le tonalità secondarie continuano a distinguere gli stati.
- Il punto di passaggio da azzurro ad avorio è il bordo superiore del
  pannello delle schede, ricavato dallo stile Qt e riportato nelle
  coordinate della finestra. Il bordo antialias segue la geometria anche
  quando il confine cade fra due pixel fisici, come al 125%. I margini
  di ridimensionamento conservano le dimensioni precedenti.
  [Geometria dei pannelli delle schede in Qt](https://doc.qt.io/qt-6.12/style-reference-containers.html)
- Entrambe le estremità delle scrollbar verticali e orizzontali della
  finestra di lavoro hanno una superficie avorio, un contorno nero e
  uno spessore nero aggiuntivo da 1 px logico a destra e in basso.
  Le frecce provengono dalle risorse Qt già disponibili. Il calcolo
  della misura QSS conserva i rettangoli di scatto e la geometria
  della maniglia. La resa in hover e pressione usa i colori del tema.
  [Sottocontrolli scrollbar in Qt](https://doc.qt.io/qt-6/stylesheet-reference.html)

## File interessati

- `src/pdf_annotator/app/main_window.py` ricava il limite della barra e
  identifica le scrollbar della finestra di lavoro.
- `src/pdf_annotator/app/theme.py` uniforma le superfici e definisce
  l’aspetto dei pulsanti di scatto.
- `tests/test_document_chrome_m17a2.py` e `tests/test_ui_localization.py`
  verificano i colori dipinti, la cornice e le interazioni pertinenti.

## Verifiche mirate

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_document_chrome_m17a2.py tests/test_ui_localization.py -k 'contextual_chrome or scrollbar_end_buttons or frame_edges or main_frame_and_page_count'
git diff --check
git diff --cached --exit-code
~~~

**Esito:** 19 test passati, 64 deselezionati, in 21,47 s.

- **Cornice e transizioni.** Verificati allineamento al pixel sui due lati,
  ridimensionamento, massimizzazione, ripristino e ritorno alla schermata
  iniziale, in italiano e inglese al 100%, 125%, 150% e 200%.
- **Scrollbar.** Confrontati i rettangoli Qt di pulsanti, maniglia, pista e
  aree di avanzamento pagina. Verificati fondo, contorno, ombra, frecce,
  hover, pressione, scatti e trascinamento su entrambi gli assi.
- **Git.** Branch `codex/m41-1-redesign` con indice vuoto e modifiche
  precedenti conservate.

## Collaudo manuale

**NOT RUN** per la resa nativa sul desktop Windows, inclusi gli angoli DWM.
Suite completa e compilazione dell’EXE fuori dal perimetro.

Dalla radice del progetto in PowerShell, con la `.venv` esistente.

~~~powershell
& '.\.venv\Scripts\python.exe' -m pdf_annotator
~~~

- Aprire un PDF e confrontare cornice, barra di stato, palette e scrollbar.
- Controllare sui due lati la giunzione azzurro–avorio durante resize,
  massimizzazione e ripristino, anche con scaling Windows al 125%.
- Aumentare lo zoom per mostrare entrambe le barre. Provare le frecce
  alle quattro estremità e il trascinamento delle maniglie.
