# M41.1b — Rifinitura finale della finestra principale

## Interventi

- Il contatore delle pagine usa il nero `#151515` e Courier Prime Bold
  a 13 px logici, la dimensione tipografica della barra di stato. Posizione,
  conteggio e forme localizzate restano quelli della versione precedente.
- La cornice di lavoro ha un contorno nero arrotondato da 2 px logici.
  La fascia superiore azzurra `#87BED5` prosegue nei margini fino alla
  base della barra superiore. I margini laterali sottostanti e quello
  inferiore usano l’avorio `#FCF8E3`. La separazione fra schede e
  visualizzatore conserva i suoi 2 px di ingombro e assume l’antracite
  `#41413D` del visualizzatore. Il filetto nativo del visualizzatore è
  rimosso. I margini di ridimensionamento e il comportamento a finestra
  massimizzata o ripristinata sono quelli esistenti.
- Nella schermata iniziale le voci della barra dei menu, i glifi normali
  dei controlli finestra, il suggerimento di trascinamento, la scorciatoia
  e la versione usano l’avorio del wordmark. Il titolo resta azzurro e gli
  stati interattivi mantengono i colori contestuali già verificati.

## File interessati

- `src/pdf_annotator/app/main_window.py` applica font e colore tramite
  il selettore del contatore e disegna la cornice.
- `src/pdf_annotator/app/theme.py` e `window_chrome.py` applicano i colori
  contestuali del tema alla finestra, ai testi e ai glifi.
- `tests/test_document_chrome_m17a2.py` e `tests/test_ui_localization.py`
  verificano cornice, testo, geometria e transizioni in Qt offscreen.

## Verifiche mirate

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_document_chrome_m17a2.py tests/test_ui_localization.py -k 'contextual_chrome or dark_caption or document_chrome_uses or welcome_button or frame_edges or qt_chrome_owns or main_frame_and_page_count'
git diff --check
git diff --cached --exit-code
~~~

**Esito:** 21 test passati, 60 deselezionati, in 23,93 s.

- **VIEW-07 e AT-I18N-03–05.** Contatore con testo corretto, colore nero,
  Courier Prime Bold a 13 px logici e spazio sufficiente in italiano
  e inglese al 100%, 125%, 150% e 200%.
- **AT-M33.1-01, AT-M33.2-01 e AT-M33.3-01.** Verificati i colori dipinti
  della cornice e dei testi, le aree di ridimensionamento, massimizzazione
  e ripristino in Qt, gli stati dei controlli e il ripristino della
  schermata iniziale con il marchio avorio.
- **Git.** Branch `codex/m41-1-redesign` con indice vuoto. Le modifiche
  preesistenti di M41.1 e M41.1a restano nel checkout.

## Collaudo manuale

**NOT RUN** per la resa degli angoli DWM e della cornice sul desktop Windows.
La suite completa e la compilazione dell’EXE sono fuori dal perimetro.

Dalla radice del progetto in PowerShell, con la `.venv` esistente.

~~~powershell
& '.\.venv\Scripts\python.exe' -m pdf_annotator
~~~

- Controllare i testi e i controlli avorio della schermata iniziale.
- Aprire un PDF e verificare il contatore nero, il bordo superiore azzurro,
  i margini avorio e il fondo antracite intorno alla pagina.
- Massimizzare, ripristinare e ridimensionare da bordi e angoli.
  Chiudere l’ultimo PDF e verificare il ripristino del marchio e della cornice
  della schermata iniziale. Ripetere in italiano e inglese ai DPI usati.
