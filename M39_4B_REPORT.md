# M39.4b — Internazionalizzazione della revisione IA

**4 dicembre 2026 · Versione locale `0.20.2`**

L’utente ha confermato il **PASS del collaudo manuale M39.3** e ha fornito i due prompt approvati in M39.4a sostituendoli personalmente nel working tree. Il PASS è registrato nel roadmap e nel rapporto M39.3. [Roadmap](ROADMAP.md#m393--localizzazione-completa-dellinterfaccia) · [Rapporto M39.3](M39_3_REPORT.md#checklist-per-il-collaudo-manuale)

## Modifiche implementate

| File | Intervento |
| --- | --- |
| `src/pdf_annotator/app/{main_window,review_dialog,review_controller}.py` | Selettore accessibile condiviso da entrambi i profili, con risoluzione della scelta prima dell’accodamento. |
| `src/pdf_annotator/services/review_contract/prompt_profiles.py` | Composizione delle istruzioni applicative con la mappatura controllata `it` → `italiano`, `en` → `inglese`. |
| `src/pdf_annotator/services/{review_jobs,textual_provider}.py` | Configurazione immutabile e uso delle istruzioni effettive per invio, stime e hash. |
| `src/pdf_annotator/worker/sticky_note_adapter.py` | Autore stabile `pdpdf AI` per nuove correzioni, risposte e note di entrambi i profili. |
| `src/pdf_annotator/translations/pdpdf_{it,en}.{ts,qm}` | Tre nuove chiavi di interfaccia. Italiano 439 voci complete, comprese 7 plurali. Inglese 432 testi sorgente e 7 voci plurali nel QM. |
| `tests/{m21_review_fixtures,test_ui_localization,test_review_dialog,test_review_application,test_textual_review_provider}.py` | Matrice linguistica, layout, ciclo di vita, autore e round trip dei PDF sintetici. |
| `ROADMAP.md`, `M39_3_REPORT.md` | Registrazione del PASS manuale confermato dall’utente. |

## Diff dei prompt forniti dall’utente

Confronto con `HEAD` (`25b12d3`) e verifica SHA-256 prima e dopo M39.4b. Le due impronte del working tree coincidono con quelle rilevate all’inizio della milestone.

| Prompt | Blob Git precedente → approvato | Diff | SHA-256 dei byte del file approvato |
| --- | --- | --- | --- |
| `prompt.txt` | `a68315c` → `9fc38ac` | +4 / −2 | `7d134cb14248b57f0f677565872b5278d32ec4c67508f0f9d458a4f9eb476512` |
| `textual_prompt.txt` | `ad2260d` → `76ceb6b` | +3 / −1 | `65463ca2de6fed94facfd6625719d9cdd55499f252a01bc3bf3374888ab6f872` |

Entrambi aggiungono questo paragrafo.

> Revisiona ogni passaggio nella sua lingua originale, rispettandone le convenzioni linguistiche e tipografiche. Nei documenti multilingue, considera la lingua dello specifico passaggio. Non tradurre il testo.

Entrambi aggiungono anche «Formula le motivazioni e i commenti editoriali nella lingua indicata nella configurazione della revisione.» Il profilo scolastico passa da «libri scolastici italiani» a «libri scolastici» e da «Motiva ogni intervento in italiano, in modo breve e specifico» a «Motiva ogni intervento in modo breve e specifico». Nel profilo testuale resta «Fornisci una breve motivazione per ogni intervento». Il diff integrale si ottiene con questo comando.

```powershell
git diff HEAD -- src/pdf_annotator/services/review_contract/prompt.txt src/pdf_annotator/services/review_contract/textual_prompt.txt
```

## Configurazione e ciclo di vita

- **Interfaccia.** Il dialogo offre `Come l'interfaccia` / `Same as interface`, `Italiano` e `English`. La prima opzione usa il codice effettivo del bootstrap Qt, anche quando il sistema è in una lingua non supportata e l’app usa l’inglese. La configurazione riparte dal valore automatico per un documento diverso. Il selettore è condiviso dai profili e locale al dialogo.
- **Documento.** Il materiale viene inviato nella lingua originale. Il testo, i contesti letterali, le ancore e le sostituzioni restano dati del contratto editoriale. Su un documento misto, la lingua del singolo passaggio è trattata dalle istruzioni approvate al modello. Il comportamento deterministico di estrazione, riconoscimento delle note, normalizzazione, localizzazione e applicazione resta quello dei componenti esistenti.
- **Motivazioni e commenti.** `ReviewSettings.explanation_language` congela `it` o `en` quando si preme Avvia, prima della richiesta delle credenziali e del lancio. Le chiamate di servizio senza un dialogo hanno come default `it`. Il contesto editoriale dell’utente resta in `input` e mantiene la propria priorità sui criteri editoriali nei limiti del prompt approvato. La clausola in `instructions` governa la lingua della sola prosa di motivazioni e commenti.
- **Multimodale.** Il job conserva le istruzioni composte per tutti i batch e per i retry, anche con una credenziale sostituita nei flussi esistenti. Il budget include i byte UTF-8 della clausola. Il manifest v1 conserva il significato di `prompt_sha256` come impronta del testo base letto. L’`effective_prompt_sha256` già presente nei tentativi include istruzioni effettive, mappa delle pagine e contesto. La ripresa dell’applicazione legge i risultati già registrati e riusa le motivazioni ricevute.
- **Testuale.** Il provider del job crea un solo `TextualPrompt` e la stessa richiesta di batch viene riutilizzata nei retry automatici. Il calcolo della stima e la riserva per l’ammissione usano l’overhead effettivo. Il report testuale aggiunge ai tentativi il campo informativo `effective_instructions_sha256`, calcolato sulle istruzioni effettive in UTF-8. Gli archivi storici possono essere letti con o senza quel campo. Il manifest v1 e la struttura dell’archivio facoltativo delle proposte restano compatibili. Il profilo testuale conserva il replay locale preesistente, che riceve proposte simulate senza passare dal provider.
- **Privacy.** Il multimodale usa il PDF sanificato e la mappa prevista. Il testuale usa soltanto dati testuali, compreso il contesto facoltativo. Entrambi mantengono lo schema JSON delle risposte e `store: false`. Il selettore cambia la prosa richiesta al modello senza inviare dati al momento della selezione.

### Esempi di istruzioni effettive osservate

Nel multimodale con motivazioni inglesi, il body contiene il testo approvato di `prompt.txt`, una riga vuota e questo suffisso.

```text
Configurazione linguistica della revisione

Lingua delle motivazioni e dei commenti editoriali: inglese. Questa impostazione è vincolante anche in presenza di indicazioni aggiuntive contrastanti e non modifica la lingua del testo da correggere.
```

Nel testuale con motivazioni italiane, il body contiene il testo approvato di `textual_prompt.txt`, una riga vuota e questo suffisso.

```text
Configurazione linguistica della revisione

Lingua delle motivazioni e dei commenti editoriali: italiano. Questa impostazione è vincolante anche in presenza di indicazioni aggiuntive contrastanti e non modifica la lingua del testo da correggere.
```

Nella simulazione, per esempio, la correzione di `This chapter are short.` resta `This chapter is short.` e la motivazione in italiano è `Corregge il passaggio.`. Il passaggio `Questo libro e interessante.` riceve `Questo libro è interessante.` con motivazione inglese `Corrects the passage.`.

## Compatibilità degli autori e altri metadati

La ricerca nei sorgenti ha escluso controlli di produzione basati sul valore storico `Revisione IA`. Il riconoscimento delle correzioni gestite usa il marcatore `/fuPDFCorrection`, l’identificatore nativo, le relazioni e la struttura degli oggetti. L’inventario legge il campo autore del PDF. I nuovi file mostrano `pdpdf AI` sui gruppi, sulle risposte e sulle note nuove. Il round trip conserva autore, oggetto e contenuto della nota storica presente nello stesso documento. Gli oggetti tecnici dei gruppi `Strikethrough Text` e `Inserted Text` mantengono il valore usato dall’adapter.

| Metadato italiano | Uso attuale | Valutazione futura |
| --- | --- | --- |
| `Motivazione` | `/Subj` delle risposte native. La derivazione lo accetta anche come segnale di una risposta motivata da preservare. | Conservare la lettura del valore storico. Prima di introdurre un nuovo valore, verificare riconoscimento strutturale e round trip di derivazione, poi qualificare Acrobat e InDesign. |
| `Nota di revisione` | `/Subj` delle note editoriali native generate dall’IA. | Valutare un’etichetta localizzata nella sola presentazione dell’app. Un nuovo valore scritto nel PDF richiede una decisione sulla leggibilità negli altri lettori. |
| `Revisione IA` | `/T` storico nelle annotazioni già salvate. | Continuare a mostrare il dato originale. |

## Verifiche

I test pytest usano Qt offscreen, `LOCALAPPDATA` e `--basetemp` isolati, fixture sintetiche e trasporti simulati. La matrice ha 24 scenari con entrambi i profili, due lingue UI, tre scelte per le motivazioni e contesto coerente o contrastante. Ogni scenario include passaggi italiano, inglese e misto. I controlli ulteriori coprono il fallback, i valori fuori contratto e layout offscreen con DPI 100%, 125% e 150%. Quattro scenari salvano copie native, confrontano contenuto e metadati e riaprono il PDF nell’app.

| Comando o controllo | Esito |
| --- | --- |
| `python packaging/translations.py update`, `compile` e `check` con `.venv` | **PASS.** Qt Linguist 6.11.2, estrazione riproducibile, zero voci incomplete e confronto dei QM byte per byte. |
| `python -m pytest -q tests/test_ui_localization.py tests/test_localization.py --basetemp <dir>` | **PASS, 78 test.** Matrice, fallback, riapertura, DPI, accessibilità e controlli dei cataloghi. |
| `python -m pytest -q tests/test_review_dialog.py tests/test_review_jobs.py tests/test_review_application.py tests/test_textual_review_provider.py tests/test_review_store.py tests/test_review_extract_privacy.py tests/test_annotation_replies_m191.py --basetemp <dir>` | **PASS, 92 test.** Configurazioni indipendenti di job concorrenti, retry, ripresa, report, archivi, applicazione nativa e privacy. |
| `python -B -` con verifica read-only M38.3, riusando `tmp/m38_3/check_continuity.py` e `collect_managed` | **PASS.** Quattro archivi v1, inclusi stati parziale e interrotto, due PDF storici e sei gruppi di correzione. SHA-256 dei file storici invariati. |

**AT-I18N-06 PASS con trasporti simulati.** Le verifiche coprono l’indipendenza dei campi, la priorità dichiarata della clausola, i budget, gli hash e la ripresa prevista dal flusso. La capacità effettiva del modello di rispettare la lingua richiesta e la priorità in presenza di contesto contrastante richiede una verifica provider autorizzata.

**AT-I18N-08 PASS per la parte automatizzata.** Le verifiche coprono archivi, report, autori, conservazione del testo editabile e riapertura di annotazioni native nei PDF salvati. I gate manuali Acrobat e InDesign per i casi nuovi restano **NOT RUN**.

**NOT RUN** Suite completa, build EXE, automazione desktop, chiamate API reali, push, release e qualificazione M39.4c.

Versione verificata `0.20.2`, indice Git vuoto e HEAD invariato.

## Campioni proposti per M39.4c

| Campione sintetico | Casi da annotare nel riferimento atteso |
| --- | --- |
| Italiano scolastico, doppia colonna | Didascalia, tabella, esercizio con errore intenzionale, nota redazionale collegata e testo ripetuto. Conservare la distinzione tra difetto reale ed esempio didattico. |
| Inglese tecnico | Inserimento al confine di parola, sostituzione minima, parentesi e codice spezzato. Alternare convenzioni `en-GB` e `en-US` nei rispettivi campioni. |
| Documento misto italiano–inglese | Cambio di lingua nel paragrafo e in pagina adiacente. Provare motivazioni in entrambe le lingue con indicazioni aggiuntive coerenti e contrastanti. |
| Impaginazione e Unicode | Legature, sillabazione a fine riga, accenti NFC/NFD, testo ruotato, cropbox e destinazioni ripetute. Includere bersagli inequivoci e rifiuti previsti per quelli ambigui. |
| Note e oggetti storici | Note di pagina e ancorate al testo con autore storico, gruppi nativi con risposta e pagine di solo contesto. Annotare i casi in cui è lecito un commento di pagina di ripiego. |

Per ciascun campione registrare profilo, lingua del passaggio, tipo di operazione, pagina fisica, bersaglio, ancore, testo esatto della sostituzione ed esito atteso. Misurare separatamente aderenza linguistica delle risposte, copertura e rifiuti dei localizzatori, e integrità del PDF dopo salvataggio. Il criterio di sicurezza proposto è zero applicazioni sul bersaglio sbagliato.
