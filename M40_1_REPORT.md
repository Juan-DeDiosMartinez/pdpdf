# M40.1 — Preparazione della release pdpdf v0.21.0

**6 dicembre 2026 · Versione del checkout `0.20.2`**

L’utente ha confermato il PASS del collaudo manuale dell’interfaccia
bilingue, del selettore della lingua delle motivazioni e della revisione
IA internazionalizzata. Il riscontro è registrato nel roadmap e nelle
prove di accettazione. [Roadmap](ROADMAP.md) · [Test di accettazione](ACCEPTANCE_TESTS.md)

## Consolidamento e documentazione

- `00fa023` consolida M38.4 e M39 sul branch locale
  `codex/m36-multimodal-localization`. Include le modifiche a codice,
  cataloghi, test, packaging e report delle milestone già collaudate.
- Il commit documentale M40.1 contiene questo rapporto, il README inglese
  con [versione italiana](README.it.md), la [privacy](PRIVACY.md), le
  [note provvisorie v0.21.0](RELEASE_NOTES_0_21_0.md), il roadmap e
  le prove di accettazione. La versione sarà aggiornata quando verrà
  preparata la candidata.
- L’informativa descrive la lingua delle motivazioni trasmessa nelle
  istruzioni, la preferenza locale, l’autore delle nuove annotazioni e
  l’hash registrato nel report testuale. I due profili usano ancora
  `store: false`. Restano applicabili i controlli di conservazione di
  OpenAI legati all’account o al progetto.
  [Controlli sui dati API](https://developers.openai.com/api/docs/guides/your-data) ·
  [OpenAI Services Agreement](https://openai.com/policies/services-agreement/)

## Identità pubblica, packaging e compatibilità

- Nome pubblico `pdpdf`, repository canonico `Juan-DeDiosMartinez/pdpdf`
  e remote `origin` coerente. Conservato il basename del download storico
  fuPDF v0.20.1. La modifica di descrizione e topic da parte dell’utente
  è registrata in M38.4. [Repository GitHub](https://github.com/Juan-DeDiosMartinez/pdpdf) ·
  [Audit M38.4](M38_4_REPORT.md)
- Le pagine pubbliche del repository, issue, avvisi di sicurezza, release
  e tag v0.20.1 hanno risposto HTTP 200. Nell’HTML ricevuto da GitHub
  compaiono la descrizione aggiornata e i topic `open-source`,
  `pdf-extraction` e `pdf-tools`. Il download storico ha risposto HTTP
  302. Il server di destinazione non ha risposto entro il limite della
  verifica. [Release storica v0.20.1](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/tag/v0.20.1)
- Controllati i riferimenti al logo, al marchio e all’icona pdpdf,
  all’eseguibile `pdpdf.exe` e alle risorse di distribuzione. La spec
  include i due prompt e i QM applicativi. I controlli si riferiscono alla
  ricetta e ai file disponibili nel checkout. L’inventario e il
  caricamento dei cataloghi nel bundle vanno verificati sulla candidata.
- Gli identificatori storici `/fuPDFCorrection`, `fuPDF/OpenAI`,
  `%LOCALAPPDATA%\fuPDF\review-jobs`, `FUPDF_TEST_CORPUS` e
  `FUPDF_TEST_CORPUS_STRICT` restano in uso. Restano anche i nomi delle
  variabili di build `FUPDF_BUILD_MODE` e `FUPDF_SYSTEM_VC_RUNTIME`.
  L’autore `pdpdf AI` si applica alle nuove annotazioni e gli autori
  storici sono conservati.
- I prompt M39.4a coincidono byte per byte con le copie approvate
  verificate in M39.4b. Verificata anche la corrispondenza tra file e blob
  nel commit `00fa023`. [Impronte e diff approvato](M39_4B_REPORT.md)

| Prompt | Blob Git | SHA-256 del file |
| --- | --- | --- |
| `prompt.txt` | `9fc38ac` | `7d134cb14248b57f0f677565872b5278d32ec4c67508f0f9d458a4f9eb476512` |
| `textual_prompt.txt` | `76ceb6b` | `65463ca2de6fed94facfd6625719d9cdd55499f252a01bc3bf3374888ab6f872` |

## Verifiche M40.1

Comandi eseguiti dalla radice con Python della `.venv`.

| Controllo | Risultato |
| --- | --- |
| `python -B packaging/translations.py check` | **PASS.** Qt Linguist riproduce i TS e i QM. Italiano con 439 voci complete, inglese con 7 voci plurali e 432 testi sorgente. |
| `python -B -m pytest -q -p tests.pytest_no_pdf_engine tests/test_packaging_environment.py tests/test_packaging_resources.py -k 'not resources_and_branding_ignore_current_directory and not welcome_version_comes_from_source_and_portable_project'` | **PASS.** 29 passati, 2 deselezionati. Controlli mirati di ambiente, branding e ricetta di packaging, con oggetti Qt offscreen senza mostrare finestre. |
| Controllo del corpus tramite `tests.corpus.require_corpus_files` con strict attivo | **PASS.** Tre PDF leggibili con intestazione PDF e due JSON di riferimento analizzabili. Tutti e cinque i file sono nella directory ignorata da Git `tmp/test-corpus-full`. |
| `python -B -m tests.run_suite --collect-only` con strict attivo | **PASS.** 1.788 casi GUI/engine-free e 37 PDF engine, per un totale di 1.825. Presenti tutti e sei i casi del corpus. Nessun test eseguito dal runner. |
| `git diff --check` e `git diff --cached --check` | **PASS.** |

## Comando PowerShell per il collaudo strict manuale

Aprire una PowerShell dedicata. Dalla radice del checkout, con la `.venv`
esistente e il corpus locale in `tmp/test-corpus-full`, eseguire il
blocco seguente. Il runner avvia i due gruppi separatamente e restituisce
il codice d’uscita complessivo. Aggiungere `--collect-only` per ripetere
la sola raccolta.

```powershell
Set-Location -LiteralPath 'C:\Users\matte\Desktop\fuPDF'
$env:QT_QPA_PLATFORM = 'offscreen'
$env:FUPDF_TEST_CORPUS = (Resolve-Path -LiteralPath 'tmp/test-corpus-full').Path
$env:FUPDF_TEST_CORPUS_STRICT = '1'
$env:LOCALAPPDATA = Join-Path (Join-Path (Get-Location) 'tmp') ('m40_strict_appdata_' + [Guid]::NewGuid().ToString('N'))
& '.\.venv\Scripts\python.exe' -B -m tests.run_suite
$pdpdfStrictExit = $LASTEXITCODE
if ($pdpdfStrictExit -ne 0) { throw "Suite strict fallita, codice $pdpdfStrictExit" }
```

## Verifiche residue e stato Git

- Ripetere la suite strict completa dopo M40.1a e qualificare la candidata portabile
  su Windows e controllare il caricamento offline dei cataloghi Qt e
  applicativi. Completare AT-M38-05, i casi Adobe applicabili e la
  qualificazione sistematica del corpus multilingue proposta in M39.4c.
- Preparare il pacchetto v0.21.0 e verificare versione, contenuto, archivi
  sorgente, SHA-256 e collegamenti agli asset prima della pubblicazione.
- Nella sessione assistita M40.1, suite completa, avvio dell’interfaccia,
  API reali, build EXE, pubblicazione, push e merge sono **NOT RUN**.
  Il successivo esito strict eseguito dall’utente è riportato qui sotto.
- L’indice Git è vuoto dopo i commit locali. Nel working tree restano
  i due report non tracciati preesistenti `M36_1_REPORT.md` e
  `M37_3A_REPORT.md`.

## M40.1a — Risultato strict dell’utente e correzione delle fixture

L’utente ha eseguito la suite strict completa dopo M40.1. Esito
**1.822 passati, 2 falliti e 1 skip storico**. Tutti i **37 test del
motore PDF** sono passati. I due fallimenti sono stati riprodotti con
`QT_QPA_PLATFORM=offscreen`, AppData isolata e il plugin
`tests.pytest_no_pdf_engine`.

- `test_context_palette_presets_selection_custom_and_tabs` si aspettava
  i nomi accessibili italiani delle cinque tinte, mentre Qt esponeva le
  etichette sorgente inglesi.
- `test_sidebar_immediate_copy_and_redo_no_native_alias_leak` si aspettava
  «Contenuto editoriale», mentre il dettaglio mostrava «Editorial Content».

Entrambe le prove costruivano direttamente `MainWindow`, saltando il
bootstrap M39 che installa i cataloghi. La fixture passa alla finestra
una preferenza esplicita salvata in un INI temporaneo e installa i
cataloghi per la durata del singolo caso. Alla chiusura del contesto Qt
rimuove i traduttori e ripristina la locale di presentazione precedente.
I due casi eseguono ora in italiano e inglese, con valori attesi
indipendenti da `tr()`. Conservano le verifiche di selezione, resa e
isolamento delle schede, relazione nativa, copia Unicode, undo e redo.

Il controllo delle asserzioni di presentazione ha trovato anche
aspettative inglesi implicite nel chrome, nei controlli tipografici,
nella presentazione degli errori di salvataggio e nell’errore di
scrittura della preferenza. Ora usano la fixture inglese esplicita.
Con il catalogo inglese installato, il contatore mostra «6 pages».
L’asserzione del chrome ora verifica l’etichetta localizzata con il
conteggio esatto, preservando la verifica del contatore.
Le asserzioni su identificatori, tipi nativi e testi delle fixture PDF
mantengono i valori originali. Le modifiche riguardano fixture,
asserzioni e questo rapporto.

### Comandi mirati M40.1a

Dalla radice del checkout, in una PowerShell dedicata.

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
$pdpdfChecks = Join-Path (Join-Path (Get-Location) 'tmp') ('m40_1a_' + [Guid]::NewGuid().ToString('N'))
$env:LOCALAPPDATA = Join-Path $pdpdfChecks 'localappdata'
$pdpdfPython = '.\.venv\Scripts\python.exe'
& $pdpdfPython -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp (Join-Path $pdpdfChecks 'regression') `
  tests/test_highlight_colors_m232.py tests/test_motivated_corrections_m192.py `
  tests/test_document_chrome_m17a2.py::test_document_chrome_uses_one_menu_and_tab_row_without_legacy_toolbar `
  tests/test_document_chrome_m17a2.py::test_qt_chrome_owns_caption_controls_and_background_move `
  tests/test_save_m15_ui.py::test_failure_presentation_with_open_editor_does_not_reenter_or_submit `
  tests/test_visual_polish_m17a2.py::test_context_capsule_reuses_swatch_popups_and_never_mutates_document `
  tests/test_localization.py
& $pdpdfPython -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp (Join-Path $pdpdfChecks 'followup') `
  tests/test_localization.py::test_failed_settings_write_restores_the_configured_menu_choice `
  tests/test_review_jobs.py::test_retries_validation_selective_recovery_and_m20_aggregate `
  tests/test_interaction_model_m17a1.py::test_context_insert_requires_a_loaded_canonical_character_boundary
& $pdpdfPython -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp (Join-Path $pdpdfChecks 'final') `
  tests/test_highlight_colors_m232.py::test_context_palette_presets_selection_custom_and_tabs `
  tests/test_motivated_corrections_m192.py::test_sidebar_immediate_copy_and_redo_no_native_alias_leak `
  tests/test_document_chrome_m17a2.py::test_document_chrome_uses_one_menu_and_tab_row_without_legacy_toolbar `
  tests/test_localization.py::test_real_catalogs_localize_widgets_and_use_native_plural_rules `
  tests/test_localization.py::test_failed_settings_write_restores_the_configured_menu_choice
git diff --check
```

- **Prima esecuzione mirata:** 111 passati e 1 fallito. Entrambi i
  casi segnalati dall’utente passano nelle due lingue. L’unico
  fallimento riguarda il vecchio formato del contatore pagine.
- **Controlli aggiuntivi:** 3 passati, compresa la regressione del
  recupero selettivo con trasporto simulato.
- **Riesecuzione finale:** 8 passati, compresi i quattro casi bilingui,
  il contatore corretto, le regole plurali e il ripristino dei cataloghi.
- **Git:** `git diff --check` superato. Le modifiche M40.1a restano
  nel working tree con indice vuoto e HEAD `527eb92`. La suite strict
  completa non è stata rieseguita.

### Collaudo reale del recupero selettivo su v0.20.1

L’utente ha confermato il recupero selettivo di un batch con esito API
incerto sulla **v0.20.1**. Dopo il nuovo tentativo, il risultato finale
è stato di **47/47 pagine revisionate** e **99/102 correzioni applicate**.
I conteggi provengono dal collaudo reale dell’utente su quella versione.
