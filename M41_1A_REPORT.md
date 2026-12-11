# M41.1a — Rifinitura cromatica e uniformazione delle superfici

## Implementato

- Lo sfondo condiviso `#41413D` unifica schermata iniziale, barra superiore,
  barra di stato e area circostante il PDF. A finestra ripristinata la
  schermata iniziale ha un contorno nero arrotondato da 2 px logici entro
  i margini di ridimensionamento esistenti. A finestra massimizzata segue
  il comportamento a filo dello schermo già previsto dalla cornice.
- Nella schermata iniziale il titolo è azzurro `#87BED5`. Testi
  secondari, voci della barra dei menu e glifi dei controlli finestra
  in stato normale sono bianchi `#FFFFFF`. Il pulsante di apertura
  conserva la superficie azzurra, l’icona e il testo neri, il bordo e
  l’ombra. Posizioni e dimensioni degli elementi centrali sono quelle
  di M41.1.
- All’apertura della prima scheda la barra superiore torna azzurra con
  voci dei menu e controlli finestra neri. Le palette avorio, le schede e
  la barra di stato da lavoro mantengono l’aspetto di M41.1.
  La chiusura dell’ultima scheda ripristina la schermata iniziale.
- Le varianti scure del wordmark e del logo completo cambiano esclusivamente
  il riempimento del tracciato delle lettere esterne da `#101010` ad
  avorio `#FCF8E3`. Gli SVG originali, il simbolo con le sue lettere
  interne e l’ICO di Windows rimangono identici. Le nuove varianti
  passano attraverso lo stesso preparatore Qt SVG. La distribuzione
  Python include master e PNG, il portabile include i PNG.

## File interessati

- `src/pdf_annotator/app/theme.py`, `main_window.py`, `window_chrome.py`
  e `ui_chrome.py` applicano i colori contestuali e disegnano il contorno.
- `src/pdf_annotator/app/branding.py` e `welcome_panel.py` selezionano gli
  asset. `src/pdf_annotator/viewer/pdf_view.py` mantiene leggibili gli
  errori del visualizzatore sul nuovo sfondo.
- `src/pdf_annotator/assets/branding/` contiene i nuovi
  `pdpdf-wordmark-dark.svg`, `pdpdf-wordmark-dark.png`,
  `pdpdf-logo-dark.svg` e `pdpdf-logo-dark.png`.
- `packaging/windows/prepare.py`, `packaging/windows/pdpdf.spec`,
  `packaging/windows/build_environment.py` e `pyproject.toml` integrano
  la generazione e la distribuzione delle risorse.
- `tests/test_document_chrome_m17a2.py` e
  `tests/test_packaging_resources.py` verificano superfici, controlli
  finestra, transizioni e asset.

## Verifiche mirate

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_document_chrome_m17a2.py tests/test_welcome_panel_m33_3.py tests/test_packaging_resources.py tests/test_ui_localization.py -k 'contextual_chrome or dark_caption or document_chrome_uses or welcome_button or frame_edges or qt_chrome_owns or test_welcome_stays or test_welcome_drop or branding or global_window_icon or ico_has or offscreen_small_window'
~~~

**Esito:** 33 passati, 61 deselezionati, in 20,04 s.

- **AT-M33.1-01, AT-M33.2-01 e AT-M33.3-01.** Verificati contorno, margini
  di resize, colori delle barre, glifi e stati del pulsante di chiusura
  e di apertura, passaggio al documento e ritorno alla schermata iniziale.
- **AT-I18N-03–05.** Verificata la finestra stretta in italiano e inglese
  al 100%, 125%, 150% e 200% in Qt offscreen.
- **Risorse.** Verificate le variazioni esatte agli SVG, la riproducibilità
  dei PNG, la decodifica dell’ICO e l’inclusione nella ricetta.
  Dopo la rigenerazione delle risorse l’ICO coincide byte per byte con
  quello presente all’avvio di M41.1a.
- **Git.** `git diff --check` e `git diff --cached --exit-code` passati.
  Branch `codex/m41-1-redesign`, indice vuoto. Le modifiche M41.1 e i
  due rapporti preesistenti restano nel checkout.

## Collaudo manuale

**NOT RUN** per la resa della cornice e degli angoli DWM su desktop Windows.
La suite completa e la compilazione dell’EXE sono fuori dal perimetro.

Dalla radice del checkout in PowerShell, con la `.venv` esistente.

~~~powershell
& '.\.venv\Scripts\python.exe' -m pdf_annotator
~~~

- Controllare fondo, contorno e leggibilità delle voci dei menu e dei
  controlli di finestra a 100%, 125%, 150% e 200%, anche in inglese.
- Aprire due PDF. Verificare barra azzurra, wordmark nero, palette avorio
  e fondo antracite intorno alle pagine. Chiudere entrambe le schede e
  verificare il ritorno delle barre antracite e del wordmark avorio.
- Provare focus da tastiera, minimizzazione, massimizzazione, ripristino
  e ridimensionamento su bordi e angoli.
