# fuPDF M36.3 — Ricomposizione controllata del codice spezzato

## Consolidamento

Il commit `264b9f7` consolida M36.2 sul branch `codex/m36-multimodal-localization`. In M37.1 l'utente ha confermato il superamento della verifica indipendente di M36.3. Il replay M36.1 ha applicato 31/31 proposte e quello M31.1 46/46. Le geometrie già confermate coincidono con quelle precedenti. Il controllo indipendente ha verificato l'integrità del contenuto PDF e la persistenza delle annotazioni native. Il report M36.1 e i materiali privati restano locali. [Report M36.2](M36_2_REPORT.md)

## Intervento

Il localizzatore multimodale prova prima la ricerca esatta e quella normalizzata ordinaria. Solo dopo un esito senza candidati, una sostituzione o eliminazione con almeno un contesto non vuoto può cercare un bersaglio a cavallo di un a capo di impaginazione.

La classe ammessa è una **chiamata a membro con il punto alla fine della prima riga**, per esempio `device.` seguito da `refresh("now")`. Lo span finale deve contenere il ricevitore puntato, anche composto da più identificatori, e il primo span della riga successiva deve iniziare con l’identificatore del membro. La parentesi aperta deve seguirlo immediatamente e il bersaglio deve terminare con una parentesi chiusa. La forma è comune a più linguaggi e non richiede un nome di metodo, un font specifico o una grammatica specifica del documento.

1. **Struttura nativa.** Le due righe devono essere orizzontali, contigue secondo il raggruppamento esistente, nello stesso blocco RAWDICT e nello stesso run. I margini sinistri possono differire al massimo di 0,35 volte il corpo e il passo verticale deve essere tra 1 e 1,5 volte il corpo. Rientri nativi, spazi al confine e stacchi oltre i limiti interrompono la ricerca. Nei passaggi da prosa a codice occorrono uno spazio nativo prima del ricevitore e un cambio di font.
2. **Tipografia locale.** Gli span ai lati del confine devono concordare per font, dimensione, colore e flag. Il ricevitore e il nome del membro devono fornire ciascuno almeno tre caratteri con larghezza e spaziatura uniformi entro il 2,5% del passo. Il caso reale ha un passo di circa 6,622 pt e il flag monospaziato assente. I quad devono essere validi lungo l’intero intervallo. Una distanza tra glifi consecutivi sulla stessa riga superiore a metà dell’altezza del glifo precedente indica uno stacco. Le intersezioni con barriere grafiche sono controllate sul contenuto della pagina, prima della conferma.
3. **Vista reversibile.** La vista confronta due slice letterali contigue alla sinistra e alla destra del separatore sintetico. La concatenazione virtuale omette solo quel singolo U+000A. L’intervallo risultante rimane l’intervallo nativo continuo, con fine esclusiva traslata di un carattere. La selezione conserva i due quad, ogni spazio realmente estratto, i caratteri Unicode e i controlli su confini e legature indivisibili.
4. **Verifica.** Virgolette sospette, delimitatori di commento e prefissi dal significato incerto impediscono il recupero. Le citazioni tipografiche bilanciate sulla stessa riga della prosa sono ammesse. Il candidato deve confermare tutti i contesti forniti e restare unico dopo la disambiguazione. La conferma live ripete il percorso sul worker. I caratteri selezionati sono verificati anche dalla risoluzione nativa del comando.

