# fuPDF M37.1 — Privacy e consolidamento pre-release v0.20.2

## Branch e verifica indipendente M36.3

Branch `codex/m36-multimodal-localization`, partito in questa attività da
`264b9f7` (M36.2), un commit avanti rispetto a `main` locale (`ca26f51`).
L'indice era vuoto all'inizio. Nessun aggiornamento del remoto.

| Commit locale | Contenuto |
| --- | --- |
| `264b9f7` | M36.2 già consolidata all'avvio. |
| `1ee5887` | M36.3, regressioni mirate e registrazione della verifica indipendente. |
| `ce826c8` | Solo il prompt multimodale modificato manualmente dall'utente. |

**AT-MM-01/02 — PASS** sulla base della verifica indipendente comunicata
dall'utente. Il replay M36.1 ha applicato **31/31** proposte. Il replay M31.1
ne ha applicate **46/46**. Le geometrie già confermate coincidono con quelle
precedenti. La verifica indipendente ha confermato l'integrità del contenuto
PDF e la persistenza delle annotazioni native. M37.1 registra l'esito e
riesegue controlli sintetici mirati. I replay privati e i gate manuali Adobe
Acrobat e InDesign sono **NOT RUN** in M37.1. [Report M36.3](M36_3_REPORT.md)

## Contratto del prompt multimodale

Il prompt è presente in `src/pdf_annotator/services/review_contract/prompt.txt`.
L'hash Git senza filtri del file di lavoro è rimasto
`c8cb3c531326e459501bd4c3a1d1d5171453c411`. Il blob registrato applica la
normale conversione CRLF → LF del repository. Il testo e le istruzioni sono
preservati.

Le indicazioni aggiuntive possono restringere o modificare i criteri
editoriali del profilo multimodale. Restano vincolanti la mappa, il contratto
JSON e la localizzazione. Lo schema inviato in modalità strict e il parser
locale continuano a imporre l'indice fisico delle pagine bersaglio, le
operazioni ammesse, i campi richiesti, le regole per i valori null,
l'ancora di inserimento e `verification_needed` abbinato a `comment`.
Il profilo testuale usa istruzioni e contratto propri.

Il test M20 `test_explicit_prompt_profile` confronta il prompt inviato con
il file del profilo letto a runtime e ricalcola gli hash. Nessun risultato
della ricerca nei test vincola il profilo scolastico a una frase o a un
hash predefiniti. La compatibilità strutturale è verificata offline. La
qualità delle proposte generate dal nuovo prompt resta da valutare su
risposte reali.

## Inventario dei flussi di dati

I riferimenti della tabella sono relativi a `src/pdf_annotator/`.

