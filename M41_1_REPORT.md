# M41.1 — Redesign grafico di pdpdf

## Implementato

Il tema rétro neo-brutalista si applica alla finestra principale, alla barra
superiore con il marchio, ai menu, alle schede, alla barra di ricerca, alla
palette e ai controlli contestuali, alle annotazioni, alle miniature di
**Dividi ed estrai pagine**, al margine intorno al PDF, alla barra di stato e
alla schermata iniziale. Le azioni e i widget esistenti conservano i propri
collegamenti. Il tema usa colori distinti per passaggio del puntatore,
pressione, attivazione, selezione, focus da tastiera e disabilitazione.

Il progetto aveva già una cornice Qt senza barra nativa. M41.1 conserva
quella cornice, i controlli di finestra, le aree di ridimensionamento e la
delega a Windows per spostamento e ridimensionamento. Il PNG approvato ha
guidato le scelte visive. Le conferme mantengono i ruoli e la disposizione
dei pulsanti Qt e ricevono le regole comuni applicabili. Il loro redesign
dedicato resta per una milestone successiva.

### Palette e misure

| Ruolo | Valori |
| --- | --- |
| Avorio base, pannelli, campi e fondo del visualizzatore | `#FCF8E3`, `#F5EFD6`, `#FFFCF1`, `#DAD4C3` |
| Azzurro principale e stati di selezione, hover e pressione | `#87BED5`, `#C4E1EC`, `#E3EFF1`, `#A5CCD9` |
| Testo e bordi principali, testo secondario, disabilitato e divisori | `#151515`, `#514D42`, `#767061`, `#9A9381` |
| Focus e glifi attivi | `#23566A` |
| Esito positivo, avviso e testo di errore | `#91CEBB`, `#F18B57`, `#8B361E` |

Avorio, azzurro e nero corrispondono ai colori principali campionati nel
mockup. Gli SVG mantengono i loro colori originali, compreso l’azzurro
`#7CC3EF` del marchio. Gli spessori principali sono 2 px logici, il raggio
standard è 6 px e la spaziatura compatta di base è 4 px. I bordi secondari
sono da 1 px. Il divisore del pannello annotazioni conserva la fascia di
ridimensionamento da 7 px e la linea centrale da 1 px. Le barre di
scorrimento usano 12 px nella finestra principale e 10 px nelle miniature.

L’ombra nera solida, spostata di 3 px logici a destra e in basso, è riservata
al pulsante di apertura della schermata iniziale e alle palette già
sovrapposte al visualizzatore. Le superfici dell’interfaccia sono opache e
piane. Il documento e le sue sovrapposizioni conservano colori, geometria e
tipografia.

### Font e risorse

