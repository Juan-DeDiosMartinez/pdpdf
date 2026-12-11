# M41.1d — Compattazione della barra di stato

## Misure

Misure in pixel logici in Qt offscreen con una finestra di 760 × 460 px,
un PDF di prova di sei pagine e la stessa geometria prima e dopo.
I valori sono uguali in italiano e inglese al 100%, 125%, 150% e 200%.

| Misura | Prima | Dopo |
| --- | ---: | ---: |
| Barra di stato nella schermata iniziale | 37 | 22 |
| Barra di stato con PDF aperto | 37 | 22 |
| Area utile del visualizzatore con PDF aperto | 365 | 380 |
| Barra con indicatore della revisione visibile | 37 | 26 |
| Area utile del visualizzatore con indicatore della revisione visibile | 365 | 376 |

## Interventi

- `src/pdf_annotator/app/main_window.py` inserisce nella barra il
  pulsante di revisione quando deve essere visibile. Qt considera anche
  i pulsanti permanenti nascosti nel calcolo dell’altezza. Il pulsante
  visibile si dimensiona in base alla propria font e al bordo verticale.
  [Calcolo della geometria di QStatusBar in Qt](https://codebrowser.dev/qt6/qtbase/src/widgets/widgets/qstatusbar.cpp.html#_ZN10QStatusBar8reformatEv)
- `src/pdf_annotator/app/theme.py` compatta gli spazi verticali in entrambe
  le configurazioni e conserva i fondi avorio e antracite. La riga è
  dimensionata dalle metriche della font, dai componenti presenti e
  dal margine verticale di Qt. Il contatore mantiene Courier Prime Bold
  a 13 px logici, il nero e l’allineamento a destra. La maniglia Qt e le
  aree della cornice restano disponibili.
- `tests/test_ui_localization.py` verifica l’altezza, la leggibilità del
  contatore, il rapporto tra altezza della barra e spazio del visualizzatore,
  la maniglia, la comparsa e la scomparsa dell’indicatore di revisione e le
  transizioni tra schermata iniziale e finestra di lavoro.

## Verifiche mirate

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_ui_localization.py tests/test_document_chrome_m17a2.py tests/test_review_dialog.py -k 'main_frame_and_page_count or frame_edges or monitor_minimizes_independently or monitor_save_as_tab_switch'
git diff --check
git diff --cached --exit-code
~~~

**Esito:** 18 test passati, 87 deselezionati, in 29,17 s.

- **VIEW-07, AT-M33.1-01, AT-M33.3-01 e AT-I18N-03–05.** Verificati
  contatore, spazio utile e transizioni in italiano e inglese a tutte
  e quattro le scale richieste.
- **Ridimensionamento e revisione.** Verificati le aree della cornice,
  la presenza della maniglia e il ripristino del monitor attraverso il
  pulsante di stato.
- **Git.** Branch `codex/m41-1-redesign` con indice vuoto e modifiche
  M41.1–M41.1c conservate.

## Collaudo manuale

**NOT RUN** per la resa nativa sul desktop Windows. Suite completa e
compilazione dell’EXE fuori dal perimetro.

Dalla radice del progetto in PowerShell, con la `.venv` esistente.

~~~powershell
& '.\.venv\Scripts\python.exe' -m pdf_annotator
~~~

- Confrontare l’altezza della barra con e senza un PDF aperto.
- Verificare che il contatore sia centrato, leggibile e privo di
  troncamenti ai rapporti di scaling Windows usati.
- Provare il ridimensionamento dal bordo e dalla maniglia e, se presente
  una revisione, l’apertura del relativo monitor dalla barra.