| Flusso | Dati rilevati | Moduli |
| --- | --- | --- |
| Uso offline | Apertura, resa, ricerca, annotazioni, salvataggio e PDF derivati sul dispositivo. I documenti salvati possono includere il nome autore ricavato da Windows, annotazioni e metadati. I salvataggi completi possono creare candidati e copie di recupero. | `worker/save_service.py`, `worker/derived_documents.py`, `app/windows_author.py` |
| Revisione multimodale | Estratti PDF dallo stato aperto, incluse annotazioni correnti, metadati, immagini e allegati associati. Fino a una pagina adiacente per lato e per batch, mappa fisica e ruoli delle pagine. Allegato inline con nome `pages.pdf`. | `worker/review_snapshot.py`, `services/review_batches.py`, `services/review_jobs.py`, `services/review_contract/responses.py` |
| Revisione testuale | Testo selezionato e blocchi che possono oltrepassare il range, note collegate da altre pagine, identificativi, pagine e riferimenti in JSON. PDF, immagini, geometrie e provenienza dettagliata sono locali. | `worker/textual_review.py`, `domain/editorial_batches.py`, `services/textual_provider.py`, `services/review_contract/textual.py` |
| Contesto e rete | Campi editoriali facoltativi non vuoti (opera, destinatari e indicazioni aggiuntive), prompt del profilo, modello, configurazione e schema. POST HTTPS a `api.openai.com/v1/responses` con `store: false`. Possibili nuovi invii in retry. L'audit del runtime non ha rilevato telemetria, upload diagnostici o controlli automatici di aggiornamento. | `app/review_controller.py`, `app/review_dialog.py`, `services/review_contract/responses.py`, `services/review_contract/textual.py`, `services/review_transport.py` |
| Credenziali | Voce Windows Credential Manager `fuPDF/OpenAI` per l'utente corrente. La variabile `OPENAI_API_KEY` è il fallback di sviluppo. L'API key autentica via header Bearer. La cancellazione dalla UI rimuove la voce Windows. | `util/windows_credentials.py`, `app/review_controller.py`, `services/review_transport.py` |
| Temporanei | Snapshot completo dell'intero PDF aperto per entrambe le modalità e, nella multimodale, estratti temporanei. Cleanup ordinario negli eventi di rilascio o chiusura. Un'interruzione può lasciare file residui. | `worker/client.py`, `worker/review_snapshot.py`, `services/review_worker.py` |
| Archivio locale | Sottocartelle in `%LOCALAPPDATA%\fuPDF\review-jobs`. Nella multimodale, manifest con contesto, risultati, estratti testuali delle proposte, tentativi e report. Nella testuale, report e archivio proposte facoltativo, disattivato per impostazione iniziale. I file persistono fino alla rimozione manuale. | `services/review_store.py`, `services/review_jobs.py`, `services/review_application.py`, `services/textual_review.py`, `services/textual_proposal_archive.py` |
| Log diagnostici | Log locali per processo nella versione senza console, con rotazione dei singoli file. Percorso normale `%LOCALAPPDATA%\fuPDF\logs` e fallback nella cartella temporanea. Le tracce possono contenere percorsi. | `util/logging.py` |

## Coerenza, criticità e modifiche alla documentazione

- [PRIVACY.md](PRIVACY.md) sostituisce la pagina italiana esistente con
  l'informativa inglese. Descrive i due payload OpenAI, l'uso offline,
  credenziali, temporanei, archivi, cancellazione e contatti. Il README
  rende il link visibile dall'apertura e precisa il contenuto trasmesso per
  ciascuna modalità. [README](README.md)
- La finestra identifica OpenAI, segnala l'invio delle pagine vicine o delle
  note pertinenti e informa sulla trasmissione dei campi editoriali. L'avviso
  multimodale non elenca metadati, annotazioni e allegati. Quello testuale
  usa «solo il testo», mentre il payload comprende anche dati strutturali
  e la nota comune informa sul contesto editoriale. L'informativa e il
  README precisano questi aspetti. L'interfaccia resta fuori dalle modifiche.