Il percorso limita la query a **256 caratteri**, il prefisso esaminato a **4.096 caratteri** e la ricerca a **una giunzione per candidato**. Se una pagina ha più di **64 confini tipograficamente ammissibili** o il log grafico supera **4.096 rettangoli**, il fallback rinuncia alla pagina. La grafica è acquisita su richiesta e condivisa con il controllo del contesto M36.2. Le viste ordinarie, la segmentazione, i prompt, il contratto delle proposte, la revisione testuale e il motore delle annotazioni sono invariati. [Documentazione PyMuPDF RAWDICT](https://pymupdf.readthedocs.io/en/latest/app1.html#rawdict-or-rawjson)

## Casi coperti dai test

- Positivi con chiamate di nomi e argomenti diversi, sia miste alla prosa sia in uno span di codice uniforme. La geometria si divide sulle due righe e il testo di prova conserva il separatore nativo.
- Negativi con istruzioni già concluse, spazio nativo al confine, indentazione estratta o geometrica, stringhe aperte, commenti, distanza tra paragrafi, blocchi diversi, colonne e span staccati, bordi di celle e riquadri, prosa proporzionale, accesso senza chiamata e glifo privo di geometria.
- Contesti prima o dopo realmente contraddittori, assenza di entrambi i contesti, più candidati corroborati e superamento del limite di confini. Ripetuti anche i controlli della precedenza esatta e della ricerca normalizzata su una legatura, oltre al recupero del contesto in entrambe le direzioni di M36.2.

## Replay e persistenza

Ogni replay ricostruisce le proposte dai cinque risultati del ledger, verifica lo snapshot e usa messaggi in memoria per esercitare localizzazione, piano dei conflitti, conferma live, dispatcher nativo, lookup, Save As con validatore produttivo e riapertura. L'hash del PDF sorgente è rimasto invariato. L'hash dello snapshot di 19 pagine coincide con quello dichiarato nei manifest.

| Archivio | M36.2 | M36.3 | Differenze di localizzazione |
|---|---:|---:|---|
| M31.1 | 46/46 | 46/46 | 0 |
| M36.1 | 30/31 | 31/31 | Solo proposta 14 |

Zero errori di applicazione e nessun nuovo falso ancoraggio rilevato nei due replay. Il confronto a riapertura verifica che i 46 interventi di M31.1 e i 30 di M36.1 già riusciti mantengano prove, stati live e geometrie native. Anche il contenuto, RAWDICT di base, CropBox, rotazione e raster senza annotazioni coincidono con il sorgente su tutte le 19 pagine.

### Proposta 14

Un candidato con entrambi i contesti confermati. A riapertura lo `/StrikeOut` riporta due quad, coincidenti con le prove native entro 0,001 pt. Nel rendering il contrassegno copre solo i due frammenti della chiamata.

Il commento contiene l'intera sostituzione e la risposta nativa `/R` conserva la relativa motivazione. Prima del salvataggio, undo ha rimosso l'intervento e redo lo ha ripristinato. Il lookup ha verificato l'assenza e il ripristino del gruppo nativo con lo stesso identificativo. Le proposte successive hanno conservato le loro conferme live.

La verifica indipendente è stata eseguita sul PDF annotato conservato con i materiali privati del replay.

## Prestazioni

Tempi in secondi su Python 3.14.10 e PyMuPDF 1.28.2. La localizzazione somma le richieste al worker sullo snapshot. L’applicazione comprende localizzazione, conflitti, conferma live, mutazioni e lookup. Il salvataggio è misurato a parte. M36.3 applica una proposta in più nel secondo archivio. Il controllo undo/redo è escluso dai tempi di applicazione.

| Replay | Localizzazione M36.2 → M36.3 | Applicazione M36.2 → M36.3 | Save As M36.2 → M36.3 |
|---|---:|---:|---:|
| M31.1 | 6,07 → 6,25 | 22,90 → 23,43 | 1,53 → 1,43 |
| M36.1 | 4,15 → 3,84 | 15,13 → 14,64 | 1,40 → 1,22 |

Sono misure del replay completo osservate una volta per archivio e versione. Le differenze risentono del carico della macchina, sul quale hanno inciso anche le regressioni mirate eseguite durante i replay.

Il controllo separato della sola localizzazione raggruppata per pagina, dopo un riscaldamento e su cinque passaggi, dà mediane **2,503 → 2,278 s** per M31.1 e **2,034 → 1,941 s** per M36.1. In questi campioni il costo aggiuntivo non è distinguibile dalla variabilità tra esecuzioni. Le misure non stabiliscono un aumento di velocità generale.

## Comandi e accettazione

- Con `QT_QPA_PLATFORM=offscreen`, `& .venv/Scripts/python.exe -B -m pytest -q -p tests.pytest_no_pdf_engine --basetemp tmp/m36_3/pytest_fixture tests/test_review_application.py -k 'code_wrap or repeated_label'` → **2 passati**. La regressione completa qui sotto include l’ulteriore caso dello span staccato.
- Con `QT_QPA_PLATFORM=offscreen`, `& .venv/Scripts/python.exe -B -m pytest -xq --tb=short -p tests.pytest_no_pdf_engine --basetemp tmp/m36_3/pytest_final tests/test_review_application.py tests/test_review_snapshot.py tests/test_textual_review_application.py tests/test_editorial_localization.py` → **47 passati**.
- Con `PYTHONPATH=tmp/m36_3/base/src;.` per M36.2 e `PYTHONPATH=src;.` per M36.3, `& .venv/Scripts/python.exe -B -X utf8 tmp/m36_3/replay.py m31 before` e `m36 before`, poi `m31 after` e `m36 after` → **PASS** per tutti e quattro i replay.
- Con `PYTHONPATH=src;.`, `& .venv/Scripts/python.exe -B -X utf8 tmp/m36_3/verify.py` → **PASS** per persistenza, geometria e preservazione del sorgente.
- Con gli stessi `PYTHONPATH` dei replay, `& .venv/Scripts/python.exe -B -X utf8 tmp/m36_3/benchmark.py before` e `after` → cinque misure utili per archivio e versione, mediane riportate sopra.
- Render locale con Poppler → ispezione visiva della pagina modificata.
- **AT-MM-01/02 PASS** per le verifiche di questa milestone. Gate manuali Acrobat e InDesign **NOT RUN**.
- `git diff --check` → **PASS**. Indice Git vuoto. Nessuna chiamata API, suite completa, build, avvio dell’EXE, automazione del desktop, commit M36.3, push o release.

## Limitazioni

Restano fuori dal fallback gli accessi a proprietà senza chiamata, operatori diversi dal punto, identificatori non ASCII, ricevitore o membro con evidenza di passo insufficiente, giunzioni multiple, a capo fuori blocco e testi con quoting o commenti difficili da escludere. La verifica grafica usa rettangoli del contenuto e può scartare figure complesse. I gate manuali Adobe rimangono da eseguire.
