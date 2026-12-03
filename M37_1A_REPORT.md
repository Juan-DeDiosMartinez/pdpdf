# fuPDF M37.1a — Minimizzazione degli estratti multimodali

Il 3 dicembre 2026 l'utente ha approvato l'informativa privacy in inglese
e la strategia di minimizzazione degli estratti inviati a OpenAI per il
consolidamento M37.2.

## Perimetro

Branch `codex/m36-multimodal-localization`. Il percorso di preparazione
M21.2/M21.2a e i controlli di localizzazione e persistenza AT-MM-01/02
sono il riferimento per questa modifica. Il worker opera sulla copia
temporanea aperta dallo snapshot locale. Il profilo testuale, il salvataggio
e la divisione o estrazione ordinaria continuano a usare i propri percorsi.
[M37.1, audit precedente](M37_1_REPORT.md)

## Strategia di sanitizzazione

1. Il worker elimina dalla copia temporanea il dizionario informativo
   `/Info`, inclusi i campi personalizzati, l'identificativo PDF `/ID`,
   l'XMP del catalogo, gli allegati del name tree `/EmbeddedFiles` e quelli
   associati con `/AF`. Rimuove anche le strutture accessorie riconosciute,
   tra cui `/PieceInfo`, `/LastModified`, miniature `/Thumb` e la
   configurazione del portfolio `/Collection`.
2. Dopo la selezione delle pagine, il worker visita gli oggetti PDF
   raggiungibili. Rimuove `/Metadata` e `/AF` anche dagli oggetti interni,
   come le risorse immagine. Distingue i nomi delle risorse dalle chiavi
   strutturali. Se un oggetto rimosso restasse necessario o raggiungibile
   attraverso un altro riferimento, il batch viene rifiutato.
3. Per un'annotazione `/FileAttachment` con un aspetto normale esplicito
   `/AP/N` di tipo Form, il worker rimuove `/FS` e l'identificatore
   dell'icona e modifica il sottotipo in `/Stamp`. Restano il commento,
   il riquadro, il Form già presente e i collegamenti nativi. Se manca un
   aspetto normale autonomo, la preparazione si interrompe con
   `REVIEW_EXTRACT_PRIVACY_FAILED`.
4. L'estratto è scritto con salvataggio completo e garbage collection
   `3`. Il worker chiude la copia temporanea, riapre il file scritto e
   verifica che ogni xref in uso appartenga al grafo raggiungibile, che il
   trailer contenga solo `/Root` e `/Size` e che non rimangano le
   strutture di allegato o metadati vietate. Questo controllo precede il
   rilascio del file al servizio di revisione. Il servizio verifica
   dimensione e hash dell'estratto prima di costruire il payload.

