# M41.2 — Finestre secondarie e menu

## Consolidamento

Il commit `640afb3` sul branch `codex/m41-1-redesign` consolida M41.1–M41.1e.
Prima del commit sono stati controllati il diff, l’elenco nell’indice e i
prompt. I rapporti preesistenti `M36_1_REPORT.md` e `M37_3A_REPORT.md`
sono rimasti fuori. Le modifiche M41.2 sono nel solo albero di lavoro.

## Menu e barra superiore

- Il menu **Visualizza** mantiene il fondo avorio. La percentuale
  è nera e i pulsanti da 24 px logici mostrano `−` e `+`. I glifi
  sono associati alle azioni di zoom già in uso, quindi restano
  visibili durante gli aggiornamenti di stato delle azioni. La verifica
  dei menu **File**, **Modifica** e **Visualizza** include apertura e
  contrasto.
- Le voci della barra superiore conservano Courier Prime Bold, larghezze,
  altezza e rettangoli cliccabili. Una ripartizione asimmetrica dello
  spazio verticale sposta il testo verso il basso. Qt continua a
  gestire gli stati e l’apertura. [Stile dei menu Qt](https://doc.qt.io/qt-6/style-reference-menus-views.html)

## Finestre censite

| Superficie | Intervento |
| --- | --- |
| Dividi ed estrai pagine | Tema scuro per configurazione, miniature, riepilogo destinazioni e stato. Le miniature usano superfici scure e accenti per selezione, focus e punti di divisione. La minibarra della griglia mantiene la geometria esistente, con pista antracite e maniglia avorio. |
| Revisione con IA | Tema scuro per configurazione, monitor, lista di batch e pannello integrato della chiave API. |
| Selettori di file e cartelle e apertura archivio | Rimangono affidati al sistema operativo. Le regole dei controlli scuri si applicano ai widget delle finestre operative già presenti prima dell’apertura dei selettori. |
| Messaggi, conferme e avvisi separati | Redesign rimandato alla milestone dedicata. |
| Lettore di note e controlli contestuali dentro il PDF | Componenti integrati nella finestra principale, fuori dal redesign delle finestre secondarie. |

Il corpo delle finestre usa `#41413D`. I testi sulle superfici scure sono
avorio `#FCF8E3`. Campi, menu di selezione e pulsanti secondari usano
avorio con testo nero `#151515`. Le azioni principali usano azzurro
`#87BED5`. Le intestazioni di documento usano Courier Prime Bold.
Etichette, campi, descrizioni e pulsanti usano Source Sans 3. Gli
stati di selezione, focus, hover, pressione e disabilitazione usano
colori condivisi. Le politiche di privacy, i prompt e i flussi
di revisione, divisione, estrazione e salvataggio sono quelli esistenti.

### Titoli nativi

Su Windows 11 da build 22000 l’app imposta per ciascuna finestra
operativa lo sfondo del titolo `#30302D` e il testo avorio tramite
DWM. Il testo nella cornice usa il font di sistema del titolo nativo.
Courier Prime Bold è usato nelle intestazioni interne. Spostamento,
dimensionamento, pulsanti del titolo, modalità modale e focus usano
le decorazioni e i flag nativi esistenti. Sulle piattaforme e versioni
senza questi attributi DWM, la cornice segue lo stile del sistema.
[Attributi DWM di Windows](https://learn.microsoft.com/windows/win32/api/dwmapi/ne-dwmapi-dwmwindowattribute)

## File interessati

- `src/pdf_annotator/app/theme.py` e `operational_dialog.py` condividono
  palette, stati, controlli, scrollbar e barra del titolo nativa.
- `src/pdf_annotator/app/main_window.py` e `ui_chrome.py` aggiornano
  le presentazioni di zoom e menu.
- `src/pdf_annotator/app/review_dialog.py`,
  `derivation_dialog.py` e `page_thumbnails.py` applicano il tema a
  finestre operative, intestazioni e miniature.
- `tests/test_document_chrome_m17a2.py` e `tests/test_ui_localization.py`
  verificano menu e finestre nelle due lingue e a più scale.

## Verifiche mirate

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_derivation_ui.py tests/test_ui_localization.py tests/test_document_chrome_m17a2.py tests/test_review_dialog.py -k 'test_graphical_and_numeric or test_progressive_grid or test_split_and_extract_through_dialog or test_write_and_validation or test_offscreen_small_window or test_view_menu_owns or test_menu_alignment or test_document_chrome_uses or test_contextual_chrome or test_configuration_and_explicit_launch or test_credential_ui or test_profile_descriptions or test_physical_page_steppers or test_monitor_minimizes or test_open_search_annotate_save_and_extract or test_review_consent_status'
git diff --check
git diff --cached --exit-code
~~~

**Esito:** 29 test passati, 86 deselezionati, in 63,65 s.

- **AT-M33.1-01, AT-M33.2-01.** Allineamento ottico del menu,
  hit area e apertura dei menu, contrasto della percentuale e glifi
  di zoom, transizioni della finestra principale.
- **AT-I18N-03–05, M32.2.** Palette e font, focus e tastiera,
  dialoghi di configurazione nei layout stretti in italiano e inglese
  a 100%, 125%, 150% e 200%, controlli e risultati di divisione ed estrazione.
- **Revisione.** Configurazione, monitor, profili, chiave e
  avvio esplicito esercitati con fixture e trasporti simulati.
- **Git.** Indice vuoto. `git diff --exit-code -- src/pdf_annotator/services/review_contract`
  ha confermato l’integrità dei prompt rispetto al consolidamento.

## Collaudo manuale

**NOT RUN** per titoli DWM e resa su desktop Windows. Suite completa,
compilazione dell’EXE e pubblicazione fuori dal perimetro.

Dalla radice del progetto in PowerShell, con la `.venv` esistente.

~~~powershell
& '.\.venv\Scripts\python.exe' -m pdf_annotator
~~~

- Verificare l’allineamento di File, Modifica e Visualizza con il
  wordmark. Aprire Visualizza e usare entrambi i pulsanti di zoom.
- Aprire Dividi ed estrai pagine. Controllare miniature, selezione,
  punti di divisione, tastiera e passaggio al selettore nativo.
- Aprire Revisione con IA. Controllare testo, campi, menu a discesa,
  impostazioni della chiave e monitor. Verificare modalità e controlli
  delle due finestre senza modificare le preferenze di Windows.
- Ripetere in italiano e inglese ai livelli di scaling usati, con
  attenzione a contrasto e leggibilità delle finestre strette.