Courier Prime Bold a 14 px logici caratterizza le voci della barra dei menu
e il pulsante di apertura. Il titolo iniziale usa Courier Prime Bold a
26 px. Source Sans 3 Regular a 14 px serve i menu a discesa, il testo
operativo e i pannelli. La barra di stato e la finestra delle miniature
usano 13 px. Il carattere proporzionale mantiene compatte le voci lunghe
nelle due lingue. Si riusano i TTF originali già distribuiti e registrati
privatamente da Qt, con gli avvisi di copyright e le licenze SIL OFL 1.1.
La OFL consente la distribuzione dei font insieme al software con questi
avvisi. [Testo ufficiale SIL OFL](https://openfontlicense.org/open-font-license-official-text/)

Gli SVG allegati sono stati copiati byte per byte. Il preparatore Windows
genera i PNG trasparenti a tre volte le dimensioni del `viewBox` e l’ICO a
16, 24, 32, 48, 64, 128 e 256 px. L’ICO centra il simbolo preservandone le
proporzioni. La barra usa simbolo e wordmark separati, la schermata iniziale
usa il logo completo. La distribuzione Python include i tre master attivi.
Il portabile usa i PNG e l’ICO. Qt SVG serve soltanto durante la
preparazione delle risorse, tramite la dipendenza PySide6 già fissata.
[Riferimento QSS](https://doc.qt.io/qt-6/stylesheet-reference.html) · [QGraphicsEffect](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QGraphicsEffect.html)

## File modificati

| Percorso | Modifica |
| --- | --- |
| `src/pdf_annotator/app/theme.py`, `typography.py`, `ui_chrome.py` | Palette, QSS, ombre, font, stati e contrasto delle icone. |
| `src/pdf_annotator/app/main_window.py`, `window_chrome.py`, `welcome_panel.py`, `branding.py` | Applicazione del tema e del marchio nella cornice e nella schermata iniziale. |
| `src/pdf_annotator/app/annotation_sidebar.py`, `page_thumbnails.py`, `derivation_dialog.py`, `review_dialog.py` | Fondi e stati dei pannelli, densità delle miniature, uso delle regole condivise nei dialoghi. |
| `src/pdf_annotator/viewer/pdf_view.py`, `sticky_notes.py` | Sfondo esterno al PDF e separazione della grafica delle note dal tema della finestra. |
| `src/pdf_annotator/assets/branding/` | `pdpdf-icon.svg`, `pdpdf-wordmark.svg`, `pdpdf-logo.svg`, i tre PNG `pdpdf.png`, `pdpdf-wordmark.png`, `pdpdf-logo.png` e `pdpdf.ico`. |
| `packaging/windows/prepare.py`, `pdpdf.spec`, `build_environment.py`, `pyproject.toml`, `THIRD_PARTY_NOTICES.md` | Generazione riproducibile, inventario delle risorse distribuite e attribuzioni. |
| `tests/test_document_chrome_m17a2.py`, `test_visual_polish_m17a2.py`, `test_sticky_note_reader.py`, `test_derivation_ui.py`, `test_ui_localization.py`, `test_packaging_resources.py` | Verifiche mirate di stati, densità, ridimensionamento, risorse, DPI e regressioni pertinenti. |
| `M41_1_REPORT.md` | Esiti e checklist di collaudo. |

## Verifiche automatiche

### Qt offscreen

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_document_chrome_m17a2.py tests/test_welcome_panel_m33_3.py tests/test_packaging_resources.py tests/test_visual_polish_m17a2.py tests/test_derivation_ui.py tests/test_ui_localization.py tests/test_sticky_note_reader.py -k 'not review_language_contract and not review_language_uses_effective_fallback and not review_language_settings_reject_uncontrolled_values and not hit_box_across_transforms and not dismissal_and_internal and not wrong_identity and not tool_and_pan_precedence'
~~~

La selezione copre le azioni della finestra, apertura e ritorno alla
schermata iniziale, palette e icone, lettura delle note, pannelli e
scorrimento, salvataggio e derivazione bilingue e presentazione del flusso
di revisione con trasporto simulato. Copre inoltre il tema in italiano e
inglese al 100%, 125%, 150% e 200% in sottoprocessi Qt offscreen.

**Esito:** 217 passati, 83 deselezionati, in 100,97 s. Durante il lavoro il
test delle miniature ha segnalato una perdita di altezza a 530 × 560 px
logici. La regolazione di spaziature, pulsanti e lista degli intervalli
mostra di nuovo almeno una riga di miniature intera a quella dimensione.
Il test di scorrimento e rilascio delle miniature è passato con le
regole di cache originali.

Dopo l’aggiunta del fondo menta al messaggio di estrazione completata,
la ripetizione mirata ha dato **11 passati, 47 deselezionati**, in 28,62 s.

~~~powershell
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_derivation_ui.py tests/test_ui_localization.py -k 'test_open_search_annotate_save_and_extract_in_each_language or not test_ui_localization'
~~~

### Risorse, packaging e Git

I tre file SVG hanno SHA-256 identico agli allegati. I test confrontano i
PNG con i raster dei master, decodificano tutte le risoluzioni ICO e
verificano separazione fra avorio, nero e azzurro anche a 16 px. La ricetta
PyInstaller viene controllata staticamente per logo, icona, font, traduzioni
e prompt. L’indice Git è vuoto e i due prompt corrispondono a `HEAD`.

~~~powershell
& '.\.venv\Scripts\python.exe' -c 'from runpy import run_path; run_path("packaging/windows/prepare.py")["prepare"]()'
git diff --check
git diff --cached --exit-code
git diff --exit-code HEAD -- src/pdf_annotator/services/review_contract/prompt.txt src/pdf_annotator/services/review_contract/textual_prompt.txt
~~~

Il controllo del sorgente tramite import dalla `.venv` risolve il modulo
nel checkout. Un controllo Qt offscreen delle scrollbar ha verificato
le aree cliccabili delle frecce e della maniglia su entrambi gli assi.

Branch `codex/m41-1-redesign` da `de953a6`. Il tag `v0.21.0` punta a
`78cced9`. Il confronto Git tra i due commit mostra solo aggiornamenti
documentali. I rapporti preesistenti `M36_1_REPORT.md` e
`M37_3A_REPORT.md` restano fuori dalle modifiche M41.1.

## Stato di accettazione

| Verifica | Esito |
| --- | --- |
| AT-M33.1-01, barra superiore e superficie | PASS per struttura, stati e geometrie Qt offscreen. Cornice e gestione finestra su desktop Windows da collaudare. |
| AT-M33.2-01, icone e stati | PASS per glifi, colori, focus, checked, hover, pressed e disabled nei test mirati. |
| AT-M33.3-01, schermata iniziale | PASS per centratura, pulsante, `Ctrl+O`, drop e ritorno dopo la chiusura dell’ultima scheda. |
| AT-I18N-03–05, interfaccia e DPI | PASS per le superfici verificate in italiano e inglese, fino al 200% offscreen. |
| Collaudo visivo Windows e conferme Qt, incluso AT-M33.1-02 | NOT RUN. Collaudo manuale dell’utente dall’ambiente di sviluppo. |
| Suite completa, eseguibile, installazione stabile, pubblicazione | NOT RUN per perimetro M41.1. |

## Avvio in PowerShell

Dalla radice del checkout, con la `.venv` esistente.

~~~powershell
& '.\.venv\Scripts\python.exe' -m pdf_annotator
~~~

## Checklist per il collaudo su Windows

- Controllare schermata iniziale, icona, marchio e leggibilità a 100%,
  125%, 150% e 200%. Ripetere in italiano e inglese, anche con una finestra
  stretta e più documenti aperti.
- Provare menu e schede con tastiera, focus, hover, chiusura e overflow.
  Verificare trascinamento, ridimensionamento, minimizzazione, ripristino
  e aggancio della finestra con Windows.
- Aprire un PDF con `Ctrl+O` e con drag and drop. Provare ricerca, zoom,
  i tre layout, selezione e ridimensionamento del pannello annotazioni.
- Controllare i sette strumenti e i colori di annotazione. Provare
  undo/redo, Salva, Salva con nome e la conferma di chiusura.
- Aprire **Dividi ed estrai pagine**, scorrere e selezionare le miniature
  con finestra stretta e controllare l’esito di un’estrazione. Aprire il
  dialogo di revisione e un archivio locale per controllarne la resa.