Il codice è in `src/pdf_annotator/worker/review_extract_privacy.py` e
`src/pdf_annotator/worker/review_snapshot.py`. Il flusso conserva testi e
geometrie native, immagini, vettori, font, profili colore e risorse di
resa. Mantiene MediaBox, CropBox, rotazioni e annotazioni editoriali con
i loro payload, appearance e relazioni già presenti. L'estrazione mantiene
la regola preesistente per risposte a una pagina esclusa. La mappa dei
bersagli e delle pagine di contesto resta quella del piano di revisione.
[PyMuPDF Document, opzioni di salvataggio](https://pymupdf.readthedocs.io/en/latest/document.html#Document.save)

## Verifica del payload e regressioni

- **PASS, PDF effettivamente inviato al trasporto simulato.** Il test
  decodifica l'allegato inline `pages.pdf` dal JSON della richiesta. La
  fixture contiene metadati standard e personalizzati, XMP nel catalogo e
  nell'immagine, allegati di documento e annotazione, un file associato
  tramite `/AF`, uno stream orfano e una revisione incrementale nel
  sorgente. Controlla l'assenza dei relativi marcatori nei byte e in
  tutti gli oggetti e gli stream decodificati dell'estratto. L'output ha
  una sola sezione di riferimento e una sola fine file.
- **PASS, fedeltà.** Sulle tre pagine inviate coincidono i byte dei
  contenuti di pagina, il testo con la geometria di ogni carattere, i
  riquadri, le rotazioni e il raster pixel per pixel sia con sia senza
  annotazioni. L'immagine condivisa resta condivisa. Una risorsa grafica
  legittimamente chiamata `Metadata` resta disponibile. Il confronto
  verifica anche gli appearance stream e i campi nativi dell'annotazione
  editoriale ancora da salvare, con risposta motivata e popup collegati.
  Lo Stamp mantiene pixel e commento dell'annotazione con allegato.
- **PASS, copertura e applicazione.** Una pagina bersaglio e due pagine
  adiacenti arrivano con la mappa fisica corretta. La proposta restituita
  dal mock viene localizzata con corrispondenza esatta e applicata sul
  documento aperto. L'hash dello snapshot coincide con quello della
  cattura dopo la preparazione. L'hash del sorgente resta invariato
  anche dopo l'applicazione.
- **PASS, nessun invio su errore.** Un allegato privo di appearance
  autonoma e un file incorporato ancora raggiungibile attraverso un altro
  riferimento producono l'errore di preparazione. Entrambi i casi
  registrano zero tentativi al provider e nessun estratto residuo.
- **PASS, regressioni mirate.** Snapshot, rimozione dei temporanei, retry
  con payload identico, applicazione multimodale, revisione testuale con
  note esterne all'intervallo, split ed estrazione ordinaria e layout
  offscreen della finestra. I replay privati e i gate manuali Adobe non
  sono stati eseguiti in M37.1a.

## Impatto misurato

Mediane di 20 preparazioni per variante, dopo riscaldamento e in ordine
alternato, sullo stesso volume locale. Tre pagine per estratto. La base
riproduce il salvataggio precedente con la stessa selezione e gli stessi
parametri di compressione. La nuova misura include la sanitizzazione e la
riapertura di verifica. I dati sono sintetici.

| Estratto | Prima | Con sanitizzazione | Dimensione prima → dopo |
| --- | ---: | ---: | ---: |
| Ordinario senza allegati | 1,691 ms | 4,591 ms | 1.454 → 1.381 byte |
| Metadati e allegati sintetici | 7,840 ms | 12,197 ms | 274.989 → 11.770 byte |

## Avvisi, documentazione e limiti

La finestra mantiene il layout e l'avviso comune sull'invio delle
indicazioni editoriali. Le stringhe italiane, l'unica lingua
dell'interfaccia, descrivono i dati inviati nelle due modalità e mostrano
un errore leggibile se un estratto viene bloccato. [Informativa privacy
in inglese](PRIVACY.md) · [README](README.md)

La rimozione riguarda le strutture PDF accessorie e gli estratti per
OpenAI. Testo, immagini e annotazioni, inclusi autore, commento ed
eventuali nomi di file scritti come testo, possono ancora contenere
dati personali o riservati. I byte interni delle risorse necessarie alla
resa, come il contenuto codificato di immagini, font e profili, sono
preservati. Un riferimento ambiguo, un file ancora raggiungibile o
strutture multimediali non separabili con sicurezza bloccano il batch.
Il comportamento dello Stamp è stato verificato con il renderer di fuPDF.

## Comandi

**Test mirati — 28 passati.** `QT_QPA_PLATFORM=offscreen`, `TEMP` e
`TMP` impostati su `tmp/m37_1a`. I processi worker sono stati
eseguiti fuori dalla sandbox con IPC locale autorizzata. Tutti i
trasporti OpenAI dei test erano simulati.

```powershell
& .venv/Scripts/python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine --basetemp tmp/m37_1a/pytest_acceptance `
  tests/test_review_extract_privacy.py `
  tests/test_review_snapshot.py `
  tests/test_review_jobs.py::test_actual_worker_regenerates_same_extract_for_retry `
  tests/test_review_application.py::test_offline_pipeline_worker_undo_redo_then_user_save `
  tests/test_review_application.py::test_multimodal_code_wrap_requires_native_evidence `
  tests/test_review_dialog.py::test_profile_descriptions_switch_and_fit_at_supported_widths `
  tests/test_review_dialog.py::test_configuration_and_explicit_launch `
  tests/test_textual_review_provider.py::test_textual_dialog_native_save_reopen_and_usage `
  tests/test_textual_review_provider.py::test_selected_pages_with_linked_note_on_another_page `
  tests/test_derived_documents.py::test_native_subset_navigation_geometry_and_resources `
  tests/test_derived_documents.py::test_unsaved_managed_corrections_survive_split_extract_and_fupdf_edit
```

**Misure locali.**

```powershell
& .venv/Scripts/python.exe -B -m tests.m21_review_fixtures make-application tmp/m37_1a/benchmark_ordinary.pdf
& .venv/Scripts/python.exe -B -m tests.m37_review_privacy_fixture make tmp/m37_1a/benchmark_accessory.pdf normal
& .venv/Scripts/python.exe -B -m tests.m37_review_privacy_fixture benchmark tmp/m37_1a/benchmark_ordinary.pdf tmp/m37_1a/benchmark_out.pdf
& .venv/Scripts/python.exe -B -m tests.m37_review_privacy_fixture benchmark tmp/m37_1a/benchmark_accessory.pdf tmp/m37_1a/benchmark_out.pdf
```

`git diff --check` e `git diff --cached --exit-code` sono passati.
Indice Git vuoto. Suite completa, chiamate API reali, build, commit, push
e release fuori perimetro.
