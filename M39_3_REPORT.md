# M39.3 — Localizzazione completa dell’interfaccia

**4 dicembre 2026 · Versione locale `0.20.2`**

L’utente ha confermato il **PASS del collaudo manuale M39.2**. L’esito è registrato nel rapporto precedente e nel roadmap. La presente fase completa i testi applicativi in italiano e inglese, con inglese come lingua sorgente e selezione effettiva al successivo avvio. Il consolidamento è documentale nel working tree. [M39.2](M39_2_REPORT.md) · [Roadmap](ROADMAP.md#m393--localizzazione-completa-dellinterfaccia)

## Copertura rispetto a M39.1

Ho confrontato i sette ambiti dell’appendice M39.1 con i relativi call site e con i percorsi effettivi di presentazione. Le 529 occorrenze originali includono ripetizioni, frammenti ora riuniti in modelli, elementi di formattazione e messaggi tecnici. Le 436 chiavi Qt correnti sono quindi una misura del catalogo, distinta dalla copertura dei percorsi applicativi. [Inventario M39.1](M39_1_REPORT.md#appendice-a--occorrenze-nei-sorgenti)

| Ambito M39.1 | Riscontro in M39.3 |
| --- | --- |
| Menu, cornice, schermata iniziale, ricerca e stato, 50 occorrenze | Azioni, nomi accessibili, ricerca progressiva, layout e zoom. Pagina, conteggi e messaggi di errore nel canvas. |
| Strumenti, proprietà, palette, sidebar e lettore note, 149 | Nomi dei sette strumenti e dei tipi noti, colori disaccoppiati dagli ID, proprietà di Linea, anteprime, lettura e risposte. Tooltip e nomi accessibili per i controlli contestuali e la chiusura delle schede e delle note. |
| Apertura, salvataggio, chiusura e avvio, 43 | Titoli e filtri dei selettori, conferme, stato e messaggi di bootstrap. I messaggi di salvataggio usano le cause e i percorsi di recupero strutturati. |
| Divisione, estrazione e miniature, 105 | Configurazione, grammatica dei messaggi di validazione, contatori, intervalli, destinazioni, sovrascrittura, esito e copertura dei ruoli accessibili. La sintassi di input è quella esistente. |
| Configurazione, monitor, credenziali e costi IA, 122 | Etichette dei profili, avvisi privacy integrali, pagine, batch, esiti, stima prudenziale, costo da consumo API e credenziali. Il profilo viene selezionato con l’ID di prima. |
| Errori di mutazione e diagnostica IPC della revisione, 55 | Presentazione per codice e causa quando esposta, fallback localizzato per esiti sconosciuti. I dettagli interni del worker e del trasporto che non alimentano direttamente la UI rimangono diagnostica. |
| Testi propri della riga di comando, 5 | Descrizione, help e messaggi propri di `--smoke` tramite il catalogo Qt, anche quando si chiede l’help prima di creare `QApplication`. |

Per il confronto statico ho seguito anche le sorgenti indirette: valori delle palette, registro dei profili, ruoli dei modelli, widget con testo derivato dall’azione, fallback dei tipi PDF e passaggio di `ErrorInfo`. Il controllo AST dei sink desktop diretti lascia otto letterali o modelli fuori dalle chiamate Qt: `…`, il markup che avvolge un autore già escapato, `0 / 0` in due punti, `−`, `+`, `–` e `×`. Sono rispettivamente un segno di ellissi, markup con dati PDF e simboli di presentazione. Sono stati controllati separatamente i modelli selezionati a runtime, in particolare palette, stato IA, errori e canvas.

## Implementazione e contratti

- **Errori.** La GUI sceglie il testo tramite codice e, quando disponibile, ragione. Le varianti di salvataggio, destinazione, revisione e struttura PDF mantengono le distinzioni utili. I percorsi di recupero attraversano la presentazione come argomenti, con Unicode e caratteri speciali intatti. L’aggiunta di `reason` e `recovery_paths` a `ErrorInfo` è sul canale IPC interno, con campi opzionali e lettura dei frame precedenti. Codici e diagnostica originari restano disponibili. Il fallback per un codice ignoto è un messaggio localizzato generico. I worker producono codici, ragioni e dati. Il dominio conserva la propria dipendenza da Python standard.
- **Numeri, date e costi.** `QLocale` della sessione agisce sulla GUI. Qt sceglie le forme plurali e il parametro `{count}` riceve la cifra formattata. I costi usano `Decimal` senza conversione intermedia a `float`. Le cifre decimali, la distinzione tra stima e consumo API, i tentativi con costo ignoto e la sigla USD sono conservati. Le date PDF interpretabili sono visualizzate nella locale corrente con secondi e offset quando presenti. Le date incomplete o non interpretabili restano visibili nella forma nativa. La formattazione riguarda la presentazione. [QLocale](https://doc.qt.io/qtforpython-6.11/PySide6/QtCore/QLocale.html) · [Qt: stringhe traducibili, parametri e plurali](https://doc.qt.io/qt-6/i18n-source-translation.html)
- **Estrazione.** L’origine del suffisso era il solo suggerimento in `DerivationDialog._choose_destination`. Ora il suggerimento è `{stem}_estratto.pdf` oppure `{stem}_extracted.pdf` secondo il catalogo effettivo. Il dialogo conserva la destinazione già scelta e il coordinatore usa il percorso selezionato. `PageSelection.paths` per la divisione usa il formato esistente `_p001-002.pdf`. I test effettuano divisione ed estrazione in entrambe le lingue con percorsi Unicode.
- **Revisione IA.** Gli avvisi dei due profili sono unità traducibili complete. La revisione testuale rende esplicito che testo, riferimenti e note pertinenti sono inviati a OpenAI e che immagini e PDF restano locali. Il profilo multimodale espone pagine target, adiacenti di contesto, annotazioni presenti e rimozione di metadati accessori e allegati. Entrambi conservano i testi su contesto editoriale, annotazioni e costo. Le richieste simulate continuano a usare i prompt, i payload e i criteri editoriali esistenti. Autore e contenuti delle annotazioni sono dati PDF e seguono il writer esistente.
- **Misure e accessibilità.** Le icone mantengono la loro geometria, la palette e i ruoli. I controlli ricevono nomi accessibili localizzati, coerenti con il tooltip. I nomi delle scorciatoie e le loro associazioni restano affidati alle azioni originali. I messaggi del canvas vanno a capo quando la pagina o il riquadro di errore è stretto. Le prove offscreen coprono finestre da 530 × 350 punti logici e le scale 100%, 125% e 150%.

## Cataloghi

| Catalogo | Voci attive | Plurali | Voci incomplete |
| --- | ---: | ---: | ---: |
| Italiano | 436 | 7, due forme ciascuno | 0 |
| Inglese | 7 | 7, due forme ciascuno | 0 |

Le 429 voci inglesi non plurali vengono dalla sorgente. `packaging/translations.py check` riestrae i TS con Linguist, verifica completezza, numero delle forme, placeholder e integrità del markup e ricompila i QM per il confronto byte per byte. I test negativi inseriscono voci incomplete, placeholder alterati, forme mancanti e tag aggiunti. L’attuale UI mantiene l’HTML come struttura tecnica del tooltip e gli autori come valori escapati.

### Eccezioni linguistiche motivate

| Origine | Eccezione |
| --- | --- |
| PDF e input utente | Nomi e percorsi, etichette di pagina, autori, oggetti, annotazioni, citazioni, estratti, testo cercato e contesto editoriale sono dati. Anche il valore storico `Revisione IA` nei PDF rimane tale. |
| Identificatori tecnici | Codici, ID dei profili, stati degli archivi, nomi dei file di recovery, regole dei nomi per la divisione, valori dei preset, famiglie font, metadati PDF e sottotipi sconosciuti conservano la rappresentazione originale. Sigle come PDF, USD, RGB, CMYK e nomi di prodotto o modello sono mantenuti nelle etichette. |
| Diagnostica e materiale del modello | Log, eccezioni interne, messaggi diagnostici originali dei worker, strumenti storici M0 e stringhe dei prompt sono mantenuti nella loro funzione. Il monitor traduce le condizioni emesse come codici e usa un fallback leggibile per quelle sconosciute. |
| Simboli e input strutturato | `×`, `+`, `−`, `–`, `…`, marker di modifica, esempi di intervallo e pattern `*.pdf` conservano funzione, grammatica o valore. I testi di supporto e accessibilità associati hanno una voce di presentazione. |
| Qt, Windows e Python | La UI Qt standard usa il catalogo Qt della sessione. I controlli interni dei selettori file/cartella nativi, Explorer e le superfici di sistema seguono Windows. Le intestazioni e gli errori generati da `argparse` dipendono dal runtime Python. [QFileDialog](https://doc.qt.io/qtforpython-6.11/PySide6/QtWidgets/QFileDialog.html) |

## File modificati

| Componenti | Scopo |
| --- | --- |
| `app/main_window.py`, `annotation_sidebar.py`, `ui_chrome.py`, `window_chrome.py`, `message_dialog.py` | Menu, strumenti, proprietà, schede, conferme e accessibilità. |
| `app/localization.py`, `main.py` | Formattazione locale e testi della CLI. |
| `app/derivation_dialog.py`, `derivation_selection.py`, `derivation_coordinator.py`, `page_thumbnails.py` | Dialogo, suggerimento del file, selezione, stato e miniature. |
| `app/review_dialog.py`, `review_controller.py`, `review_application.py` | Consenso, credenziali, profili e monitor. |
| `app/error_presentation.py`, `document_manager.py`, `save_coordinator.py`, `viewer/search.py`, `viewer/text_selection.py` | Traduzione della presentazione degli errori con ragioni distinguibili. |
| `viewer/pdf_view.py`, `sticky_notes.py` | Testi, note, segnali della GUI e messaggi disegnati. |
| `worker/protocol.py`, `document_service.py`, `save_service.py`, `derived_documents.py`, `derived_forms.py`, `derived_objects.py`, `derived_structure.py` | Metadati diagnostici circoscritti sul canale interno per gli errori di salvataggio e derivazione. |
| `src/pdf_annotator/translations/pdpdf_{en,it}.{ts,qm}`, `packaging/translations.py` | Cataloghi e controllo del markup insieme ai controlli M39.2. |
| `tests/test_ui_localization.py`, `tests/test_localization.py`, `tests/conftest.py` | Copertura bilingue, fallback, formattazione, scale DPI, codici di errore e toolchain. |
| `tests/test_annotation_replies_m191.py`, `test_derivation_ui.py`, `test_document_chrome_m17a2.py`, `test_document_lifecycle.py`, `test_interaction_model_m17a1.py`, `test_line_m231.py`, `test_review_dialog.py`, `test_save_m15_ui.py`, `test_sticky_note_reader.py` | Locale esplicita o verifiche aggiornate al testo della lingua effettivamente esercitata. |
| `ROADMAP.md`, `M39_2_REPORT.md`, `CONTRIBUTING.md`, `M39_3_REPORT.md` | Consolidamento, convenzioni e collaudo. |

Le modifiche delle fasi precedenti presenti all’avvio sono state conservate. La versione locale e i dati e contratti persistenti, inclusi JSON dei risultati, prompt, autori, metadati delle annotazioni e nomi scelti dall’utente, restano quelli preesistenti.

## Risultati

Le invocazioni pytest sono mirate. Le prove usano Qt `offscreen`, preferenze isolate e fixture locali. I trasporti IA sono simulati.

| Comando | Esito |
| --- | --- |
| `& .\.venv\Scripts\python.exe packaging/translations.py update` seguito da `compile` e `check` con lo stesso script | **PASS.** PySide6 Linguist 6.11.2, 436 voci italiane e 7 voci inglesi compilate. Riestrazione e QM riproducibili. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/test_review_dialog.py tests/test_ui_localization.py tests/test_document_lifecycle.py tests/test_textual_review_provider.py::test_textual_dialog_native_save_reopen_and_usage tests/test_textual_review_provider.py::test_textual_proposal_archive_is_opt_in_and_sanitizes_invalid_items --basetemp $m393TestDir` | **69 passati.** Fuori dal sandbox, con `$m393TestDir` sotto `tmp` e `LOCALAPPDATA` isolato. Il sandbox Windows bloccava il socket locale di `asyncio` in `accept` e la fixture con hard link. Nessuna chiamata a OpenAI. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/test_ui_localization.py -k 'not test_review_consent'` | **12 passati**, 4 esclusi perché già coperti nel gruppo con le simulazioni IA. Confermati i casi bilingui di PDF, errori, DPI e CLI dopo le rifiniture di accessibilità. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/test_localization.py tests/test_derivation_ui.py tests/test_save_m15_ui.py tests/test_document_chrome_m17a2.py tests/test_welcome_panel_m33_3.py tests/test_document_search.py tests/test_interaction_model_m17a1.py tests/test_sticky_note_reader.py tests/test_annotation_replies_m191.py tests/test_line_m231.py tests/test_packaging_resources.py` | **229 passati al primo passaggio**. Due asserzioni linguistiche sono state adeguate e ripetute separatamente. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/test_save_m15_ui.py::test_failure_presentation_with_open_editor_does_not_reenter_or_submit tests/test_document_chrome_m17a2.py::test_qt_chrome_owns_caption_controls_and_background_move` | **2 passati.** Il fallback preserva il messaggio diagnostico originale e il titolo accessibile del pulsante di ripristino segue la lingua. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/test_protocol.py tests/test_derived_documents.py tests/test_save_m15_ui.py::test_failure_presentation_with_open_editor_does_not_reenter_or_submit` | **9 passati.** Compatibilità IPC, derivazione, identità e conferma della presentazione dell’errore. |
| `& .\.venv\Scripts\python.exe -m pytest -q tests/pdf_engine/test_permissive_derivation.py tests/pdf_engine/test_derived_transactions.py` | **29 passati** in un processo pytest separato. |
| `git diff --check`, `git diff --cached --exit-code` | **PASS**, indice vuoto. |

- **AT-I18N-03, PASS automatizzato.** Apertura e salvataggio con nomi Unicode, ricerca, annotazioni e palette, divisione ed estrazione, consenso e revisione IA simulata nei due profili, plurali e formattazione.
- **AT-I18N-04, PASS automatizzato.** Messaggi noti e sconosciuti, cause distinte sotto lo stesso codice, percorsi di recupero Unicode e integrità del frame. Test mirati sulla persistenza e sulle transazioni PDF.
- **AT-I18N-05, PASS per la parte automatizzabile.** Verificati 100%, 125% e 150% in Qt offscreen nelle due lingue, finestra ridotta, wrapping degli avvisi IA, nomi accessibili, tooltip e scorciatoie. Narrator, dialoghi nativi e resa fisica delle finestre su Windows restano da collaudare manualmente.
- **NOT RUN.** Suite completa, build dell’EXE, automazione desktop, chiamate API reali, push, release, gate manuali Adobe e AT-M38-05 della futura candidata. M39.4 resta una fase separata.

## Checklist per il collaudo manuale

**PASS.** Esito del collaudo manuale dell’interfaccia confermato dall’utente all’avvio di M39.4b.

Usare l’avvio da sorgente e un `LOCALAPPDATA` temporaneo come nella procedura M39.2. Chiudere e riaprire normalmente tra Italiano ed English. [Avvio manuale isolato](M39_2_REPORT.md#collaudo-manuale-da-sorgente)

- Provare menu, palette, barra contestuale, tooltip e tastiera a 100%, 125% e 150%. Ridurre la finestra e controllare il wrapping dei testi e la leggibilità dei titoli.
- Aprire un PDF di prova con un nome accentato, cercare testo con più risultati, creare un’annotazione e verificare sidebar, lettore note e proprietà di una Linea esistente. Controllare nomi accessibili con Narrator o equivalente.
- Verificare annullamento della chiusura, salvataggio e Salva con nome. Provare la divisione e il nome suggerito dell’estratto in entrambe le lingue, poi salvare con un nome personalizzato. Controllare che l’interfaccia del selettore Windows segua il sistema nella combinazione Windows IT con pdpdf EN e viceversa.
- Aprire il dialogo di revisione e confrontare consenso, credenziali, scelta del profilo e avvisi sui costi. Usare i test con trasporto simulato per la parte di avanzamento e applicazione.