- Gli archivi sono file JSON locali e possono contenere materiale
  riservato. L'app non impone scadenze ai job e dipende dal cleanup
  ordinario per snapshot ed estratti. `store: false` riguarda una
  specifica impostazione API. Il trattamento da parte del fornitore
  dipende dai termini e dai controlli applicabili al progetto.
  [Controlli dei dati API di OpenAI](https://developers.openai.com/api/docs/guides/your-data) ·
  [OpenAI Services Agreement](https://openai.com/policies/services-agreement/)
- Verificati i percorsi e le ancore Markdown locali. Le pagine OpenAI e
  SignPath sono state consultate. Il collegamento Issues è esposto dal
  repository pubblico ed è quello già indicato da `CONTRIBUTING.md`.
  La pagina Issues non era apribile direttamente dallo strumento web
  durante il controllo. L'informativa usa GitHub Issues per le domande
  generali e rimanda a `SECURITY.md` per le vulnerabilità. La candidatura
  resta distinta da qualsiasi dichiarazione di firma del codice.
  [Repository pubblico](https://github.com/Juan-DeDiosMartinez/fuPDF) ·
  [Condizioni SignPath Foundation](https://signpath.org/terms)
- Nei file M36.3 e M37.1 destinati alla pubblicazione, il controllo
  dei contenuti e delle firme comuni di segreti non ha rilevato
  credenziali effettive, documenti privati o dati personali del corpus.
  I riscontri nel sorgente storico riguardano fixture di test, percorsi
  esemplificativi e contatti già pubblici negli avvisi di licenza. Il
  PDF storico già versionato è la fixture pubblica Acrobat. Nel report
  M36.3 sono stati omessi brani e impronte del corpus privato. M36.1,
  i PDF dei replay e gli archivi dei job restano locali. Il report M36.2
  preesistente contiene brevi esempi testuali e impronte di replay,
  senza allegare i documenti.

## Verifiche mirate

Setup con `QT_QPA_PLATFORM=offscreen`. La directory padre dei temporanei è
`tmp/m37_1`. Per il gruppo desktop, `TEMP` e `TMP` sono stati puntati a
quella directory ed è stata autorizzata l'IPC locale dei worker Windows
fuori dalla sandbox. Tutti i test di rete usano mock o trasporti simulati.

**Desktop e worker — 16 passati.**

```powershell
& .venv/Scripts/python.exe -B -m pytest -q -p tests.pytest_no_pdf_engine -x --tb=short --basetemp tmp/m37_1/pytest_worker `
  tests/test_review_application.py::test_multimodal_code_wrap_requires_native_evidence `
  tests/test_review_application.py::test_multimodal_repeated_label_only_extends_context_at_same_native_position `
  tests/test_review_application.py::test_offline_pipeline_worker_undo_redo_then_user_save `
  tests/test_review_snapshot.py::test_extract_preserves_rotated_cropbox_popup_relation_and_exact_page_map `
  tests/test_review_snapshot.py::test_snapshot_includes_unsaved_edit_of_saved_annotation `
  tests/test_review_jobs.py::test_retries_validation_selective_recovery_and_m20_aggregate `
  tests/test_review_jobs.py::test_proposals_with_active_credential_are_discarded_before_persistence `
  tests/test_review_dialog.py::test_configuration_and_explicit_launch `
  tests/test_textual_review_provider.py::test_textual_dialog_native_save_reopen_and_usage `
  tests/test_textual_review_provider.py::test_textual_proposal_archive_is_opt_in_and_sanitizes_invalid_items `
  tests/test_textual_review_provider.py::test_selected_pages_with_linked_note_on_another_page `
  tests/test_review_transport.py::test_fixed_endpoint_one_post_and_allowlisted_headers `
  tests/test_windows_credentials.py::test_vault_precedes_environment_and_access_failure_is_classified
```

**Contratto e profilo M20 — 18 passati.** Questo gruppo importa PyMuPDF
direttamente e gira in un processo pytest separato dal runner desktop.

```powershell
& .venv/Scripts/python.exe -B -m pytest -q --basetemp tmp/m37_1/pytest_m20 `
  experiments/m20/test_review.py::test_schema_strict_and_uses_physical_indices `
  experiments/m20/test_review.py::test_invalid_correction_is_rejected `
  experiments/m20/test_review.py::test_example_all_operations_and_nullable_fields `
  experiments/m20/test_review.py::test_explicit_prompt_profile
```

I primi tentativi hanno evidenziato la necessità di separare i due runner
e di creare la directory padre indicata da `--basetemp`. Nel sandbox i
test con worker non completavano regolarmente l'IPC. I risultati riportati
sopra provengono dalle ripetizioni nelle condizioni corrette.

**Sonda sintetica locale — PASS.** `write_extract()` ha estratto una
pagina da un PDF di due pagine. La riapertura ha confermato autore nei
metadati e byte dell'allegato associato a un'annotazione. L'allegato
aggiunto al catalogo del PDF sintetico era assente dall'estratto.
[PyMuPDF Document.select](https://pymupdf.readthedocs.io/en/latest/document.html#Document.select) ·
[PyMuPDF Annot.get_file](https://pymupdf.readthedocs.io/en/latest/annot.html#Annot.get_file)

`git diff --check` e `git diff --cached --exit-code` sono passati.
Suite completa, chiamate API reali, build, push e release fuori perimetro.
I due commit locali chiudono i consolidamenti richiesti. Informativa, README
e questo report rimangono nel working tree per la revisione indipendente.
