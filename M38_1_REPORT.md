# M38.1 — Audit del rebranding da fuPDF a pdpdf

**Data** 3 dicembre 2026

**Esito** Audit completato. La candidata v0.20.2 ha superato il collaudo manuale secondo conferma dell’utente. La pubblicazione resta sospesa. Il nuovo nome ufficiale è **pdpdf**.

## Verifica del branch e del commit compilato

| Elemento | Riscontro |
| --- | --- |
| Branch attivo | `codex/m36-multimodal-localization`, senza upstream configurato. |
| HEAD e commit compilato | `19dbd67597eed92e338bcec6f252554491ab44a3`, «release: prepare Windows v0.20.2 candidate (M37.3a)». |
| Tree e parent | `f2db9814732ba9cb222298cbdfc45d957d3e9440` e `b42f829dbf35fd985d7a3fbd5b08358c0572c8f4`. La ricevuta del candidato e quella nello ZIP sorgenti riportano lo stesso commit e tree. |
| Riferimenti Git locali | `main` e `origin/main` a `ca26f51`. `git rev-list --left-right --count origin/main...HEAD` restituisce `0 6`. I riferimenti remoti locali non includono il branch candidato. Tag locali `v0.18.0`, `v0.19.0`, `v0.20.0`, `v0.20.1`. Nessun tag su `19dbd67`. |
| Remote attuale | `origin`, fetch e push su `https://github.com/Juan-DeDiosMartinez/fuPDF.git`. La consultazione pubblica del repository e delle release mostra `v0.20.1` come ultima release. Il confronto dei commit è sui riferimenti locali, senza fetch. [Repository](https://github.com/Juan-DeDiosMartinez/fuPDF) · [Release](https://github.com/Juan-DeDiosMartinez/fuPDF/releases) |
| Stato iniziale | Nessuna modifica tracciata o nell’indice. I materiali locali preesistenti sono rimasti intatti. |

La roadmap nel commit termina con M35.5. Il perimetro di M38.1 deriva dalla richiesta dell’utente. I riferimenti pertinenti sono AT-RC-01–04 per la candidata storica e i gate proposti più avanti per la nuova identità.

## Verifica della candidata v0.20.2

| Verifica | Esito e provenienza |
| --- | --- |
| Suite completa strict | **PASS, confermato dall’utente** e già registrato in [M37.2](M37_2_REPORT.md). Il totale finale e la durata non sono stati comunicati. I conteggi di raccolta in M37.2 non sono risultati della suite. |
| Packaging | **AT-RC-01 PASS, verifiche pregresse M37.3a.** Il [report locale M37.3a](M37_3A_REPORT.md) registra inoltre 28 test automatici mirati passati e due esclusi. In M38.1, lettura statica della risorsa versione PE, delle ricevute e degli indici ZIP, confronto dei tre asset grafici e ricalcolo dei sei SHA-256 sotto `dist/windows/v0.20.2-rc/`, tutti coincidenti con M37.3a. |
| Collaudo manuale | **PASS, confermato dall’utente per la candidata v0.20.2 compilata da `19dbd67`.** M37.3a lo riportava ancora da eseguire. Questa è la registrazione della conferma successiva. I passaggi pertinenti sono quelli indicati in M37.3a per AT-RC-02–04. L’utente non ha comunicato esiti distinti per i singoli sottocasi. |
| Ulteriori prove | **NOT RUN in M38.1** per runtime, Windows pulito, Acrobat Desktop, InDesign e revisione con chiamate reali. Nessuna estensione del collaudo manuale dichiarato. |

| Artefatto ricontrollato | SHA-256 |
| --- | --- |
| `fuPDF/fuPDF.exe` | `80120429c11986fb137b8867436e7487a15adaedd1dc3ea903fc54b6956105fe` |
| `fuPDF-0.20.2-windows-x64.zip` | `5373bf0ed3b7433c9b23ddaa307fb23968ec371c8062ff292e50eee1db680064` |
| `fuPDF-0.20.2-windows-x64-sources.zip` | `e4aeb58afb5d83ba2eb5d1b98cd909c15ae8d04ec261fe934f6314c58c0785ae` |
| `RELEASE-ASSETS.json` | `3ba41388bba81b9a74ca7b8d94be70ab817096e31c8547af6ae670911ae5250c` |
| `SHA256SUMS.txt` | `eeeb8d8a2f0be9567db36c7ec3d92c89c14b228f6453d848ac20b0f54762d028` |
| `BUNDLE-INVENTORY.txt` | `2f488cb40c8a2d6872145adc7937158369f8bc4b0b244d4142d7cf63d562a0f4` |

## Inventario e classificazione

**A** Identità pubblica da rinominare. **B** Identificatori tecnici da mantenere per compatibilità. **C** Identificatori persistenti da valutare. **D** Storia, attribuzioni e licenze da preservare. La classificazione riguarda l’uso della singola occorrenza. Un file può contenere più categorie.

Sono stati esaminati i 542 percorsi tracciati al commit, i riferimenti Git locali, i punti di contatto con Windows visibili in sola lettura, gli indici dei due ZIP della candidata e le risorse binarie pertinenti. La ricerca testuale senza distinzione di maiuscole ha trovato **393 righe in 116 file tracciati**, con **430 occorrenze** (342 `fuPDF`, 42 `FUPDF`, 41 `fupdf`, 5 `FuPDF`). L’appendice indicizza tutte le righe. I tre nomi di percorso tracciati contenenti il marchio e le occorrenze binarie sono riportati nelle sezioni dedicate. Nessun `pdpdf` nel testo tracciato della baseline. Corpus privati, log utente, archivi di revisione effettivi, valore della credenziale e contenuti arbitrari delle directory ignorate restano fuori dalla scansione.

| Ambito e riferimenti attivi | Categoria | Valutazione |
| --- | --- | --- |
| Interfaccia e Qt. `app/branding.py` imposta `QApplication.applicationName` e l’icona globale. `app/main_window.py` usa il nome per il titolo e per l’accessibilità del wordmark, e carica il PNG per la barra. `app/welcome_panel.py` usa l’ICO e mostra `fuPDF · v0.20.2`. `main.py` ha la stringa del dialogo di errore bootstrap e il docstring esposto da `argparse --help`. `app/message_dialog.py` ha un riferimento nel docstring. | A | Coordinare titolo, accessibilità, schermata iniziale, dialogo di errore e help. Il nome Qt è anche un input potenziale per componenti Qt o nativi. Nel codice applicativo non risultano `setOrganizationName`, `setOrganizationDomain`, `setApplicationDisplayName`, `setApplicationVersion`, `setDesktopFileName`, `QSettings`, `QStandardPaths` o un `qt.conf` tracciato. La versione visibile è risolta da `application_version()`. |
| Metadati Python. `pyproject.toml` descrizione e URL `Repository`/`Releases`. Distribuzione `personal-pdf-annotator`, modulo `pdf_annotator`, entry point `pdf-annotator`, fallback `importlib.metadata.version("personal-pdf-annotator")` in `branding.py`. Lo spec filtra la relativa `.dist-info` e carica il `pyproject.toml` nel bundle. | A per descrizione e URL, B per identificatori Python | Conservare package, nome della distribuzione e comando esistente. Una rinomina non serve al marchio e toccherebbe import, avvio frozen, lookup della versione, tooling e filtri di riservatezza. La vecchia dicitura generica nella finestra `--smoke` M0 e in `src/pdf_annotator/__init__.py` è evidenza storica o testo descrittivo, senza effetto sull’identità Windows. |
| Eseguibile, risorse PE e distribuzione. `build.ps1`, `fupdf.spec`, `build_environment.py`, `prepare.py`, `version_info.txt`, `stage_source_archives.py`. `EXE` e `COLLECT` usano `fuPDF`, il workpath ha `fupdf/COLLECT-00.toc`, la verifica del bundle cerca `fuPDF.exe` e i due asset `fupdf.*`. Lo spec include inoltre `wordmark.png`. | A per artefatti nuovi, D per quelli già prodotti | Rinominare in modo coordinato spec, TOC e relative ricette, risorse, controlli, eseguibile, cartella e ZIP. Oggi la PE contiene `FileDescription=fuPDF`, `ProductName=fuPDF`, `OriginalFilename=fuPDF.exe` e versioni `0.20.2`. La risorsa è generata da `prepare.py`, tabella `040904B0`. `CompanyName`, `LegalCopyright` e `InternalName` risultano vuoti nella PE letta. L’icona PE deriva dall’ICO. `QtProbeSanitized` è il probe indipendente. |
| Contratti di build e fixture. `FUPDF_BUILD_MODE`, `FUPDF_SYSTEM_VC_RUNTIME`, `FUPDF_TEST_CORPUS`, `FUPDF_TEST_CORPUS_STRICT`, `FUPDF_TEST_ACROBAT_REFERENCE`, `FUPDF_M32_SCREENSHOTS`. Variabili in script/spec, `tests/corpus.py`, `tests/conftest.py`, `tests/test_derivation_ui.py` e procedure. | B | Lasciare operative le invocazioni esistenti, comprese quelle del corpus strict. Percorsi d’esempio come `D:\fuPDF-test-corpus` e cache `tmp/fupdf-upstream` non richiedono spostamento. |
| Impostazioni applicative. Vista, zoom, schede, ricerca e selezioni operano nello stato in memoria. I parametri di revisione interessano il job, con configurazione nel manifest locale. Ricerca di namespace Qt, letture/scritture di impostazioni e registro in `src` e `packaging`. | C | Nessun archivio di preferenze applicative globali identificato in questa versione. Conservare la configurazione nei job. Verificare a parte le preferenze eventualmente mantenute dal sistema per le finestre native e l’apertura con Esplora file. |
| AppData e file temporanei. `services/review_store.py` usa `%LOCALAPPDATA%\fuPDF\review-jobs`, ripiego `%USERPROFILE%\AppData\Local\fuPDF\review-jobs`. `worker/client.py` usa `fupdf-review-`, `worker/derived_documents.py` usa `fupdf-derived-`, `services/structured_text_export.py` usa `.fupdf-text-*.tmp`. I file transazionali di Save usano `.pdf-annotator-{label}-*.pdf` accanto al target, il ledger `.review-*.tmp` nella directory di destinazione. | C per la radice persistente, B per i prefissi | Mantenere la radice iniziale del ledger. I prefissi temporanei non sono un indice di recupero. Conservare le regole di pulizia esistenti e la protezione degli eventuali candidati Save recuperabili. |
| Gestione credenziali Windows. `util/windows_credentials.py` usa `fuPDF/OpenAI` per lettura, scrittura e cancellazione della credenziale generica dell’utente, con `CRED_PERSIST_LOCAL_MACHINE`. Fallback sviluppo `OPENAI_API_KEY` quando il target è assente, secondo `resolve_key`. `PRIVACY.md` documenta il target. | C, conservare come B nella prima release | Condividere il target con fuPDF per mantenere la chiave recuperabile. La stessa impostazione vale per entrambe le versioni sotto lo stesso utente Windows. |
| Associazioni e collegamenti. Nel checkout non risultano installer, script di registrazione, risorse `.reg` o `.lnk`, ProgID fuPDF o AppUserModelID esplicito dichiarati dall’app. L’avvio tramite percorso PDF è supportato da `main.py`. L’host ha `HKCU\Software\Classes\Applications\fuPDF.exe\shell\open\command` = `"<cartella-stabile>\fuPDF.exe" "%1"`, `fuPDF.exe` nello storico `FileExts\.pdf\OpenWithList` e `fuPDF.lnk` sul desktop con destinazione `<cartella-stabile>\fuPDF.exe` e icona implicita. Il valore base visto in `HKCR\.pdf` è `winupdf`. `UserChoice/ProgId` non è risultato leggibile come valore in questa sessione. | A per nome e destinazioni nuove, C per registrazioni e collegamenti esistenti | Conservare la registrazione legacy durante la coesistenza. Il valore base `winupdf` non stabilisce quale sia il default effettivo dell’utente. Le osservazioni locali concordano con i riscontri storici rilevanti. [M30.2](M30_2_REPORT.md) · [M34.3](M34_3_REPORT.md) · [M35.5](M35_5_REPORT.md) |
| Processi e IPC. Il processo frozen si presenta come `fuPDF.exe`. Il launcher invoca `multiprocessing.freeze_support()`. `worker/client.py` usa `spawn`, pipe duplex, processo `pdf-{document_id}`, thread `ipc-{document_id}`. `worker/save_validation.py` usa `pdf-save-validator` e pipe unidirezionale. `worker/protocol.py` e i DTO usano identità documento, generazione, richiesta e revisione. `domain/annotation_clipboard.py` usa `application/x-personal-pdf-annotator-annotation`. | A per il basename Windows, B per IPC, MIME e nomi di worker, D per il probe `fupdf-m20-document-worker` | Conservare il dispatch frozen e il protocollo. Le pipe sono private della coppia padre/figlio e non risulta un endpoint di rendez-vous condiviso per marchio. Verificare copia/incolla fra versioni se supportato dal dominio e l’uscita dei figli dalla build rinominata. |
| Annotazioni native, proprietà PDF e formati. `worker/managed_corrections.py` scrive e interpreta la chiave PDF esatta `/fuPDFCorrection`. `worker/annotation_inventory.py` produce `fuPDF-correction-v1` e `unverified-fuPDF-correction` nei profili. `app/windows_author.py` usa `fuPDF` come fallback in assenza di nome Windows valido. Il nome autore finisce in `/T` nelle annotazioni pertinenti, incluso via servizio comune. Restano propri del PDF `/NM`, `/IT`, `/IRT`, `/RT`, `/Contents`, `/Subj`, popup e appearance. | B per marcatore e contratti, A per fallback dei nuovi commenti, D per autori e altri metadati storici nei PDF | Scrivere lo stesso marcatore con la stessa grafia. Mostrare `pdpdf` solo come fallback per nuove annotazioni manuali. Preservare i valori storici di `/T`, `/Creator`, `/Producer` e XMP dei PDF. `PDF Annotator` è un fallback tecnico separato del worker editoriale. |
| Snapshot e archivi delle revisioni. `review_snapshot.py` genera `snapshot-<id>.pdf` e gestisce estratti nel workspace del worker. `services/review_store.py`, `review_jobs.py` e `app/review_dialog.py` usano ID UUID, manifest v1, `batches/`, `attempts/`, `results/`, `corrections.json`, `report.json` e, quando previsti, report di applicazione e proposte testuali opzionali. `domain/editorial_batches.py` espone `fuPDF-m26.4-local-v1` nel manifest locale, distinto dal ledger v1 e dal payload remoto. | C per la radice, B per schema, ID, marker e meccanismi di snapshot | Conservare accesso al ledger, integrità e data minimization. «Apri archivio» apre la directory del job selezionato, senza fungere da storico di sessioni chiuse o da ripristino dello snapshot. |
| Diagnostica e log. `main.py` scrive `fuPDF bootstrap` e `fuPDF shutdown`. `util/logging.py` usa `%LOCALAPPDATA%\fuPDF\logs\fuPDF-<PID>.log`, con ripiego `%TEMP%\fuPDF\logs`, 128 KiB più un backup per file. Logger `pdf_annotator` e ramo Console su stderr. `packaging/windows/windowed_logging.py` lo inizializza nel bundle. `tests/run_suite.py` usa `fupdf-suite-`; `experiments/m21_snapshot_benchmark.py` usa `fupdf-m21-bench-`. | A per nuove righe di avvio e nuovi log eventualmente in `pdpdf/logs`, B per i nomi tecnici, D per i file già scritti | Aprire il nuovo percorso per i log futuri se si vuole riconoscerli subito. I log storici possono restare in sede senza importazione. Aggiornare informativa, istruzioni e precondizioni dei test con il percorso scelto. |
| Documentazione corrente e licenze. `README.md`, `CONTRIBUTING.md`, `PRIVACY.md`, `SECURITY.md`, intestazione `PROJECT_SPEC.md`, percorso ledger in `ARCHITECTURE.md`, istruzioni in `ACCEPTANCE_TESTS.md`, `packaging/windows/WINDOWS-PORTABLE.md`, `SOURCE-OFFER.md`, `THIRD_PARTY_NOTICES.md` nelle due sedi. | A per marchio e link correnti, B/C per i riferimenti tecnici effettivi, D per avvisi e attribuzioni | Conservare `LICENSE`, `LICENSES/`, avvisi dei font e dipendenze, nomi, versioni, fonti, hash e corrispondenza dei sorgenti. Aggiornare le istruzioni della nuova release mantenendo l’attribuzione e l’autorizzazione del logo storico. Collegare esplicitamente le note di release degli artefatti precedenti. |
| Test, fixture e guide manuali. `test_document_chrome_m17a2.py`, `test_welcome_panel_m33_3.py` e `test_packaging_resources.py` controllano il marchio visibile, la PE o la ricetta. `test_packaging_bootstrap.py` controlla i log, `test_windows_author.py` il fallback, `test_structured_text.py` la pulizia dei temporanei, `test_motivated_corrections_m192.py` il marker. `tests/derived_pdf_fixture.py`, `m10_helpers.py` e `m192_helpers.py` contengono autore, creator, titolo o testo fuPDF. `tests/fixtures/m10/acrobat-reader-editorials.pdf` contiene `fuPDF test helper` in Info `/Creator` e un’occorrenza in XMP, rilevate con lettura statica tramite pypdf. | A per aspettative pubbliche correnti, B per invarianti e variabili, D per fixture storiche, dati di prova e report | Aggiornare le aspettative sui nuovi artefatti, lasciare test/fixture che congelano i contratti legacy e il riferimento Adobe pubblico. Le guide `tests/manual/windows_first_release.md` e `windows_release_qualification.md` contengono sia comandi da aggiornare per le build future sia risultati storici da preservare. `test_derived_documents.py` contiene inoltre riferimenti descrittivi nel docstring e nel nome di un test. |
| Repository e URL. `README.md`, `CONTRIBUTING.md`, `PRIVACY.md`, `pyproject.toml`, guide Windows e note/report usano URL `github.com/Juan-DeDiosMartinez/fuPDF`. I riferimenti a `issues`, `releases/latest` e `blob/main` nelle guide correnti sono operativi. Gli URL verso release/tag specifici e gli asset `fuPDF-…` identificano materiale storico. | A per slug e URL operativi, D per storia e asset pubblicati | Coordinare i link canonici dopo il cambio GitHub. I riferimenti a un asset vecchio devono continuare a identificare quel file col nome e con l’hash originali. |
| Materiale storico. `M*_REPORT.md` e note/design M19, M21 e M24, `ROADMAP.md` per milestone concluse, `TEXTUAL_REVIEW_ARCHITECTURE_AUDIT.md`, `CHANGELOG.md`, `RELEASE_NOTES_0_20_{0,1,2}.md`, esperimenti M19/M20/M21, screenshot M33, metadati e nomi di binari/ZIP precedenti, backup stabili, commit e tag. | D | Conservare l’evidenza secondo la versione a cui appartiene. Le directory di lavoro ignorate `build/`, `dist/` e `tmp/` contengono copie derivate e ricevute. La candidata ha 188 entry nello ZIP binario sotto `fuPDF/` e l’archivio `sources/fuPDF-source-19dbd67597eed92e338bcec6f252554491ab44a3.zip` nello ZIP sorgenti. |

## Compatibilità e strategia di migrazione

### Annotazioni e motivazioni

Il rischio principale è la rinomina del marcatore `/fuPDFCorrection`. Il parser verifica la chiave esatta, un manifest JSON v1 limitato, le identità native `/NM` e il grafo dei componenti. Riconosce il `/StrikeOut` della cancellazione, il `/Caret` dell’inserimento e il gruppo Replace con `/IT /Replace` e `/RT /Group`. La motivazione è una risposta nativa `/Text`, con `/IRT` verso la correzione, `/RT /R`, contenuto, autore, popup e identità `:reason`. Cambiare il marcatore può far perdere l’editabilità del gruppo. Aggiungere una seconda chiave può violare la lista delle chiavi ammesse dalla versione precedente.

Per entrambe le direzioni di compatibilità, mantenere lettura e scrittura del marcatore originale, la validazione stretta e tutti i riferimenti. Conservare le annotazioni esterne e la modalità di sola lettura per grafi ambigui, misti o malformati. L’autore del commento è un dato editoriale e non una prova di proprietà. Il nuovo fallback va applicato solo al momento della creazione. Verificare le operazioni consentite su copie in entrambi i programmi e tramite Save, Save As, undo/redo e derivazione. Confrontare contenuto e aspetto di pagina, payload Unicode, motivazioni, popup e conteggio dei componenti.

### Archivi, snapshot e impostazioni

Usare un’unica radice canonica `%LOCALAPPDATA%\fuPDF\review-jobs` per le due versioni. Il ledger mantiene ciò che è stato pubblicato atomicamente nel singolo job. Un manifest registra identità, generazione, revisione, hash e parametri dello snapshot, con informazioni sui batch, ma non il percorso del PDF temporaneo. Lo snapshot e gli estratti sono legati al worker e alla sessione. Eventuali directory residue dopo un arresto non rendono un job riprendibile dopo il riavvio. Preservare i report e l’accesso tramite Esplora file, mantenendo «Apri archivio» per i job esposti in sessione. Separare i log futuri dagli archivi se si adotta `%LOCALAPPDATA%\pdpdf\logs`.

Non emerge un namespace di impostazioni generali da migrare. Conservare i parametri già nei manifest. Provare sotto il profilo Windows reale le eventuali preferenze di sistema dei selettori nativi e l’integrazione Shell. Le variabili `LOCALAPPDATA` e `TEMP` della sessione di audit sono reindirizzate al sandbox, quindi la lettura locale non certifica l’esistenza o il contenuto delle radici AppData del profilo reale.

Un trasferimento futuro della radice va autorizzato soltanto in presenza di un requisito concreto. Chiudere entrambe le app e i worker. Fare un backup separato verificato, censire i job per ID e hash dei file, e preparare la destinazione in staging privato sul volume di destinazione. Verificare schema, conteggi, hash e permessi prima di pubblicare atomicamente. Trattare lo stesso ID con lo stesso contenuto come già acquisito. Bloccare i conflitti di contenuto senza sovrascrivere. Conservare un solo archivio attivo, con l’originale recuperabile fuori dalla ricerca ordinaria, e rendere ripetibile la procedura dopo interruzioni. Verificare almeno due avvii e il rollback prima di autorizzare la pulizia. Evitare il trasferimento mentre `fuPDF` usa ancora la radice storica.

### Credenziale

Riutilizzare `fuPDF/OpenAI` con i comportamenti correnti di lettura, modifica e rimozione. Il cambio di credenziale in una versione riguarda anche l’altra. Un errore del vault deve restare distinguibile da un target mancante. Il fallback di sviluppo resta invariato. Usare credenziali sintetiche negli automatici e un profilo di prova nelle verifiche Windows, con audit limitato agli esiti e senza valori nei log o negli archivi.

Qualora in futuro fosse necessario cambiare target, adottare un cutover concordato con la fine della coesistenza. Verificare il target nuovo, consultare lo storico solo se il nuovo è assente e fermarsi se entrambi sono presenti con valori diversi. In una migrazione autorizzata, copiare il valore esclusivamente in memoria, rileggere il target nuovo e rendere il cutover ripetibile. La rimozione del target storico richiede conferma dopo la verifica e un percorso di rollback che non esporti segreti. La semantica di rimozione deve impedire che il fallback storico ripristini una chiave appena cancellata. Con il target conservato, duplice copia e marker di migrazione non servono.

### Integrazione e coesistenza Windows

Installare la nuova cartella a fianco della stabile, per esempio `C:\pdpdf\stable\pdpdf.exe`, con `_internal` della stessa build. Creare un collegamento `pdpdf.lnk` con destinazione, icona e directory di avvio coerenti. Mantenere temporaneamente funzionanti il vecchio collegamento, il comando registrato e l’eseguibile legacy. Per un bundle portabile, il percorso più semplice è selezionare il nuovo eseguibile in «Apri con» e, se l’utente lo desidera, impostarlo come predefinito da Windows. Se una fase successiva prevede registrazione esplicita, usare una voce per utente per `Applications\pdpdf.exe` e, se serve per l’integrazione, un ProgID dedicato come `pdpdf.PDF`. Aggiornare descrizione, comando quotato con `"%1"`, icona e dichiarazione *.pdf nelle voci di proprietà dell’app. `UserChoice` resta sotto controllo dell’utente tramite Windows. Per i pin esistenti, prevedere rimozione e nuovo pin da parte dell’utente. Valutare un AppUserModelID stabile solo se si introduce la relativa integrazione. [Application Registration](https://learn.microsoft.com/en-us/windows/win32/shell/app-registration) · [Windows 11 Default Apps](https://learn.microsoft.com/en-us/windows/apps/develop/windows-integration/default-apps-platform) · [AppUserModelID](https://learn.microsoft.com/en-us/windows/desktop/properties/props-system-appusermodel-id)

La coesistenza proposta è tra installazioni e copie di lavoro distinte. L’unicità di sorgente e destinazione è coordinata nel singolo `DocumentManager` e i controlli in Save e derivazione ricontrollano l’identità del file. La scansione non ha individuato un’esclusione globale fra due processi GUI. Finché tale garanzia manca, usare una sola app alla volta per PDF e destinazione condivisi. Consentire prove contemporanee solo con copie e output distinti e operazioni sulla credenziale coordinate. Prima di dichiarare supportata la scrittura concorrente, verificare l’esclusione tra versioni su identità di file, alias e destinazioni, senza bloccare la GUI. Prima di ritirare fuPDF, provare con i collegamenti nuovi l’apertura di nomi con spazi e Unicode e confermare la scelta del gestore `.pdf`. Il rollback può riusare l’installazione storica, il collegamento legacy, il ledger e la credenziale condivisi.

## Risorse grafiche

| Percorso o risorsa | Formato e dimensioni | Uso e generazione | Requisito per la sostituzione |
| --- | --- | --- | --- |
| `src/pdf_annotator/assets/branding/fupdf.png` | PNG RGBA 8 bit per canale, 1448 × 1086 px, 452.431 byte | Master storico raster, caricato da Qt per l’icona globale e per il simbolo in barra, riquadro 31 × 24 px logici. Sorgente per l’ICO. Il build lo legge. | L’utente fornisce il nuovo master già predisposto, con trasparenza e margini trasparenti, preferibilmente separabile dal wordmark. Se fornisce un vettoriale originale, derivare un PNG RGBA ad alta risoluzione per il runtime attuale. Verificare leggibilità su sfondo scuro e a 16 px. |
| `src/pdf_annotator/assets/branding/fupdf.ico` | ICO, sette frame PNG 32 bit, 16, 24, 32, 48, 64, 128 e 256 px quadrati, 61.619 byte | Generato da `prepare.py` dal PNG con ritaglio alfa, margine, ridimensionamento e DPI fisso. Qt lo usa nel riquadro 90 × 90 logici della schermata iniziale. PyInstaller lo incorpora nella PE e lo distribuisce come file. | Rigenerare dal nuovo master, conservando tutti e sette i frame, alfa, resa ai piccoli tagli, produzione deterministica e lettura con `qico.dll`. Se serve un simbolo semplificato, farlo fornire o approvare dall’utente. |
| `src/pdf_annotator/assets/branding/wordmark.png` | PNG RGBA 8 bit per canale, 329 × 144 px, 5.457 byte | Scritta storica estratta dalla maschera delle lettere del logo e resa in `#FF7A59`. Barra, 52 × 23 px logici, più il nome accessibile separato. Incluso dallo spec e dal package. Il preparatore attuale non lo genera. | L’utente fornisce la scritta ufficiale `pdpdf` o approva l’estrazione da un master con scritta separabile. Derivare PNG trasparente ad alta densità, accertando proporzioni, contrasto, spaziatura e allineamento nel riquadro esistente. |
| `dist/windows/v0.20.2-rc/fuPDF/_internal/pdf_annotator/assets/branding/` e `fuPDF.exe` | I tre file distribuiti coincidono byte per byte con le copie sorgente. Lettura statica della risorsa PE conferma gli stessi sette tagli. | Copie create dal build e riutilizzate nello ZIP. Shell, barra delle applicazioni e collegamenti possono mostrare l’icona PE. | Per la prossima build, verificare corrispondenza fra sorgenti, copia frozen, risorsa PE, icona Shell e grafica effettivamente vista. |
| `src/pdf_annotator/app/ui_chrome.py` e icone native Qt | Glifi QPainter su griglia 24 × 24, rasterizzati per misura/DPR del controllo. Icone di sistema e stile Qt. | Strumenti, proprietà, navigazione e pulsante Apri. Nessun file del logo richiesto. | Esclusi dalla sostituzione del marchio. Gli otto file TTF in `assets/fonts/` sono risorse tipografiche funzionali con avvisi propri. |

L’utente deve fornire il master, la scritta separata se il master non consente di ricavarla con fedeltà e l’autorizzazione a ridistribuire gli asset risultanti. PNG applicativo, ICO e wordmark estraibile possono derivare dai materiali approvati. Nessun asset del sito è richiesto per qualificare il desktop.

### Screenshot storici

| Percorsi in Git | Formato e dimensioni fisiche | Uso |
| --- | --- | --- |
| `M33_1_screenshots/desktop-windows-prima.jpg`, `desktop-windows.jpg` nella stessa cartella | JPEG 1040 × 690 px | Raffronto desktop. |
| `M33_1_screenshots/{prima,dopo}/01-avvio.png`, `02-pdf.png`, `03-menu-file.png`, `04-schede.png` | PNG 1300 × 863 px ciascuno | Confronto di avvio, PDF, menu e schede. |
| `M33_1_screenshots/{prima,dopo}/05-massimizzata.png` e `06-dialogo.png` | PNG 1920 × 1140 e 775 × 700 px, rispettivamente | Confronto finestra e dialogo. |
| `M33_1_screenshots/rifinitura/{01-avvio,02-pdf}.png` | PNG 1300 × 863 px | Rifinitura della barra. |
| `M33_2_screenshots/{prima,dopo}/{01-strumenti,02-casella,03-callout,04-testo-selezionato,05-selettore-testo,06-selettore-callout,07-selettore-evidenziatore}.png` | PNG 862 × 588 px ciascuno | Confronto glifi e stati. |
| `M33_2_screenshots/tavola-icone.png` | PNG 890 × 646 px | Tavola storica. |
| `M33_3_screenshots/100-{1040x690,530x350,760x460}.png` | PNG 1040 × 690, 530 × 350 e 760 × 460 px | Schermata di avvio al 100%. |
| `M33_3_screenshots/125-{1040x690,530x350,760x460}.png` | PNG 1300 × 863, 663 × 438 e 950 × 575 px | Schermata di avvio al 125%. |
| `M33_3_screenshots/150-{1040x690,530x350,760x460}.png` | PNG 1560 × 1035, 795 × 525 e 1140 × 690 px | Schermata di avvio al 150%. |

Le 40 catture/tavole in Git sono evidenze M33 **D**, prodotte nelle verifiche di quelle milestone e fuori dalla build. Non richiedono sostituzione. Per eventuali istruzioni correnti, produrre nuove catture dopo il collaudo del nuovo marchio.

## Repository e distribuzione

1. Prima della rinomina, annotare ID del repository, owner, branch predefinito, SHA dei ref, tag annotati, issue/PR rappresentative, release e nomi, dimensioni e hash degli asset. Inventariare in lettura le integrazioni lato GitHub, webhook, link esterni, eventuali flussi Actions, Pages e URL raw. Non risultano workflow GitHub, file `CNAME` o configurazioni di sito nel checkout esaminato. I controlli pubblici in M38.1 coprono repository e release, non la configurazione amministrativa.
2. Una volta autorizzata, usare **Settings → Repository name → Rename** nello stesso repository, sotto lo stesso owner, verificata la disponibilità dello slug `pdpdf`. L’operazione mantiene l’identità del repository. Conservare commit, default branch, tag, issue, release e asset esistenti. GitHub prevede reindirizzamenti Web e Git dal nome precedente. Gli URL di siti Pages e le chiamate ad Actions ospitate nel repository hanno eccezioni. Lasciare libero il vecchio slug per conservare i reindirizzamenti. [GitHub Docs, rinominare un repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository)
3. Verificare con i riferimenti censiti l’accesso ai vecchi URL e quelli canonici nuovi, incluso download di asset e hash. Verificare l’ID invariato, i tag, i numeri delle issue e le release. Aggiornare allora `origin` dei checkout interessati a `https://github.com/Juan-DeDiosMartinez/pdpdf.git` e correggere descrizione pubblica e link correnti. Per i download delle versioni storiche, mantenere i basename `fuPDF-…`. Conservare evidenze di pubblicazione e puntamenti storici.
4. Adottare per le build future `pdpdf.exe`, cartella `pdpdf/` con `_internal/`, `pdpdf-<versione>-windows-x64.zip`, `pdpdf-<versione>-windows-x64-sources.zip` e archivio applicativo esatto `pdpdf-source-<commit-completo>.zip`. Mantenere i nomi generici `RELEASE-ASSETS.json`, `RELEASE-SOURCE.json`, `SHA256SUMS.txt` e `BUNDLE-INVENTORY.txt`, aggiornandone i riferimenti e gli hash per quella build. Il pacchetto sorgenti deve continuare a collegare il commit e il tree compilati col sorgente corrispondente e gli upstream effettivi, secondo la procedura vigente.
5. Il dominio `pdpdf.org` è **candidato**. Disponibilità, titolarità, DNS e hosting restano da confermare in una fase separata. Il rebranding desktop può procedere senza usarlo come URL pubblico. Nessun acquisto, modifica DNS, aggiornamento GitHub o pubblicazione in M38.1.

## Piano per milestone

| Fase proposta | Lavoro e condizione di uscita |
| --- | --- |
| M38.2 — Marchio nell’app e build | Ricevere materiali approvati. Aggiornare display Qt, accessibilità, bootstrap, fallback autore per nuove annotazioni, immagini, PE e nomenclatura futura. Conservare i contratti PDF, IPC, package, radice ledger e vault. Allineare le guide correnti e i test di identità e persistenza. Uscita con build candidata separata e AT-M38-01–04 sui rispettivi ambiti, senza pubblicazione. |
| M38.3 — Passaggio Windows e qualifica | Provare profilo aggiornato, installazione affiancata, archivio, credenziale, scelta del gestore PDF, shortcut e rollback. Eseguire i gate Windows e PDF sotto elencati, la suite strict della candidata e i controlli statici di packaging/privacy. Chiudere le prove su una build esatta, approvata dall’utente. |
| M38.4 — Rinomina GitHub | Azione amministrativa separata, dopo baseline e autorizzazione. Rinomina in sede, verifica continuità, aggiornamento dei remote e dei link operativi. Tag, release e asset storici rimangono riferimenti verificabili. |
| M38.5 — Pubblicazione della prima release pdpdf | Solo dopo approvazione esplicita. Fissare versione e commit, verificare asset collaudati e sorgente corrispondente, pubblicare e verificare download e hash. `v0.20.2` fuPDF resta la baseline di collaudo. La decisione sul numero della prima release pdpdf appartiene alla fase di rilascio. |

Internazionalizzazione e sito ufficiale seguono il rebranding con un mandato separato. L’identità, i contratti persistenti e le trasformazioni PDF non dipendono dalla lingua dell’interfaccia.

## Test di accettazione necessari

Tutti i gate sotto elencati per **pdpdf** sono **NOT RUN** in M38.1. Gli ID `AT-M38-*` sono proposte di questo audit.

| Gate | Prova e risultato atteso |
| --- | --- |
| **AT-M38-01 — Identità UI e risorse** | Avvio da sorgente e portabile, anche da directory di lavoro diversa. Titolo, barra, nome accessibile, welcome, dialogo bootstrap e help con `pdpdf`. Brand, logo e wordmark a 100%, 125%, 150% e, se disponibile, 200%, anche in finestra stretta. Icona Shell/taskbar leggibile al taglio piccolo. Riprendere AT-M33.1-01–02 e AT-M33.3-01. |
| **AT-M38-02 — PE, packaging e processi** | Riprendere AT-RC-01–04 e AT-M34.2-01–04 sulla build esatta. Verificare AMD64 GUI, campi PE e sette frame, avvio argomenti PDF Unicode/con spazi, nessun worker orfano, isolamento delle schede, versione, manifest, hash, CRT, plugin, licenze, contenuto e sorgente corrispondente. Controllare tracce legacy consentite e assenza di dati privati o segreti nella distribuzione. Qualificare Windows pulito separatamente. |
| **AT-M38-03 — PDF retrocompatibile** | Fixture sintetiche prodotte da fuPDF con Delete, Insert, Replace, gruppi con motivazione e commenti esterni. Aprire in pdpdf e modificare per i tipi consentiti, annullare/ripetere, salvare e riaprire in entrambe le versioni. Verificare lo stesso `/fuPDFCorrection`, relazioni, Unicode, motivazioni, autore storico, geometria e pagina intatta. Ripetere su PDF nuovo con autore di fallback pdpdf, grafo ambiguo e derivazione. AT-CMD-01, AT-EDIT-01–04, AT-DERIVE-02/13 e prove di preservazione pertinenti. |
| **AT-M38-04 — Archivi, credenziale, log** | In un profilo di prova, popolare un ledger v1 con job concluso, parziale e interrotto. Verificare gli stessi ID, hash, conteggi, report e directory, esiti conservati dopo riavvio e assenza di copie o di falsa ripresa da snapshot chiuso. Coprire vault presente, assente, errore, modifica e rimozione con chiave sintetica, fallback sviluppo e percorsi/rotazione log. Se si introduce migrazione, includere interruzione, retry, spazio insufficiente, conflitto, permessi, doppio avvio e rollback. |
| **AT-M38-05 — Windows, preferenze e rollback** | Collaudo con il profilo Windows reale o in una VM di prova. Avvio dai due collegamenti e da «Apri con», doppio clic secondo scelta esplicita dell’utente, percorso con spazi e Unicode, pin, icona, preservazione di un altro default e rimozione controllata dei riferimenti legacy. Confermare preferenze che Windows conserva, installazione affiancata e riuso della stabile. Verificare il rischio di due GUI su stesso file/destinazione prima di dichiarare supporto concorrente. |
| **AT-M38-06 — Interoperabilità esterna** | Ripetere AT-ACROBAT-06–09 e AT-INDESIGN-01–04 sulla build candidata se si intende confermare l’interoperabilità della release. Acrobat e InDesign sono prove distinte. InDesign richiede coppia sorgente/export invariata, tipo corretto, `Accept` disponibile e confronto esatto del testo risultante. Per i derivati, registrare separatamente il risultato delle prove Adobe. |
| **AT-M38-07 — Continuità GitHub e release** | Verificare vecchi e nuovi URL, ID repository, HEAD/tag, issue e release, asset storici con hash invariati e corrispondenza fra nuovi binari e sorgenti. Scaricare e ricontrollare gli asset della release esatta dopo pubblicazione autorizzata. |
| **AT-M38-08 — Regressione strict** | Eseguire `& .\.venv\Scripts\python.exe -B -m tests.run_suite` con `QT_QPA_PLATFORM=offscreen`, `FUPDF_TEST_CORPUS` disponibile e `FUPDF_TEST_CORPUS_STRICT=1`. Usare il runner separato per i test senza motore e PDF engine. Registrare risultati effettivi, skip, commit e ambiente della nuova candidata. |

## Verifiche svolte in M38.1

- `git status --short --branch`, `git branch -vv --no-abbrev`, `git remote -v`, `git log -8 --oneline --decorate`, `git show -s 19dbd67`, `git rev-parse 'HEAD^{tree}'` e `git rev-list --left-right --count origin/main...HEAD`. Branch, commit, tree e riferimenti locali riscontrati.
- `git grep -in -I -e fupdf -e pdpdf -e 19dbd67 -e '0\.20\.2'`, `git ls-files` e ricerche mirate `rg` per i punti d’ingresso e gli identificatori senza il marchio. Lettura statica di PNG, JPEG, ICO, metadati della fixture Adobe e indici ZIP. pypdf ha emesso avvisi sulla mappa Unicode durante un controllo secondario di estrazione del testo della fixture, che non è usato come evidenza di preservazione. Info e XMP sono stati letti separatamente.
- `Get-FileHash -Algorithm SHA256` sui sei artefatti della candidata, lettura di `VersionInfo` e delle risorse icona dell’EXE, controllo statico di PE AMD64 con sottosistema GUI e confronto byte per byte degli asset grafici. Lettura mirata `Get-Item` del registro visibile e delle proprietà del collegamento esistente. Nessun avvio di fuPDF e nessuna automazione GUI.
- Verifica finale con `git diff --check`, `git diff --no-index --check -- NUL M38_1_REPORT.md`, `git diff --cached --exit-code`, `git status --porcelain=v1 -uall` e controllo delle righe indicizzate. Solo `M38_1_REPORT.md` aggiunto al working tree. Indice vuoto. Suite, build, rebranding, internazionalizzazione e pubblicazione esclusi da M38.1.

## Appendice — Indice delle occorrenze testuali tracciate

I numeri si riferiscono a `19dbd67`. Una riga può contenere più occorrenze. L’indice esclude il presente audit. Comprende riferimenti attivi e storici, classificati per uso nelle sezioni precedenti.

| Percorso | Righe |
| --- | --- |
| `ACCEPTANCE_TESTS.md` | 343, 1642, 1643, 1705, 1708, 1748, 1864 |
| `ARCHITECTURE.md` | 273 |
| `CONTRIBUTING.md` | 1, 6, 8, 73, 85, 86, 90 |
| `M19_1_REPORT.md` | 7, 16, 202, 242, 244 |
| `M19_2_ANALYSIS.md` | 386 |
| `M19_2_REPORT.md` | 32, 110, 250, 260, 265 |
| `M19_REPORT.md` | 15, 79, 200, 255 |
| `M21_1_DESIGN.md` | 1, 73, 97, 110 |
| `M21_2_REPORT.md` | 1 |
| `M21_5_COLLAUDO.md` | 1, 18, 21, 35, 48 |
| `M23_1_REPORT.md` | 5, 155, 159 |
| `M24_1A_REPORT.md` | 11 |
| `M24_1C_NORMALIZATION_REPORT.md` | 23 |
| `M24_1C_REPORT.md` | 27, 39 |
| `M24_1_REPORT.md` | 60 |
| `M26_1_REPORT.md` | 1 |
| `M26_2A_REPORT.md` | 1 |
| `M26_2B_REPORT.md` | 1 |
| `M26_3_REPORT.md` | 1 |
| `M26_4A_REPORT.md` | 1 |
| `M26_4B_REPORT.md` | 1 |
| `M26_4_REPORT.md` | 1 |
| `M26_5_REPORT.md` | 1 |
| `M26_6A_REPORT.md` | 1, 62 |
| `M26_6B_REPORT.md` | 1, 165 |
| `M27_1_REPORT.md` | 1 |
| `M27_2_REPORT.md` | 1, 315 |
| `M27_3_REPORT.md` | 1, 93, 94, 99 |
| `M28_1_REPORT.md` | 1, 72, 130 |
| `M28_2_REPORT.md` | 1 |
| `M29_1_REPORT.md` | 1 |
| `M30_1_REPORT.md` | 1, 41, 58, 59, 60, 63, 74, 76 |
| `M30_2_REPORT.md` | 1, 11, 26, 27, 48, 50, 52, 56 |
| `M31_1_REPORT.md` | 1, 20 |
| `M31_2_REPORT.md` | 1, 66 |
| `M32_1_REPORT.md` | 1, 145 |
| `M32_2A_REPORT.md` | 1, 98, 107, 147 |
| `M32_2_REPORT.md` | 1, 86 |
| `M33_1_REPORT.md` | 1, 6, 28 |
| `M33_2_REPORT.md` | 1, 10 |
| `M33_3_REPORT.md` | 1, 15 |
| `M34_1_REPORT.md` | 1 |
| `M34_2_REPORT.md` | 1, 44, 52, 56, 57, 58, 79, 90, 96, 98, 116, 198, 201 |
| `M34_3_REPORT.md` | 1, 42, 43, 53, 57, 61, 64, 66, 68 |
| `M35_1_REPORT.md` | 1, 90 |
| `M35_2_REPORT.md` | 1, 29, 32, 42, 96, 97, 116, 117 |
| `M35_4_REPORT.md` | 1, 19, 43, 47, 48, 49, 67, 73, 74, 113 |
| `M35_5_REPORT.md` | 1, 36, 37, 47, 52, 53, 55, 58, 72 |
| `M36_2_REPORT.md` | 1, 27, 51 |
| `M36_3_REPORT.md` | 1 |
| `M37_1A_REPORT.md` | 1, 114, 135 |
| `M37_1_REPORT.md` | 1, 56, 58, 59, 88 |
| `M37_2_REPORT.md` | 1, 108, 109 |
| `PRIVACY.md` | 1, 6, 18, 30, 33, 50, 51, 52, 59, 71, 77, 83, 85, 89, 97, 98 |
| `PROJECT_SPEC.md` | 1 |
| `README.md` | 1, 3, 32, 34, 36, 41, 63, 72, 89, 145, 154, 161 |
| `RELEASE_NOTES_0_20_0.md` | 1, 33, 35 |
| `RELEASE_NOTES_0_20_1.md` | 1, 23, 34 |
| `RELEASE_NOTES_0_20_2.md` | 1, 23 |
| `ROADMAP.md` | 526, 1085 |
| `SECURITY.md` | 14 |
| `TEXTUAL_REVIEW_ARCHITECTURE_AUDIT.md` | 1 |
| `THIRD_PARTY_NOTICES.md` | 3, 26, 51, 78, 100, 104, 105 |
| `experiments/m19/motivated_corrections.py` | 113, 114, 117 |
| `experiments/m20/APPLY.md` | 1, 5, 18, 30 |
| `experiments/m20/LOCALIZATION.md` | 1, 22 |
| `experiments/m20/README.md` | 1, 3 |
| `experiments/m20/apply.py` | 1, 84, 194 |
| `experiments/m20/localize.py` | 73 |
| `experiments/m20/review.py` | 195 |
| `experiments/m21_snapshot_benchmark.py` | 155 |
| `packaging/windows/SOURCE-OFFER.md` | 3, 11, 48, 77 |
| `packaging/windows/THIRD_PARTY_NOTICES.md` | 13, 19, 58 |
| `packaging/windows/WINDOWS-PORTABLE.md` | 1, 3, 4, 58, 67, 74, 76 |
| `packaging/windows/build.ps1` | 27, 29, 41, 69, 70, 75, 76 |
| `packaging/windows/build_environment.py` | 152, 173, 206, 207 |
| `packaging/windows/fupdf.spec` | 8, 10, 12, 22, 23, 61, 71, 76, 79 |
| `packaging/windows/prepare.py` | 101, 103, 104, 113, 122 |
| `packaging/windows/qt_probe.py` | 1 |
| `packaging/windows/stage_source_archives.py` | 61 |
| `packaging/windows/version_info.txt` | 6, 8, 9 |
| `pyproject.toml` | 8, 24, 25 |
| `src/pdf_annotator/app/branding.py` | 12, 13 |
| `src/pdf_annotator/app/message_dialog.py` | 1 |
| `src/pdf_annotator/app/windows_author.py` | 35 |
| `src/pdf_annotator/domain/editorial_batches.py` | 68 |
| `src/pdf_annotator/main.py` | 1, 68, 70, 77 |
| `src/pdf_annotator/services/review_store.py` | 16 |
| `src/pdf_annotator/services/structured_text_export.py` | 79 |
| `src/pdf_annotator/util/logging.py` | 15, 19, 21 |
| `src/pdf_annotator/util/windows_credentials.py` | 10 |
| `src/pdf_annotator/worker/annotation_inventory.py` | 349 |
| `src/pdf_annotator/worker/client.py` | 359 |
| `src/pdf_annotator/worker/derived_documents.py` | 172 |
| `src/pdf_annotator/worker/managed_corrections.py` | 1, 16 |
| `tests/conftest.py` | 31 |
| `tests/corpus.py` | 10, 18, 19 |
| `tests/derived_pdf_fixture.py` | 46 |
| `tests/m10_helpers.py` | 121 |
| `tests/m192_helpers.py` | 175, 178 |
| `tests/manual/public_pdf_fixtures.md` | 60, 61, 75, 143, 145, 149, 157 |
| `tests/manual/windows_build_environment.md` | 41 |
| `tests/manual/windows_first_release.md` | 16, 25, 61, 64, 82, 83, 103, 104, 105 |
| `tests/manual/windows_packaging.md` | 8, 16, 21, 39, 46, 49, 74, 75, 105, 118 |
| `tests/manual/windows_redistribution.md` | 16, 24, 54, 116, 142, 176, 190 |
| `tests/manual/windows_release_qualification.md` | 10, 30, 47, 94, 114, 124, 127, 180, 187, 194, 199, 200, 201, 242, 254, 257, 273, 283, 289, 301, 350, 356 |
| `tests/run_suite.py` | 33 |
| `tests/test_derivation_ui.py` | 352 |
| `tests/test_derived_documents.py` | 1, 55 |
| `tests/test_document_chrome_m17a2.py` | 46, 206 |
| `tests/test_motivated_corrections_m192.py` | 170, 179 |
| `tests/test_packaging_bootstrap.py` | 77, 104 |
| `tests/test_packaging_resources.py` | 23, 92, 98, 99, 118, 119, 151, 160, 161 |
| `tests/test_structured_text.py` | 120 |
| `tests/test_welcome_panel_m33_3.py` | 29 |
| `tests/test_windows_author.py` | 13, 14 |
