# M39.1 — Audit e progettazione dell’internazionalizzazione

**4 dicembre 2026 · Baseline locale `25b12d3` con il consolidamento documentale M38.4 nel working tree.**

Per v0.21.0 propongo inglese come lingua sorgente, cataloghi nativi Qt e scelta **Automatico / Italiano / English** applicata al successivo avvio normale. La revisione IA usa una preferenza propria per la lingua delle motivazioni, inizialmente agganciata alla lingua effettiva dell’interfaccia. Il modello lavora sulla lingua del passaggio da revisionare. L’applicabilità di una proposta nel PDF dipende dalla verifica deterministica del bersaglio e della geometria.

M38.4 è chiusa. Il rebranding è approvato e l’utente ha confermato di aver aggiornato personalmente la descrizione e i topic del repository GitHub. I riferimenti della rinomina e le evidenze storiche sono nel [report M38.4](M38_4_REPORT.md). La versione locale corrente è `0.20.2`. Il controllo `AT-M38-05` per derivare dalla stessa scheda subito dopo **Salva** e **Salva con nome** resta un gate della futura candidata, come indicato nei [test di accettazione](ACCEPTANCE_TESTS.md#m38--qualificazione-della-candidata-windows-v0210).

L’utente ha approvato l’audit all’avvio di M39.2. La [roadmap](ROADMAP.md#m392--infrastruttura-di-internazionalizzazione) registra le decisioni approvate, compresi il percorso definitivo `%LOCALAPPDATA%\pdpdf\settings.ini` e le indicazioni successive su autore IA e suffissi. Le righe di sorgente nell’appendice si riferiscono alla baseline dell’audit.

### Requisiti e confini dell’audit

L’audit copre `DOC-01..05`, `ANN-01..11`, `SIDE-01..05`, `VIEW-01..07`, `SEARCH-01..04`, `DERIVE-01..02`, `PDF-01..06`, la gestione errori e le specifiche M21, M26, M27 e M31 sulla revisione. Restano vincolanti A-01..06, l’identità delle richieste asincrone, la barriera di revisione del salvataggio e la mutazione tramite i comandi comuni. I gate `AT-I18N-*` nel piano sono proposte da approvare. [Specifica](PROJECT_SPEC.md) · [Architettura](ARCHITECTURE.md) · [Accettazione](ACCEPTANCE_TESTS.md) · [Roadmap](ROADMAP.md)

## Inventario dei testi

Analisi statica di `src/pdf_annotator` e dei punti di ingresso Windows. Il censimento usa l’AST Python per individuare letterali, f-string e valori di tabelle, poi segue gli usi in azioni Qt, widget, paint, ruoli dei modelli, tooltip, accessibilità, propagazione degli errori, richieste IA e scrittura PDF/JSON. L’appendice registra le righe dei sorgenti e raggruppa i duplicati nello stesso file. Un uso conta per occorrenza sorgente, anche quando il testo è identico altrove. Le etichette derivate dai preset contano una volta per valore sorgente. Un modello composto e i suoi fallback traducibili possono avere occorrenze distinte. I numeri misurano il lavoro di migrazione e includono i modelli da formattare e le diagnostiche veicolate da codice. Le chiavi risultanti nei TS dipenderanno dai contesti e dalla composizione scelta.

| Ambito | Occorrenze | Punti principali |
| --- | ---: | --- |
| Menu, cornice, schermata iniziale, ricerca, pagina e stato | 50 | `app/main_window.py`, `welcome_panel.py`, `window_chrome.py`, `ui_chrome.py`, `viewer/pdf_view.py`, `search.py`, `text_selection.py` |
| Strumenti, proprietà, palette, sidebar e lettore note | 149 | `app/main_window.py`, `annotation_sidebar.py`, `viewer/pdf_view.py`, `sticky_notes.py`, `domain/styles.py` |
| Apertura, salvataggio, chiusura, conferme e avvio | 43 | `app/main_window.py`, `message_dialog.py`, `branding.py`, `canonical_fonts.py`, `document_manager.py`, `save_coordinator.py`, `util/errors.py`, `worker/save_service.py` |
| Divisione, estrazione, miniature, conferme e recupero | 105 | `app/derivation_*.py`, `page_thumbnails.py`, `file_resolver.py`, `worker/derived_*.py`, `document_service.py`, `client.py` |
| Configurazione IA, credenziali, consenso, avanzamento, costi e risultati | 122 | `app/review_dialog.py`, `review_controller.py`, `review_application.py`, `main_window.py`, `services/review_contract/prompt_profiles.py` |
| Errori di mutazione e diagnostica IPC della revisione | 55 | `domain/errors.py`, `worker/client.py`, `document_service.py`, `review_application.py`, `review_snapshot.py`, `textual_review.py` |
| Testi propri della riga di comando | 5 | `main.py`, incluso l’aiuto per `--smoke` e il rifiuto della sonda quando congelata |
| **Totale tabellato** | **529** | Conteggio per siti sorgente nell’appendice |

**Accessibilità.** I 30 siti `setAccessibleName` in `app` e `viewer` sono un conteggio trasversale. Comprendono marca, nomi impostati da helper, nomi dinamici e didascalie condivise con tooltip. `page_thumbnails.py` fornisce anche `AccessibleTextRole` e `AccessibleDescriptionRole` per pagina, etichetta e punto di divisione. Il testo derivato con `.lower()` da un altro nome accessibile va sostituito da messaggi completi per i quattro pulsanti di variazione dell’intervallo. Verificare anche la resa implicita dei pulsanti icona, delle schede, dei controlli disabilitati e dei testi disegnati con `QPainter`. Preservare etichette pagina e nomi dei file come dati.

**Qt e Windows.** I quattro selettori file/cartella sono `Apri PDF`, `Salva PDF con nome`, `Salva PDF estratto` e `Cartella per i PDF`. I titoli e i filtri vengono dall’app. Pulsanti standard di `QDialogButtonBox` e `QMessageBox`, menu contestuali standard dei controlli di testo e nomi delle scorciatoie derivano da Qt quando usa i suoi widget. I pulsanti della cornice personalizzata sono dell’app. I dialoghi nativi, Explorer avviato da «Apri cartella» o «Apri archivio» e le UI del sistema seguono Windows. I testi dinamici di Qt, del sistema e dell’help standard di `argparse` sono superfici esterne al conteggio dei letterali applicativi. I nomi dei tasti e le configurazioni `QKeySequence` vanno verificati senza cambiare le scorciatoie. [Qt QFileDialog](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QFileDialog.html)

### Classificazione e stringhe che richiedono un trattamento specifico

| Classe | Cosa entra nei cataloghi o nella formattazione | Contratto da preservare |
| --- | --- | --- |
| UI e accessibilità | Etichette, istruzioni, conferme, avvisi privacy, descrizioni delle proprietà, messaggi di errore, tooltip, contatori e testi disegnati. `B`, `I`, `N`, `%`, `+`, `−`, `pt` e i separatori vanno valutati con la rispettiva etichetta accessibile. | `objectName`, ruoli Qt, valori `QAction.data()`, impostazioni, famiglie font, layout e scorciatoie. `PDF`, `RGB`, `CMYK`, `USD`, `pdpdf`, `OpenAI` e nomi dei modelli sono sigle o nomi propri. |
| Palette e tipo di annotazione | Cinque colori di evidenziatore, otto colori condivisi da penna/bordo/testo e sei riempimenti, riusati nelle azioni e nei tooltip generati da slug. Presentare separatamente i 12 tipi noti della sidebar, le 10 terminazioni linea e il fallback di sottotipo nativo. | I preset già usati come chiavi, inclusi `Giallo` e `pale-yellow`, e i valori RGB rimangono identici. Nessuna traduzione di `AnnotationKind`, `/Subtype`, `/IT`, `/NM` o della geometria. |
| Errori e risultati di servizi, worker e dominio | Rendere nella GUI `ErrorInfo`, `MutationError`, gli errori di validazione delle pagine, i codici di credenziali e i dizionari per stato applicazione, batch e revisione. Gli errori dettagliati di `derived_forms.py` e `derived_structure.py` passano oggi come prosa in `str(exc)`. Il salvataggio può aggiungere un percorso di recupero. | Codici come `DERIVE_UNSUPPORTED`, `SAVE_FAILED`, `REVIEW_SOURCE_CHANGED`, `stale_text_target`, stati, conteggi, cause diagnostiche, dettagli delle eccezioni interne e chiavi JSON rimangono dati. I messaggi oggi emessi dal worker IA vengono spesso ridotti al codice già in `services/review_worker.py`. Tracciare quel confine per evitare traduzioni duplicate. |
| Testo e metadati dei documenti | Tradurre le didascalie dell’app attorno a motivazioni, oggetti, date e autori. Formattare valori nativi quando interpretabili e conservare la stringa originale quando la data PDF è incompleta o invalida. | Testo del PDF, stringa cercata, estratti, note, autori, oggetti, target, testo della sostituzione, etichette pagina e percorsi mantengono caratteri e ordine. I suffissi correnti `_estratto.pdf` e `_pXX-YY.pdf` sono convenzioni di output. Propongo di conservarli in v0.21.0 per stabilità dei nomi suggeriti e dei flussi esistenti. |
| Dati della revisione | Tradurre la presentazione dei risultati e dei costi al momento della lettura. Il JSON persiste `reason` come testo editoriale quando il record è una proposta e usa codici in campi diagnostici omonimi a seconda del contratto. | `schoolbook`, `textual`, ID modelli, chiavi `opera`, `destinatari`, `indicazioni_aggiuntive`, operazioni, categorie, ruoli, hash, nomi file e rappresentazioni monetarie serializzate rimangono stabili. |

Le cinque frasi `TEXT_*` di `worker/structured_text.py` riguardano il percorso diagnostico M24 dopo il ritiro dell’export da menu. `worker/process.py`, `spikes`, `experiments`, messaggi di log, eccezioni dei validatori, formati Python/Qt e nomi delle opzioni CLI sono censiti come diagnostica o infrastruttura. L’eccezione `PDF worker transport stopped` viene sintetizzata nel normale ciclo documento da `WORKER_FAILED`. Nella derivazione, termini quali `rimosso`, `adattato`, `appearance statiche dei widget` alimentano il log tecnico. `Posizione di commento fuori pagina` in `worker/review_localization.py` segnala una geometria fuori contratto e appartiene alla diagnostica interna. I prompt di entrambi i profili, il testo di mappatura delle pagine e il prefisso del contesto editoriale sono istruzioni al modello. Il catalogo applicativo contiene i nomi visualizzati dei due profili.

## Architettura proposta

1. **Cataloghi Qt.** Usare `QCoreApplication.translate` con contesto stabile per le funzioni pure o i dizionari indicizzati da codice, e `tr` nei widget dove l’estrazione riconosce in modo affidabile classe e contesto. Mantenere i sorgenti come letterali estraibili. Valutare `QT_TRANSLATE_NOOP` solo nei punti in cui un dizionario richiede traduzione differita, previa prova del binding PySide installato. Installare i `QTranslator` dopo `QApplication`, prima di creare widget e di mostrare gli errori di bootstrap, e tenerli vivi fino alla chiusura. Caricare il catalogo Qt pertinente e poi quello dell’app. L’estensione a una lingua richiede registrare una locale supportata e fornire i cataloghi. [QCoreApplication](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QCoreApplication.html) · [QTranslator](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QTranslator.html)
2. **Inglese sorgente.** Qt restituisce la stringa sorgente quando manca una voce. Con l’inglese sorgente il fallback rimane leggibile anche con catalogo assente o danneggiato. L’italiano offre una base di traduzione da recuperare dal testo attuale. Prevedere `pdpdf_it.ts` per la traduzione completa e `pdpdf_en.ts` per le voci plurali con le forme inglesi. Usare un sorgente inglese leggibile anche se il QM manca, per esempio un conteggio con etichetta, e il catalogo italiano solo dopo aver verificato che quello inglese funzioni. Con l’italiano sorgente servirebbe un QM inglese integrale e sempre valido per garantire il fallback richiesto. `gettext` aggiungerebbe un secondo meccanismo per i widget nativi Qt. Dizionari ad hoc richiederebbero estrazione, plurali e verifica propri. Qt copre le esigenze attuali. [Localizzare applicazioni Qt](https://doc.qt.io/qt-6/localization.html)
3. **Risoluzione e persistenza.** In Automatico usare `QLocale.system().uiLanguages()` nell’ordine restituito e la prima lingua disponibile, riconducendo per esempio `it-CH` a `it`. Usare `en` quando la lista è vuota o non contiene lingue supportate, o quando il catalogo italiano non si carica. Le scelte manuali hanno precedenza. Propongo un sottomenu **Lingua** con tre radio e un solo valore persistente `auto`, `it` o `en`, in un INI con percorso utente esplicito, per esempio `%LOCALAPPDATA%/fuPDF/settings.ini` via `QSettings`. Registro e archivio esistente non sono necessari per la preferenza. Rileggere all’avvio, gestire valore sconosciuto o file illeggibile come scelta automatica e mostrare un errore breve in caso di mancata scrittura. Usare una `QLocale` esplicita per presentazione, conservando la variante regionale riconosciuta in Automatico e usando `it_IT` o `en_US` per la scelta manuale e `en_US` per il fallback inglese. Evitare effetti globali su validazione, parsing e formattazione macchina. [QLocale](https://doc.qt.io/qt-6/qlocale.html#uiLanguages) · [QSettings](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QSettings.html)
4. **Applicazione al prossimo avvio.** Mostrare nella lingua corrente che la scelta vale dal prossimo avvio. Lasciare che l’utente chiuda l’app con il flusso ordinario, comprese conferme per PDF modificati, salvataggio e revisioni attive. Nessun riavvio automatico o ripristino nuovo delle schede. Il cambio in diretta è possibile via `LanguageChange`, ma richiederebbe riapplicare tutte le proprietà dei widget, i menu, i dialoghi persistenti per documento, i modelli della sidebar, gli stati in memoria e il disegno su canvas. Il riavvio normale lascia invariati i flussi di salvataggio e riduce i casi di UI mista. [QCoreApplication e LanguageChange](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QCoreApplication.html)
5. **Messaggi dinamici.** Tradurre frasi complete con `%n` e `n` passato a Qt per conteggi di pagine, file, batch, proposte e tentativi con costo ignoto. Definire un’unica convenzione documentata per gli altri argomenti, per esempio placeholder Python nominati sostituiti dopo il lookup e verificati in CI. Usare locale esplicita per numeri, date e percentuali a schermo. Per i costi conservare la precisione del `Decimal`, l’indicazione USD, la differenza tra stima prudenziale e consumo API e l’informazione sul costo ignoto. Mantenere le basi degli indici, la sintassi dei campi pagina, i dati JSON e le date UTC dei manifest. Trattare contesto, percorsi e nomi come valori, anche se contengono markup o caratteri di formattazione. Verificare plurali con 0, 1, 2 e conteggi elevati, separatori decimali, etichette multilinea e acceleratori senza conflitti.
6. **Confine worker/UI.** Tradurre nel punto di presentazione. Riutilizzare codice e operazione per distinguere cause come `PROTOCOL_ERROR` in apertura, ricerca e selezione. Dove un codice copre ragioni diverse che vanno mostrate, come `DERIVE_UNSUPPORTED`, proporre una ragione stabile e argomenti tipizzati e limitati sul solo IPC interno, con fallback per diagnostiche vecchie o sconosciute. [A-02](ARCHITECTURE.md#a-02--explicit-ipc-protocol) rimane vincolante. Il dettaglio tecnico resta disponibile ai log secondo le regole privacy. La GUI usa i percorsi di recovery già strutturati dove presenti e conserva i messaggi utili per recuperare il file. Nessun `QTranslator` nei worker e nessuna modifica ai contratti persistenti.
7. **Dialoghi del sistema.** Propongo di conservare i selettori Windows e documentare che i loro controlli interni e quelli di Explorer seguono il sistema. Se l’accettazione richiede che anche i controlli dei quattro selettori seguano la scelta manuale, adottare l’opzione `DontUseNativeDialog` per quei soli dialoghi e verificare accessibilità, selezione multipla, percorsi di rete e proprietà di salvataggio. Installare `qtbase_it` per la UI standard di Qt e verificare sia Windows italiano con pdpdf inglese sia l’inverso. [QFileDialog](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QFileDialog.html) · [Cataloghi dei moduli Qt](https://doc.qt.io/qt-6/localization.html#use-qt-module-translations)

## Contratti linguistici della revisione IA

| Lingua | Origine proposta | Portata |
| --- | --- | --- |
| Interfaccia | Preferenza applicativa risolta all’avvio | Widget, report presentati e avvisi. Nessun effetto su target, operazioni o contenuto dei PDF. |
| Documento | Lingua del passaggio esaminato, dedotta dal materiale e orientabile con il contesto editoriale già disponibile | Correggere il testo nella sua lingua e rispettarne il registro. In un PDF misto usare la lingua del bersaglio locale, anche nello stesso paragrafo. Citazioni, codice e nomi possono seguire un’altra lingua. Nessun rilevatore obbligatorio e nessuna traduzione preventiva del documento. |
| Motivazioni e commenti | Campo della finestra di revisione con **Come l’interfaccia**, **Italiano**, **English**. Usare come default la lingua effettiva di pdpdf anche in fallback. | Solo `reason` e il testo editoriale del commento contenuto in `reason`. Risolvere prima dell’avvio esplicito del job, congelare per retry e ripresa, lasciare agli archivi e ai commenti già scritti la loro forma originale. |

### Richieste e risposte per profilo

| Profilo | Richiesta attuale e assunzioni | Risposta e localizzazione |
| --- | --- | --- |
| `schoolbook`, multimodale scolastica | `prompt.txt` dice esplicitamente «libri scolastici italiani» e prescrive motivazioni in italiano. `review_jobs.py` legge le istruzioni e costruisce la mappa estratto → indice fisico originale con `target` e `context`. `responses.py` aggiunge il contesto JSON facoltativo e il PDF `pages.pdf` in `input_file`. Il trasporto invia alla Responses API solo nel flusso esplicito. | `corrections.py` definisce un envelope `corrections`, schema strict, `page_index` fisico a base zero, `operation`, campi letterali `original_text`, `context_before`, `context_after`, `replacement_text`, `insert_anchor` (`text`, `side`), `reason` e `category`. Intervallo e ruoli limitano le correzioni alle pagine target. `reason` serve anche per `comment`, compreso il commento di pagina quando il riferimento puntuale manca. |
| `textual`, testuale | `textual_prompt.txt` è scritto in italiano e richiede una motivazione breve, senza imporne esplicitamente la lingua. `textual_provider.py` e `review_contract/textual.py` costruiscono le istruzioni, il contesto opzionale e i batch JSON UTF-8 di blocchi e note. La funzione di stima misura anche gli overhead delle istruzioni e del contesto. | Envelope `proposals`, schema del provider con `strict: false`, validazione locale per envelope, limiti e singola proposta. `id`, `action` e `reason` richiesti. `original`, `replacement`, `before`, `after` dipendono dall’azione. Gli ID sono del batch inviato. Pagina, offset e quads si calcolano localmente. `comment` usa il contenuto di `reason`. |

Entrambi inviano UTF-8 e mantengono `store: false` nella richiesta corrente. In una fase successiva aggiungere istruzioni linguistiche coerenti nel livello `instructions`, con valori scelti da una lista controllata, risolvendo i due vincoli espliciti del multimodale con approvazione editoriale. Il meccanismo deve essere identico per una motivazione in italiano su passaggio inglese e viceversa. Separare a livello di istruzioni il contratto di `reason` dalla lingua del testo bersaglio e da quella del testo da inserire o sostituire. `original`, contesti e ancore vanno copiati letteralmente. `replacement` deve essere la correzione del passaggio e preservare la punteggiatura e gli spazi richiesti. Mantenere la priorità e i limiti già approvati del contesto editoriale, vincolando la scelta lingua delle motivazioni anche in presenza di indicazioni aggiuntive contraddittorie. Il PDF e i batch restano materiale editoriale. Calcolare stime, hash del prompt effettivo e limiti sul payload effettivamente composto, anche al retry. Il cambio lingua aggiunge solo l’istruzione richiesta al modello nel contenuto già autorizzato per quel job. Non occorre trasmettere il locale di sistema.

Rimangono i criteri scolastici e testuali già approvati, compresi lo stile dell’autore, l’intervento minimo e, nel multimodale, la funzione didattica, gli errori intenzionali e le verifiche di concetti, consegne ed esempi. La lingua delle istruzioni al modello rimane indipendente dai TS Qt. M39.1 lascia i due file prompt nella loro forma attuale. [Prompt multimodale](src/pdf_annotator/services/review_contract/prompt.txt) · [Prompt testuale](src/pdf_annotator/services/review_contract/textual_prompt.txt)

### Limiti deterministici e corpus da qualificare

| Tratto | Evidenza e implicazioni |
| --- | --- |
| Match multimodale | `worker/review_localization_text.py` usa testo nativo, caratteri e quad, confronto esatto e normalizzazione NFC, apostrofi tipografici, legature selezionate, whitespace e de-sillabazione reversibile. La precedenza dell’esatto, i confini di parola `isalnum` e il contesto unico separano occorrenze ripetute. `review_code_wrap.py` ha una regola stretta per invocazioni spezzate. Testo nativo mancante, ordine diverso o direzioni non supportate causano rifiuti. `review_localization.py` ammette fallback di pagina per `comment` e rifiuta inserimenti in linee con classi bidi non supportate. `review_application.py` lega la prova allo snapshot e riconferma sul live prima dei comandi comuni. Un commento di pagina valido non misura la precisione del match. |
| Estrazione testuale e note | `worker/textual_review.py`, `selective_note_evidence.py`, `domain/note_detection.py`, `note_links.py` e `note_content.py` preparano il testo e le evidenze di corpo, note e riferimenti. Titoli di sezione, rimandi e veto legale/data/matematica riconoscono insiemi limitati come `capitolo`, `chapter`, `bibliografia`, `references`, `nel`, `since` e mesi italiani. Le etichette alfabetiche di note sono ristrette, anche dove Python tratta `\d` come Unicode. Font, dimensioni, apici, separatori, corsie e provenienza sono indizi geometrici riusabili. Le parole riconosciute sono euristiche già miste italiano/inglese, senza completezza per nessuna delle due lingue. |
| Ordinamento, segmentazione, Unicode | `editorial_layout.py` e `editorial_classification.py` usano segnali come `figura`/`figure`, `tabella`/`table`, `tavola`, punteggiatura, maiuscole/minuscole, folio, spazi e tipografia. `editorial_text.py` lega unioni e de-sillabazione alla provenienza e usa attestazioni nel corpus per il trattino ordinario. La punteggiatura, le convenzioni delle note e le soglie basate su spazi possono comportarsi diversamente in documenti senza separazione tra parole, con alfabeti privi di maiuscole o con impaginati verticali. M27 recupera Unicode solo con evidenza di glifo verificata (`worker/unicode_*.py`, `domain/editorial_unicode.py`). Mancata mappatura font, U+FFFD, sintetici e ambiguo restano casi di rifiuto. La normalizzazione NFKC + `casefold()` della ricerca UI è un contratto separato. |
| Match testuale e applicazione | `domain/editorial_localization.py` risolve nel batch esatto per identificativo, tentativo letterale e fallback canonico NFC con mappa delle posizioni. Il ledger riporta la proposta a intervalli nativi, quads o caret verificati. `worker/textual_review.py` controlla bind, limiti, conflitti, duplicati e richiesta comune. Delimitazioni, geometria e direzioni incerte restano fuori dall’applicazione automatica. `editorial_adapter.py` ha inoltre `dir="ltr"` nella serializzazione rich text già in uso. Qualificare le scritture RTL separatamente prima di dichiarare compatibilità. |

La disponibilità di una lingua nel selettore delle motivazioni riguarda la generazione di prosa. Per la revisione del documento, qualificare inizialmente italiano, inglese e passaggi misti italiano/inglese su entrambi i profili. Includere un passaggio latino ulteriore e casi RTL, CJK, testo verticale e PDF senza testo accessibile come prove di comportamento conservativo. Nessuna promozione di una lingua o sistema di scrittura sulla sola base della qualità apparente della risposta del modello. Per un eventuale annuncio di una nuova lingua documentale, servono fixture con esito atteso di estrazione, corrispondenza nativa e applicazione. Eventuali modifiche alle euristiche devono essere piccole, basate sui fallimenti osservati e autorizzate separatamente. La lingua UI non può selezionare un dizionario di note per il PDF.

### Autori, manifest e compatibilità

- Entrambi i profili usano `NOTE_AUTHOR = "Revisione IA"` per le correzioni editoriali. Le note `/Text` scrivono lo stesso autore e `subject="Nota di revisione"`. Questi due testi sono visibili anche in Acrobat, come metadati del PDF. Propongo di mantenere valori stabili in v0.21.0 e localizzare la presentazione nell’app dove la provenienza è verificabile. Il valore nativo o un nome scritto dall’utente deve restare leggibile e accessibile. Un eventuale autore di marca comune per le nuove annotazioni richiede una decisione a parte. `Note` è il nome tecnico dell’icona. Conservare gli oggetti PDF esistenti, i subject editoriali nativi `Strikethrough Text` e `Inserted Text`, l’autore manuale e la relazione delle risposte. [Writer note](src/pdf_annotator/worker/sticky_note_adapter.py) · [Writer editoriale](src/pdf_annotator/worker/editorial_adapter.py) · [Autore Windows](src/pdf_annotator/app/windows_author.py)
- Il root resta `%LOCALAPPDATA%/fuPDF/review-jobs`. Il multimodale usa `manifest.json` v1 con configurazione, snapshot, pagine e prompt SHA-256, più `batches/`, `results/`, `attempts/`, `report.json`, `corrections.json` e `application_report.json` con registri di applicazione. Il testuale scrive `textual_report.json` con bind, batch, costi e risultati, e `textual_proposals.json` v1 soltanto se l’archiviazione delle proposte è attivata. Il punto di ingresso «Apri archivio» apre oggi la cartella, mentre il monitor presenta i report della scheda e il multimodale usa il manifest e registri per recupero/ripresa entro il flusso previsto. Nessuna nuova funzione di importazione degli archivi. [Store](src/pdf_annotator/services/review_store.py) · [Report testuale](src/pdf_annotator/services/textual_review.py) · [Archivio proposte](src/pdf_annotator/services/textual_proposal_archive.py)
- La soluzione minima congela la lingua delle motivazioni nel job, usa gli hash già previsti dove disponibili e conserva integralmente i dati già scritti. Metadata lingua nel JSON sono facoltativi per il progetto e qui non necessari. Se richiesti in seguito, proporre solo un campo opzionale con tag BCP 47 e lettura tollerante verificata per ciascun formato. L’assenza del campo significa «lingua non registrata» e non dà luogo a traduzione, riscrittura o inferenza sugli archivi anteriori. Confrontare archivi M38.3 e nuovi artefatti con e senza conservazione delle proposte. Tenere invariati `fuPDF` per i percorsi in uso, il target del Gestore credenziali Windows, il namespace del package e i contratti nativi.

## Packaging, strumenti e documentazione pubblica

- **Ambiente verificato.** `.venv/Scripts/python.exe` restituisce `3.14.10`. `pyside6-lupdate.exe` e `pyside6-lrelease.exe` nella `.venv` restituiscono `6.11.2`; `pyside6-linguist.exe` è presente. L’aiuto conferma `-locations`, `-pluralonly`, le opzioni sulle euristiche e `-fail-on-unfinished`. `.venv/Lib/site-packages/PySide6/translations` contiene `qtbase_it.qm` (161.166 byte) e `qtbase_en.qm` (33 byte, coerente con sorgenti Qt inglesi). L’inventario della candidata storica `dist/windows/v0.20.2-rc/BUNDLE-INVENTORY.txt` elenca ambedue sotto `_internal/PySide6/translations`. Questa è evidenza di inclusione, da integrare con prova di caricamento nella candidata multilingue. [Strumenti PySide 6.11](https://doc.qt.io/qtforpython-6.11/tools/index.html) · [Qt lupdate](https://doc.qt.io/qt-6/linguist-lupdate.html)
- **Catena deterministica proposta.** Fissare una lista esplicita ordinata di sorgenti Python di produzione e invocare Linguist dalla `.venv` pin-nata. Committare i TS UTF-8 con politica unica sulle posizioni, preferibilmente `-locations none` per evitare churn da linee, mantenendo contesti e note traduttore. Definire lingua sorgente e target al primo aggiornamento, gestire deliberatamente voci obsolete e verificare l’estrazione effettiva dei pattern Python scelti. Rigenerare su copia in CI e confrontare il risultato. Compilare i QM con `pyside6-lrelease -fail-on-unfinished` nella fase di build. Controllare numerus, forme attese, placeholder e anchor HTML, oltre a voci mancanti o effettivamente vuote. Evitare `-removeidentical` come regola generale perché una forma uguale alla sorgente può essere legittima. Eseguire due generazioni con gli stessi input per verificare la ripetibilità dei TS e dei QM prima di richiedere uguaglianza binaria.
- **Bundle e wheel.** Aggiungere i QM applicativi generati ai dati del package in `pyproject.toml` e ai `datas` di `packaging/windows/pdpdf.spec`. Decidere in `build.ps1` o `prepare.py` dove creare e validare gli artefatti prima del bundle, con errore chiaro su catalogo mancante. Per Qt usare `QLibraryInfo.TranslationsPath` o un percorso dichiarato coerente con il bundle, con `qtbase_it` dal Qt pin-nato e l’inglese base di Qt. Il metacatalogo `qt_it` può dipendere da più cataloghi dei widget necessari. Il bundle deve includere le risorse applicative nel set verificato, con verifiche di presenza, hash e avvio senza cartella sorgente/Python installato, senza connessione e per Console e Windowed in base agli artefatti distribuiti. Includere sorgenti TS e istruzioni nella distribuzione sorgente e verificare notice/licenze dei cataloghi Qt effettivamente redistribuiti. [Spec Windows](packaging/windows/pdpdf.spec) · [Guida Windows](packaging/windows/WINDOWS-PORTABLE.md)
- **Testi pubblici.** Proporre due versioni con rimandi reciproci del README, guida rapida e istruzioni Windows, stessa versione/copertura/URL. Rendere bilingue la privacy con lo stesso significato per consenso, dati inviati nei due profili, preferenza locale, costo, risultati e archivi. Documentare la differenza tra lingua della GUI, lingua del documento e motivazioni. Aggiornare in entrambe le lingue l’effetto al prossimo avvio e il comportamento dei dialoghi nativi. Tenere guide per traduttori e sviluppatori in `CONTRIBUTING.md`, e istruzioni di distribuzione/compilazione in `packaging/windows/WINDOWS-PORTABLE.md` e `SOURCE-OFFER.md`. Usare le note v0.21.0 per limitazioni linguistiche verificate, senza alterare tag, asset o documenti storici. [README](README.md) · [Privacy](PRIVACY.md) · [Distribuzione sorgenti](packaging/windows/SOURCE-OFFER.md)

## Piano proposto per v0.21.0

| Fase da autorizzare | Intervento e file | Dipendenze, rischio e criterio di uscita |
| --- | --- | --- |
| **M39.2 — Avvio, lingua e toolchain** | `main.py`, un piccolo modulo UI per risoluzione e caricamento, `app/main_window.py` per il sottomenu, TS iniziali e comandi di estrazione. | Approvare inglese sorgente, scelta al prossimo avvio e percorso preferenze. Prova di estrazione reale dei contesti PySide e plurali inglesi/italiani, riapertura con `auto`, `it`, `en`, lingua sconosciuta, catalogo assente e preferenza non salvabile. **AT-I18N-01/02**. |
| **M39.3 — GUI, errori e accessibilità** | `app`, `viewer`, mappature per `util/errors.py` e `domain/errors.py`, esiti save/derivazione, UI review, eventuali ragioni stabili IPC. Recuperare testi italiani esistenti nei TS. | Dipende da M39.2. Approvare confine dei selettori Windows e resa delle ragioni dettagliate senza introdurre nuove dipendenze. Rischi maggiori in etichette generate, errori rari, plurali, date, misure e troncamenti. Nessuna modifica delle mutazioni né della grammatica dei campi pagina. **AT-I18N-03/04/05**. |
| **M39.4 — Contratto lingua delle motivazioni** | `app/review_dialog.py`, `review_controller.py`, `services/review_jobs.py`, `textual_provider.py`, `review_contract/{responses,textual}.py` e i due prompt con revisione editoriale delimitata. Nessun intervento sulle euristiche prima dei test di qualificazione. | Dipende dalla risoluzione di M39.2 e dalla UI M39.3. Approvare priorità della scelta lingua e autore stabile. Ispezionare richieste con trasporto finto, verificando budget, retry, lingua delle motivazioni e clausole editoriali invariate nel significato. **AT-I18N-06/07/08**. |
| **M39.5 — Qualificazione, documentazione e candidata** | Toolchain Windows, verifiche dei cataloghi e delle licenze, README, privacy, istruzioni di distribuzione e note della candidata v0.21.0. | Dipende dalle fasi precedenti. Corpus locale con esiti esatti, test manuali supportati da Windows, verifica dei due profili e degli archivi precedenti. L’eventuale pubblicazione è un’azione successiva. **AT-I18N-09/10**, `AT-M38-05` e gate PDF pertinenti. |

### Casi di accettazione proposti

| ID | Esito atteso |
| --- | --- |
| AT-I18N-01 | Matrice `it-IT`, `it-CH`, `en-GB`, lingua non supportata, elenco con secondaria supportata e preferenza invalida. Manuale prevale e inglese funziona anche senza QM italiano. Verificare la lingua risolta col bootstrap e senza rete. |
| AT-I18N-02 | Selezionare la lingua con due PDF aperti, uno sporco, ricerca e revisione attive. Osservare schede, richieste e storico fino alla chiusura normale. Annullare la chiusura, salvare e riaprire dopo uscita volontaria. La scelta si vede solo al nuovo avvio. |
| AT-I18N-03 | Verificare entrambe le lingue su avvio, menu, sette strumenti, sidebar, note, ricerca progressiva o zero, PDF multipli, apertura, salvataggio, derivazione, consenso e riepiloghi review. Verificare `0/1/2`, costi ignoti, importi piccoli in USD, date e Unicode. Nessun placeholder esposto o tag alterato. |
| AT-I18N-04 | Iniettare errori noti e sconosciuti di apertura, worker, ricerca, annotazione, save, derivazione, credenziali e revisione. Testare recupero con nomi percorsi Unicode e motivi distinti sotto lo stesso codice. Il messaggio visibile è comprensibile, con codice conservato e contenuti protetti. |
| AT-I18N-05 | Windows italiano con pdpdf inglese e viceversa. Verificare testo standard Qt, confine dei dialoghi di sistema, nomi accessibili con Narrator o equivalente, tab order, scorciatoie e dimensioni con DPI 100%, 125%, 150% e finestre ridotte. |
| AT-I18N-06 | Per ciascun profilo simulare le combinazioni UI IT/EN × passaggio IT/EN/misto × motivazioni default/IT/EN. Verificare body UTF-8, istruzioni effettive, input consentiti, schema, campi originali, retry con lingua congelata, limiti, hash e parità dei criteri editoriali. Nessun invio al semplice cambio di lingua. |
| AT-I18N-07 | Corpus con golden target e risposte simulate, testo ripetuto e multicolonna, note, parole a fine riga, legature, accenti NFC/NFD, interruzioni di codice, pagine ruotate, contesto adiacente e testo misto. Misurare copertura e rifiuti per lingua, operazione e profilo. Pass se zero applicazioni al bersaglio sbagliato, esiti attesi per fixture supportate, rifiuto sicuro o commento di pagina solo dove previsto. Qualificare separatamente che il modello rispetti la lingua di `reason` con campioni approvati e un eventuale test provider esplicitamente autorizzato. |
| AT-I18N-08 | Aprire artefatti M38.3 e generare nuovi report e PDF con output italiano/inglese simulato. Verificare schema, nomi, autore e oggetti, testo esatto, leggibilità delle motivazioni, selezione delle proposte, contatori, rifiuti e opt-in archivio. Save/reopen e Save As con A-06. Superare i manuali Acrobat e InDesign pertinenti se cambia la scrittura PDF o si dichiara interoperabilità per nuovi casi. |
| AT-I18N-09 | CI rileva catalogo divergente, voce incompleta, forma plurale o placeholder mancante e markup alterato. QM dell’app e Qt inclusi, risolti e verificati in avvio offline da directory distinta su Windows pulito. Controllare anche la CLI distribuita e il ruolo dell’help del runtime. |
| AT-I18N-10 | Documentazione italiana e inglese revisionata in parallelo e corrispondente a funzioni, privacy, costo, procedura build, stato della candidata e limiti linguistici effettivi. Verificare i percorsi e collegamenti relativi e l’inventario degli artefatti Windows. |

Riutilizzare i test `test_review_dialog`, `test_review_jobs`, `test_review_application`, `test_textual_review_provider`, `test_textual_review_application`, `test_editorial_localization`, `test_review_extract_privacy`, `test_review_model_cost`, `test_derivation_ui`, `test_document_lifecycle`, `test_save_m15_ui` e `test_windows_source_archives`. Verificare le asserzioni di testo nell’esplicita locale sotto test, comprese `Completata` e `Chiudi`, mantenendo le asserzioni di comportamento. I test su salvataggio nativo e round trip Adobe conservano i loro criteri distinti. [Collaudi esistenti](ACCEPTANCE_TESTS.md)

**Una traduzione è completa** quando tutte le voci attive del perimetro applicativo sono presenti, revisionate da chi conosce la terminologia PDF/editoriale e prive di fallback accidentali. Tutte le forme plurali, i placeholder, i controlli accessibili, la formattazione applicativa e i testi di consenso funzionano in contesto. Si verificano aggiornamento ripetibile, bundle offline, controlli manuali per UI/Windows e coerenza con la documentazione pubblica. Il supporto di una lingua per documenti e quello per motivazioni sono attestazioni distinte. Dati del PDF, sigle, nomi propri e stringhe fornite dal sistema sono eccezioni intenzionali e documentate.

## Esito M39.1

| Verifica | Esito |
| --- | --- |
| Inventario statico e tracciamento di UI, errori, richieste e archivi | **Eseguito.** Appendice e proposta sopra. La resa Qt/Windows e la qualità della revisione multilingue richiedono i collaudi successivi. |
| `.venv/Scripts/python.exe --version`, `pyside6-lupdate.exe -version`, `pyside6-lrelease.exe -version` e `-help` dalla `.venv` | **PASS.** Python 3.14.10 e strumenti Qt 6.11.2; cataloghi Qt verificati con `Get-ChildItem` e `rg` sull’inventario della candidata storica. |
| `git diff --check` e `git diff --cached --exit-code` | **PASS.** Diff senza errori di whitespace e indice vuoto. Controllo Python in sola lettura di occorrenze, collegamenti locali e whitespace dei report, valore `0.20.2` in TOML e assenza di diff funzionali, nei prompt e nelle risorse. |
| Suite completa, build, API di revisione, automazione desktop, push e release | **NOT RUN.** Fase di audit. |
| `AT-M38-05`, `AT-I18N-01..10`, gate manuali Acrobat/InDesign | **NOT RUN.** Identificati per l’implementazione e la qualificazione successive. |

## Appendice A — Occorrenze nei sorgenti

Le parentesi graffe rappresentano argomenti dei modelli, `↵` indica un a capo. Le righe si riferiscono alla baseline auditata e raggruppano le ripetizioni per file. Le sigle e i simboli visibili entrano nel censimento come elementi da verificare. I valori-colore in minuscolo vengono oggi capitalizzati nell’azione o nel tooltip e sono elencati dalla loro origine tecnico-dati.

### Riga di comando distribuita

**[main.py](src/pdf_annotator/main.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 51 | `Probe bootstrap/shutdown, then exit` |
| 52 | `Local PDF files to open` |
| 55 | `--smoke does not accept PDF paths` |
| 81 | `--smoke is a source-only historical probe` |
| 1 | `Desktop PDF annotator.` |

### Menu, finestra, ricerca e stato

**[app/main_window.py](src/pdf_annotator/app/main_window.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 128 | `Apri…` |
| 132 | `File` |
| 134 | `Salva` |
| 137 | `Salva con nome…` |
| 141 | `Dividi ed estrai pagine…` |
| 145 | `Revisione con IA…` |
| 148 | `Modifica` |
| 149 | `Annulla` |
| 152 | `Ripeti` |
| 159, 209 | `Trova` |
| 163 | `Visualizza` |
| 213 | `Trova nel documento` |
| 219, 693 | `0 / 0` |
| 221 | `Precedente` |
| 224 | `Successivo` |
| 227 | `Chiudi` |
| 231, 397 | `Riduci zoom` |
| 233, 407 | `Aumenta zoom` |
| 240 | `Layout pagine` |
| 243 | `Singola` |
| 243 | `Doppia` |
| 244 | `Doppia con copertina` |
| 396 | `−` (simbolo dello zoom) |
| 399 | `100%` |
| 406 | `+` (simbolo dello zoom) |
| 698 | `{known}+` |
| 699 | `{current} / {total}` |
| 814 | `{view.session.ui.zoom}` |
| 814 | `—` |
| 1297 | ` *` (indicatore modifiche nella scheda) |
| 1407 | `{widget.session.page_count} pagine` |

**[app/ui_chrome.py](src/pdf_annotator/app/ui_chrome.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 63 | `Chiudi scheda` |

**[app/welcome_panel.py](src/pdf_annotator/app/welcome_panel.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 48 | `Apri un PDF` |
| 56 | `Trascina un documento in questa finestra` |
| 61 | `Apri PDF…` |
| 73 | `{APPLICATION_NAME} · v{application_version()}` |

**[app/window_chrome.py](src/pdf_annotator/app/window_chrome.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 62 | `Riduci a icona` |
| 63, 111 | `Ingrandisci` |
| 64 | `Chiudi` |
| 111 | `Ripristina` |

**[viewer/search.py](src/pdf_annotator/viewer/search.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 124 | `Risposta di ricerca non valida.` |

**[viewer/text_selection.py](src/pdf_annotator/viewer/text_selection.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 401, 491 | `Risposta testuale non valida.` |

**[viewer/pdf_view.py](src/pdf_annotator/viewer/pdf_view.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 2225 | `Impossibile visualizzare la pagina {index + 1}.` |
| 2226 | `Pagina {index + 1}` |

### Strumenti, proprietà e lettura annotazioni

**[app/main_window.py](src/pdf_annotator/app/main_window.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 254, 433, 930 | `Penna` |
| 258, 993 | `Colore penna` |
| 273, 455 | `Colore` |
| 274, 334, 461 | `Testo` |
| 277, 438 | `Callout` |
| 280, 569, 570 | `Elimina testo` |
| 283 | `Inserisci testo` |
| 286, 578, 579 | `Sostituisci testo` |
| 290 | `Riempimento riquadro testo` |
| 301, 457 | `Riemp.` |
| 303 | `Bordo riquadro testo` |
| 314, 459, 997 | `Bordo` |
| 316 | `Colore testo riquadro` |
| 336 | `Font riquadro testo` |
| 349, 463 | `Font` |
| 351 | `Dimensione testo riquadro in punti` |
| 353, 470 | ` pt` |
| 355, 495, 1002 | `Grassetto` |
| 358, 497, 1004 | `Corsivo` |
| 369, 535 | `Evidenzia` |
| 435 | `Riquadro testo` |
| 480, 481 | `Riduci dimensione testo` |
| 490, 491 | `Aumenta dimensione testo` |
| 563 | `Evidenzia; freccia per scegliere il colore` |
| 916 | `Evidenzia — colore personalizzato` |
| 916 | `Evidenzia — scegli colore dalla freccia` |
| 924 | `Formato testo` |
| 933 | `Nuovo testo` |
| 995 | `Riempimento` |
| 999 | `Colore testo` |
| 1001 | `B` |
| 1003 | `I` |
| 1006 | `Famiglia carattere` |
| 1036 | `Proprietà oggetto` |

**[app/annotation_sidebar.py](src/pdf_annotator/app/annotation_sidebar.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 19 | `Penna` |
| 19 | `Linea` |
| 19 | `Evidenziazione` |
| 19 | `Riquadro testo` |
| 20 | `Callout` |
| 20 | `Elimina testo` |
| 20 | `Inserisci testo` |
| 21 | `Sostituisci testo` |
| 21 | `Nota` |
| 21 | `Sottolineatura` |
| 22 | `Sottolineatura ondulata` |
| 22 | `Barrato` |
| 25 | `Nessuna` |
| 25 | `Quadrato` |
| 25 | `Cerchio` |
| 25 | `Rombo` |
| 25 | `Freccia aperta` |
| 26 | `Freccia chiusa` |
| 26 | `Barra` |
| 26 | `Freccia aperta inversa` |
| 27 | `Freccia chiusa inversa` |
| 27 | `Tratto obliquo` |
| 35 | `Estremi (pt): ({a.x}, {a.y}) → ({b.x}, {b.y})` |
| 38 | `grigio` |
| 38 | `RGB` (sigla tecnica resa nel gruppo colore) |
| 38 | `CMYK` (sigla tecnica resa nel gruppo colore) |
| 38 | `nativo` |
| 39 | `Colore ({space}): ` |
| 39 | `{value}` |
| 42 | `Spessore: {width} pt` |
| 45 | `Terminazioni: ` |
| 49 | `Creato: ` |
| 51 | `Modificato: ` |
| 56 | `riferimento mancante` |
| 56 | `riferimento non valido` |
| 57 | `riferimento ciclico` |
| 57 | `riferimento a un'altra pagina` |
| 58 | `relazione non supportata` |
| 59 | `annotazione principale non leggibile` |
| 60 | `annotazione principale non risolvibile` |
| 214 | `Annotazioni` |
| 344 | `Vai all’annotazione` |
| 350, 351 | `Comprimi annotazione` |
| 409 | `Impossibile caricare il contenuto dell'annotazione.` |
| 412, 413 | `Caricamento contenuto…` |
| 413 | `Risposta non disponibile.` |
| 417 | `Contenuto editoriale` |
| 418 | `Contenuto annotazione` |
| 419 | `↵↵Motivazioni / risposte` |
| 422 | `Autore non indicato` |
| 423 | `↵↵{number}. {author}↵{contents(reply_id)}` |
| 425 | `↵↵Risposta non associata: ` |
| 425 | `riferimento non risolvibile` |
| 430 | `↵Oggetto: ` |
| 486 | `Annotazione` |
| 487 | `{label} · p. {summary.page_index + 1}` |
| 492 | `Espandi per leggere il contenuto completo` |

**[viewer/pdf_view.py](src/pdf_annotator/viewer/pdf_view.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 1835 | `Inserisci testo` |
| 1873 | `Testo correzione editoriale` |
| 2691 | `Il contenuto del testo non è valido.` |
| 2695 | `Il testo non entra nello spazio disponibile della pagina.` |
| 2711 | `Il riquadro non è più disponibile.` |
| 2793 | `Annotazione esterna non eliminabile in sicurezza.` |
| 3143 | `N` (glifo sostitutivo della nota) |
| 3146 | `Annotazione` |

**[viewer/sticky_notes.py](src/pdf_annotator/viewer/sticky_notes.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 87 | `Nota` |
| 92 | `Chiudi nota` |
| 103 | `Contenuto della nota` |
| 106 | `Nota senza contenuto.` |
| 119 | `Caricamento contenuto…` |
| 184 | `Impossibile caricare il contenuto della nota.` |

**[domain/styles.py](src/pdf_annotator/domain/styles.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 28 | `Giallo` |
| 29 | `Verde` |
| 30 | `Azzurro` |
| 31 | `Rosa` |
| 32 | `Viola` |
| 36 | `black` |
| 37 | `red` |
| 38 | `orange` |
| 39 | `gold` |
| 40 | `green` |
| 41 | `blue` |
| 42 | `purple` |
| 43 | `gray` |
| 111 | `transparent` |
| 112 | `white` |
| 113 | `pale-yellow` |
| 114 | `pale-pink` |
| 115 | `pale-green` |
| 116 | `pale-blue` |

### Apertura, salvataggio, chiusura e avvio

**[app/main_window.py](src/pdf_annotator/app/main_window.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 1107 | `Apri PDF` |
| 1111, 1167 | `PDF (*.pdf)` |
| 1167 | `Salva PDF con nome` |
| 1199 | `Sovrascrivi PDF` |
| 1199 | `Sostituire il file esistente?↵{path}` |
| 1214 | `PDF salvato.` |
| 1265 | `Le dimensioni del documento superano i limiti del viewer.` |
| 1439, 1512 | `Attendi la fine del salvataggio prima di chiudere.` |
| 1467 | `Modifiche non salvate` |
| 1468 | `Salvare le modifiche a {Path(session.canonical_path).name}?` |

**[app/message_dialog.py](src/pdf_annotator/app/message_dialog.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 7 | `Salva` |
| 8 | `Non salvare` |
| 9 | `Annulla` |
| 10 | `Sì` |
| 11 | `Chiudi` |

**[app/branding.py](src/pdf_annotator/app/branding.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 32 | `L'icona dell'applicazione non è disponibile.` |

**[app/canonical_fonts.py](src/pdf_annotator/app/canonical_fonts.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 26 | `I font editoriali integrati non sono disponibili.` |
| 30 | `Qt non ha risolto il font editoriale richiesto.` |

**[app/document_manager.py](src/pdf_annotator/app/document_manager.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 160, 195 | `Attendi la fine del salvataggio prima di chiudere.` |
| 163, 192 | `Attendi la conclusione dell’operazione sulle pagine.` |
| 217 | `Il file è una destinazione riservata.` |

**[app/save_coordinator.py](src/pdf_annotator/app/save_coordinator.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 65 | `La destinazione è già aperta in un altro documento.` |
| 118 | `Risposta di salvataggio non valida.` |
| 135 | `Generazione di salvataggio non valida.` |
| 153 | `Revisione salvata non valida.` |

**[util/errors.py](src/pdf_annotator/util/errors.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 6 | `Il file non esiste più.` |
| 7 | `Impossibile leggere il file. Controlla i permessi.` |
| 8 | `Seleziona un file PDF valido.` |
| 9 | `PDF danneggiato o non supportato.` |
| 10 | `I PDF cifrati o protetti non sono supportati.` |
| 11 | `Il file è cambiato durante l'apertura. Riprova.` |
| 12 | `Il processo PDF si è interrotto. Chiudi e riapri il documento.` |
| 13 | `Troppe aperture in corso. Attendi e riprova.` |
| 14 | `Il documento è in chiusura. Attendi prima di riaprirlo.` |
| 15 | `Il documento ha modifiche non salvate. Chiusura sospesa.` |
| 16 | `Impossibile completare l'apertura del PDF.` |

**[worker/save_service.py](src/pdf_annotator/worker/save_service.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 163 | `Il file è cambiato o richiede conferma di sovrascrittura. Salvataggio annullato.` |
| 164 | `Salvataggio non riuscito. Le modifiche restano da salvare.` |
| 166 | ` Copia di recupero: ` |

### Divisione, estrazione e miniature

**[app/derivation_dialog.py](src/pdf_annotator/app/derivation_dialog.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 35 | `Dividi ed estrai pagine` |
| 78 | `Operazione non riuscita` |
| 85 | `Percorsi di recupero` |
| 96 | `Avanzamento operazione PDF` |
| 101, 390 | `Continua…` |
| 103, 392, 408 | `Chiudi` |
| 126 | `Dividi PDF` |
| 127 | `Estrai pagine` |
| 149 | `Seleziona tutte` |
| 150 | `Azzera` |
| 160 | `Intervalli dei PDF risultanti` |
| 165 | `Le pagine e le annotazioni vengono conservate. Alcune informazioni accessorie del documento, come metadati, segnalibri e firme digitali, potrebbero non essere mantenute.` |
| 182 | `Nomi dei file di destinazione` |
| 193 | `Indica dopo quali pagine vuoi dividere il documento.` |
| 194 | `Seleziona le pagine da includere nel nuovo PDF.` |
| 195 | `Dividi dopo` |
| 195 | `Pagine` |
| 196 | `15, 30` |
| 196 | `1–5, 8, 12–16` |
| 272 | `{count} PDF risultanti` |
| 273 | `La divisione richiede almeno due pagine.` |
| 274 | `Seleziona almeno un punto di divisione.` |
| 276 | `PDF {i}: ` |
| 276 | `pagina {first + 1}` |
| 277 | `pagine {first + 1}–{last + 1}` |
| 281 | `1 pagina selezionata` |
| 281 | `{count} pagine selezionate` |
| 301 | `{name} · {self.session.page_count} pagine` |
| 312 | `Cartella per i PDF` |
| 317 | `Salva PDF estratto` |
| 317 | `PDF (*.pdf)` |
| 337 | `Controllo delle destinazioni…` |
| 354 | `{target.canonical_path}  (già esistente)` |
| 357 | `I file indicati come già esistenti verranno sostituiti.` |
| 358 | `Controlla i nomi dei PDF prima di crearli.` |
| 359 | `Sostituisci e crea PDF` |
| 359 | `Crea PDF` |
| 360 | `Indietro` |
| 371 | `Annulla` |
| 393 | `Nessun PDF risulta creato.` |
| 395 | `↵Percorsi di recupero` |
| 405 | `È stato creato 1 PDF.` |
| 405 | `Sono stati creati {count} PDF.` |
| 406 | `Apri cartella` |
| 410 | `File temporanei da rimuovere` |
| 422 | `Creazione e verifica dei PDF…` |
| 426 | `Impossibile aprire la cartella.` |
| 430 | `Richiesta di annullamento in corso…` |

**[app/derivation_selection.py](src/pdf_annotator/app/derivation_selection.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 23 | `Indica numeri di pagina separati da virgole.` |
| 24 | `Indica numeri o intervalli di pagine separati da virgole.` |
| 29 | `Numero di pagina non valido.` |
| 32 | `Usa pagine da 1 a {limit}.` |
| 32 | `Il PDF ha una sola pagina.` |
| 34 | `Ogni punto di divisione deve comparire una volta sola.` |

**[app/derivation_coordinator.py](src/pdf_annotator/app/derivation_coordinator.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 68, 141 | `Il PDF è cambiato. Controlla le pagine e riprova.` |
| 70 | `Attendi il completamento del controllo dei file e riprova.` |
| 100 | `La destinazione coincide con il PDF sorgente.` |
| 101 | `Una destinazione è già aperta, riservata o ripetuta.` |
| 131 | `Operazione annullata.` |
| 152 | `La selezione o l’elenco delle destinazioni è troppo grande.` |
| 169 | `Risposta PDF non valida.` |

**[app/file_resolver.py](src/pdf_annotator/app/file_resolver.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 57 | `Scegli una destinazione PDF valida e accessibile.` |

**[app/page_thumbnails.py](src/pdf_annotator/app/page_thumbnails.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 43, 185 | `Pagina {page + 1}` |
| 43 | ` · Etichetta {label}` |
| 47 | `PDF {group}. Dividi dopo questa pagina.` |
| 48 | `PDF {group}.` |
| 58 | `Miniature delle pagine` |
| 163 | `PDF {group + 1}` |
| 182 | `Miniatura non disponibile` |
| 188 | `Etichetta {label}` |
| 205 | `Dividi dopo questa pagina` |

**[worker/client.py](src/pdf_annotator/worker/client.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 286 | `Operazione annullata.` |

**[worker/document_service.py](src/pdf_annotator/worker/document_service.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 303 | `La revisione del PDF è cambiata.` |

**[worker/derived_documents.py](src/pdf_annotator/worker/derived_documents.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 113 | `La revisione del PDF sorgente è cambiata.` |
| 158 | `Operazione annullata.` |
| 207 | `Origine o destinazione cambiata, non valida o in uso.` |
| 209 | `Impossibile scrivere nella destinazione. Controlla i permessi o scegli un’altra cartella.` |
| 211 | `Pagine o destinazioni non valide.` |
| 213 | `Impossibile scrivere o validare i PDF. Controlla la destinazione e lo spazio disponibile.` |
| 225 | `Ripristino o pulizia incompleti.` |

**[worker/derived_forms.py](src/pdf_annotator/worker/derived_forms.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 61 | `Il PDF contiene un modulo /XFA. La sua rappresentazione non può essere verificata.` |
| 88 | `I flag di visibilità di un campo del modulo non sono validi.` |
| 102 | `Un campo di firma visibile non può essere trasferito senza simulare una firma nel derivato.` |
| 109 | `La rappresentazione a schermo e in stampa di un campo /Widget non può essere mantenuta.` |
| 147 | `La conversione del modulo cambierebbe l’aspetto o il contenuto della pagina.` |

**[worker/derived_structure.py](src/pdf_annotator/worker/derived_structure.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 83 | `Una firma digitale è collegata a contenuti o annotazioni da conservare.` |
| 189 | `Il PDF contiene azioni di navigazione multiple.` |
| 197 | `Il PDF contiene azioni di navigazione concatenate.` |
| 201 | `Il PDF contiene un'azione di navigazione non supportata.` |
| 204 | `Un collegamento interno è privo di destinazione.` |
| 217 | `Il PDF contiene una destinazione interna non risolta.` |
| 352 | `L’elenco delle annotazioni di una pagina non è valido.` |
| 355 | `Non è possibile attribuire un’annotazione a una sola pagina.` |
| 372 | `Un’annotazione rimanda a un commento o a un popup non valido.` |
| 381 | `La selezione separerebbe un’annotazione dalla sua correzione, motivazione o finestra associata.` |
| 538 | `Una risorsa, un’annotazione o una struttura di stampa o dei livelli rimanda a oggetti esclusi o non validi.` |
| 571 | `Il PDF generato non coincide con le pagine e le annotazioni selezionate.` |
| 585 | `Il PDF generato contiene ancora dati di una pagina esclusa.` |
| 595 | `Il PDF è cifrato o protetto.` |
| 608 | `Il PDF generato non si riapre correttamente o contiene riferimenti non validi.` |

### Revisione IA, controllo, costi e risultati

**[app/main_window.py](src/pdf_annotator/app/main_window.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 190, 1131 | `Revisione IA` |
| 191 | `Apri il monitor della revisione IA` |
| 1131 | `Revisione IA in corso…` |
| 1475 | `Revisione in corso` |
| 1476 | `Chiudere il PDF interromperà la revisione di {Path(session.canonical_path).name}. I risultati già acquisiti resteranno nell’archivio.` |

**[app/review_dialog.py](src/pdf_annotator/app/review_dialog.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 19 | `Completata` |
| 19 | `Completata parzialmente` |
| 20 | `Sospesa` |
| 20 | `Interrotta` |
| 20, 427 | `Errore` |
| 22 | `OpenAI ha rifiutato la chiave API.` |
| 23 | `Quota o credito OpenAI esaurito.` |
| 24 | `Permessi OpenAI insufficienti.` |
| 25 | `Modello OpenAI non disponibile per il progetto.` |
| 26 | `Impossibile aggiornare l’archivio locale.` |
| 27 | `Impossibile ricostruire il report dai risultati conservati.` |
| 28 | `Processo PDF non disponibile.` |
| 29 | `Impossibile rimuovere in sicurezza i dati accessori dall’estratto PDF.` |
| 30 | `Risposta del modello incompleta.` |
| 31 | `Il modello ha rifiutato la richiesta.` |
| 32 | `Il modello ha restituito un JSON non valido.` |
| 33 | `La risposta non contiene l’array di proposte richiesto.` |
| 34 | `Superato il limite di proposte del batch.` |
| 35 | `Raggiunto il limite di proposte o di dimensione della sessione.` |
| 36 | `La risposta supera il limite di dimensione.` |
| 37 | `Tempo di connessione scaduto.` |
| 38 | `Il provider non ha confermato l’esito della richiesta.` |
| 39 | `L’input e la risposta prevista superano il contesto del modello.` |
| 41 | `Fallito` |
| 41 | `Esito API incerto` |
| 42 | `Interrotto` |
| 42 | `Estratto troppo grande` |
| 42 | `Non revisionato` |
| 44 | `Preparazione del testo e generazione dei batch…` |
| 45 | `Revisione dei batch…` |
| 46 | `Localizzazione e pianificazione delle correzioni…` |
| 49 | `Le eventuali informazioni editoriali che inserisci vengono inviate al servizio IA. Le correzioni vengono inserite nel PDF come annotazioni. L’utilizzo dell’IA comporta un costo.` |
| 53 | `Vengono inviate a OpenAI le pagine selezionate, eventuali pagine adiacenti di contesto e le annotazioni presenti. I metadati accessori e i file allegati vengono rimossi dall’estratto.↵↵` |
| 58 | `Vengono inviati a OpenAI il testo estratto, i riferimenti alle pagine e le eventuali note pertinenti. Il PDF e le immagini rimangono sul computer.↵↵` |
| 60 | ` Le annotazioni sono applicate soltanto alle pagine selezionate.` |
| 63 | `Stato della chiave non disponibile.` |
| 64 | `Chiave configurata in Windows.` |
| 65 | `Chiave disponibile dalla variabile di sviluppo OPENAI_API_KEY.` |
| 66 | `Configura una chiave API per avviare la revisione.` |
| 67 | `Chiave API non disponibile.` |
| 70 | `Chiave non valida. Inserisci la chiave senza spazi interni.` |
| 71 | `Impossibile salvare la chiave in Windows.` |
| 72 | `Impossibile eliminare la chiave da Windows.` |
| 78 | `non disponibile` |
| 79 | `{value} USD` |
| 79 | ` (parziale, {unknown} con costo ignoto)` |
| 94 | `Revisione con IA` |
| 122 | `Profilo` |
| 127 | `Modello IA` |
| 129 | `Intero documento` |
| 129 | `Intervallo` |
| 130 | `Pagine` |
| 132 | `La pagina 1 è la prima pagina del PDF, a prescindere dalla numerazione stampata.` |
| 137 | `Prima pagina fisica` |
| 138 | `Ultima pagina fisica` |
| 140 | `–` |
| 144 | `Pagine fisiche` |
| 146 | `Opera` |
| 146 | `Destinatari` |
| 147 | `Indicazioni aggiuntive` |
| 153 | `Conserva le proposte nell’archivio locale` |
| 154 | `Salva il testo delle proposte di questa revisione, anche se rifiutate.` |
| 169 | `Batch senza esito` |
| 172 | `La ripetizione può comportare un nuovo addebito.` |
| 177 | `Chiave API…` |
| 189, 190 | `Nuova chiave OpenAI` |
| 193 | `Salva chiave` |
| 194 | `Elimina chiave` |
| 202 | `Apri archivio` |
| 203 | `Riprova selezionati` |
| 204 | `Riprendi applicazione` |
| 205 | `Interrompi` |
| 206 | `Avvia revisione` |
| 208 | `Chiudi` |
| 239 | `Riduci` |
| 239 | `Aumenta` |
| 244 | `{verb} {spin.accessibleName().lower()}` |
| 355 | `Impossibile aprire l’archivio locale.` |
| 378 | `Batch {batch['batch']} · {BATCH_STATES.get(status, 'Senza esito')}` |
| 379 | `{text} · {detail}` |
| 382 | `Pagina {first}` |
| 382 | `Pagine {first}–{last}` |
| 383 | `{pages} · {BATCH_STATES.get(status, 'Senza esito')}` |
| 400 | `Documento chiuso` |
| 421 | `Interruzione in corso…` |
| 422, 425 | `Preparazione…` |
| 423 | `Applicazione delle annotazioni…` |
| 425 | `Analisi in corso…` |
| 430 | `La revisione richiede attenzione.` |
| 435 | ` · Applicazione interrotta` |
| 436 | ` · Applicazione incompleta` |
| 439 | ` · Il documento o lo snapshot non è più valido per questa revisione.` |
| 442 | ` · Applicazione non avviata` |
| 444 | `La scheda non è disponibile.` |
| 450 | `Modello del job {MODEL_NAMES[entry.job.settings.model]} · Pagine richieste {progress.pages_total}↵Batch riusciti {progress.batches_completed}/{progress.batches_total} · Batch senza esito {progress.batches_failed}↵Proposte ricevute {progress.corrections}↵Stima prudenziale {_cost(progress.planned_cost_usd, 0)} · Costo da consumo API {_cost(progress.cost_usd, progress.unknown_cost_attempts)}` |
| 457, 466 | `↵Batch in attesa per limiti API {progress.rate_waiting_batches}` |
| 460 | `Modello del job {MODEL_NAMES[entry.job.settings.model]}↵Pagine analizzate {progress.pages_analyzed}/{progress.pages_total} · Batch riusciti {progress.batches_completed}/{progress.batches_total}↵Batch senza esito {progress.batches_failed} · Correzioni {progress.corrections}↵Costo stimato {_cost(progress.cost_usd, progress.unknown_cost_attempts)}` |
| 470 | `Pagine richieste {pages if pages is not None else 'non disponibili'}↵Avanzamento e costo stimato non disponibili.` |
| 477 | `Applicate {app['applied']} · Rifiutate {app['rejected']} · Non supportate {counts.get('unsupported', 0)}↵Duplicati {counts.get('duplicate', 0)} · Conflitti {counts.get('conflict', 0)} · Non tentate {counts.get('not_attempted', 0)} · Incerte {counts.get('uncertain', 0)}` |
| 483 | `Pagine non analizzate {app.get('pages_not_analyzed', '—')} · Applicate {app.get('applied', '—')} · Già applicate {app.get('already_applied', '—')}↵Scartate {app.get('discarded', '—')} · Errori {app.get('errors', '—')} · Incerte {app.get('uncertain', '—')}` |
| 492 | `Operazione sulla chiave in corso…` |
| 494 | `Impossibile accedere alle credenziali Windows.` |
| 378, 383 | `Senza esito` |
| 470 | `non disponibili` |

**[app/review_controller.py](src/pdf_annotator/app/review_controller.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 160 | `Modello o profilo di revisione non valido.` |
| 178 | `Impossibile riprendere l’applicazione in questa scheda.` |
| 273 | `La scheda non è disponibile per l’avvio.` |
| 302 | `Impossibile avviare la revisione con la configurazione corrente.` |

**[app/review_application.py](src/pdf_annotator/app/review_application.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 122 | `Risposta di annotazione incerta.` |

**[services/review_contract/prompt_profiles.py](src/pdf_annotator/services/review_contract/prompt_profiles.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 16 | `Revisione multimodale (scolastica)` |
| 17 | `Revisione testuale` |

### Errori di mutazione e diagnostica IPC della revisione

**[domain/errors.py](src/pdf_annotator/domain/errors.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 30 | `Comando di annotazione non valido.` |
| 31 | `Geometria dell'annotazione non valida.` |
| 32 | `Il documento è cambiato; ripeti l'operazione.` |
| 33 | `Il documento non è pronto.` |
| 34 | `Questo comando non è ancora disponibile.` |
| 35 | `Annotazione non trovata.` |
| 36 | `L'annotazione è di sola lettura.` |
| 37 | `Il processo PDF si è interrotto.` |
| 38 | `La modifica PDF non è riuscita.` |
| 39 | `Comando duplicato rifiutato.` |
| 40 | `Troppe operazioni in corso.` |
| 41 | `Operazione annullata.` |
| 42 | `Risposta di modifica non valida.` |
| 43 | `Pagina di destinazione non valida.` |
| 44 | `La selezione testuale non è più valida.` |
| 45 | `La pagina contiene troppo testo selezionabile.` |
| 46 | `Il testo non entra nel riquadro.` |
| 47 | `Il bersaglio è già interessato da una correzione.` |
| 48 | `Il documento della revisione è cambiato.` |

**[worker/client.py](src/pdf_annotator/worker/client.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 363 | `Directory temporanea della revisione non disponibile.` |

**[worker/document_service.py](src/pdf_annotator/worker/document_service.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 214 | `Richiesta snapshot non valida.` |
| 217 | `Directory snapshot non disponibile.` |
| 223 | `Directory snapshot non riconosciuta.` |
| 230, 252, 260 | `Snapshot non disponibile per questa scheda.` |
| 249 | `Richiesta estratto non valida.` |
| 271 | `Proposta di revisione troppo grande.` |

**[worker/review_application.py](src/pdf_annotator/worker/review_application.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 82 | `Richiesta di applicazione non valida.` |
| 100 | `Snapshot non valido.` |
| 112 | `Prova di localizzazione non valida.` |
| 114, 170 | `Il documento della revisione è cambiato.` |
| 116 | `Il numero di pagine è cambiato.` |

**[worker/review_snapshot.py](src/pdf_annotator/worker/review_snapshot.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 73 | `Impossibile rimuovere in sicurezza i dati accessori dall’estratto PDF.` |
| 91 | `È già disponibile uno snapshot della scheda.` |
| 98 | `Il file di origine è cambiato.` |
| 106 | `Il file di origine è cambiato durante la cattura.` |
| 108, 135, 190, 194 | `Il file dello snapshot è cambiato.` |
| 114 | `Impossibile acquisire lo snapshot del PDF.` |
| 125 | `Snapshot non disponibile per questa scheda.` |
| 149, 171 | `Impossibile rilasciare i file di revisione.` |
| 154 | `Identità dell'estratto non valida.` |
| 161 | `Impossibile rilasciare l'estratto PDF.` |
| 183 | `Intervallo o limite dell'estratto non valido.` |
| 204 | `Impossibile preparare l'estratto PDF.` |

**[worker/textual_review.py](src/pdf_annotator/worker/textual_review.py)**

| Righe | Testo o modello attuale |
| --- | --- |
| 41 | `Richiesta di revisione testuale non valida.` |
| 45 | `Il documento della revisione è cambiato.` |
| 184 | `Snapshot non valido.` |
| 222 | `Il file dello snapshot è cambiato.` |
| 266 | `Limite tecnico di proposte raggiunto.` |
