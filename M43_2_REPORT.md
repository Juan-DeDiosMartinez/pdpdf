# M43.2 — Sillabazione nei contesti e precedenza delle corrispondenze esatte

Base `073b668`. Stato al 23 dicembre 2026, in attesa di revisione indipendente.

**Recuperati 9 casi su 9 sulle copie di prova.** Dei 482 record testuali di [M43.1](M43_1_REPORT.md), cambiano solo i nove previsti. Tutte le 448 localizzazioni già riuscite mantengono l'intero record, inclusi intervallo, testo nativo, quad, conteggi ed eventuale punto di inserimento. Nessun recupero fuori perimetro nel corpus.

## Confronto offline

| Evidenza | Job | Proposte | Localizzate prima | Localizzate dopo | Ancora non localizzate |
|---|---:|---:|---:|---:|---:|
| Snapshot con SHA-256 identico | 5 | 93 | 87 | 87 | 6 |
| Copia con SHA-256 diverso | 12 | 389 | 361 | 370 | 19 |
| Totale | 17 | 482 | 448 (92,95%) | 457 (94,81%) | 25 |

Il replay iniziale riproduce 482/482 localizzazioni archiviate. Per le copie si è usata la stessa serializzazione PDF del replay M43.1, verificando il digest registrato per i job con scarti anche dopo lo spostamento di alcuni file. Tutti i nove recuperi riguardano **copie diverse dallo snapshot storico**. La colonna E indica se M43.1 aveva verificato almeno l'identità binaria dell'estratto del batch. Per cinque casi manca anche questa prova. Gli altri 289 record del corpus erano commenti, fuori dal replay testuale.

| ID | Pagina fisica | Operazione | E | Causa superata | Candidati | Run e intervallo nativo [inizio,fine) | Quad | Prova completa |
|---:|---:|---|---|---|---:|---|---:|---|
| 3 | 22 | Replace | sì | Variante con spazi e a capo nel bersaglio | 4 | 16 [129,171) | 2 | PASS |
| 8 | 13 | Delete | sì | Contesto sinistro sillabato, trattino interno conservato | 29 | 7 [562,563) | 1 | PASS |
| 9 | 20 | Replace | sì | Contesto destro sillabato | 9 | 3 [69,71) | 1 | PASS |
| 16 | 3 | Replace | no | Sillabazioni su entrambi i lati | 2 | 16 [67,77) | 1 | PASS |
| 31 | 19 | Delete | no | Contesto sinistro sillabato | 5 | 4 [349,358) | 1 | PASS |
| 33 | 2 | Replace | no | Variante sillabata nel bersaglio | 3 | 18 [334,350) | 2 | PASS |
| 35 | 7 | Replace | no | Contesto sinistro sillabato | 2 | 3 [77,85) | 1 | PASS |
| 36 | 7 | Replace | no | Contesto destro sillabato | 2 | 9 [526,536) | 1 | PASS |
| 37 | 19 | Replace | sì | Contesto destro sillabato | 2 | 12 [56,60) | 1 | PASS |

I candidati sono intervalli distinti prima della verifica finale. In ogni riga concorda un solo candidato. Per 3 e 33 la localizzazione è normalizzata, per gli altri sette il bersaglio resta letterale. Le pagine partono da 1, i run e gli offset da 0.

**Localizzazione e applicazione sono misure distinte.** I 445 interventi testuali applicati storicamente erano parte dei 448 localizzati. Le altre tre proposte avevano superato la ricerca ed erano state bloccate a valle. Il controllo degli intervalli per pagina continua a respingere la stessa coppia annidata (23–24). Il caso 26 mantiene l'intervallo originario e la protezione geometrica invariata. Il suo stato live storico non è ricostruibile integralmente. Restano invariati anche i sei rifiuti necessari a monte (1, 4, 5, 6, 7, 19), tutti gli Insert e gli altri scarti. Sommando le nove prove isolate alle applicazioni storiche si arriverebbe a 454/482 (94,19%). È una proiezione, perché i 17 job non sono stati riscritti o riapplicati in sequenza.

## Algoritmo

- In `worker/review_localization.py` la seconda verifica è limitata a Replace e Delete quando la disambiguazione ordinaria non conferma alcun candidato e sono presenti **entrambi** i contesti non vuoti. Si preservano il percorso ordinario per bersaglio unico, le corrispondenze confermate, i rifiuti con più conferme e il recupero specializzato M36.3.
- In `worker/review_localization_text.py` la ricerca normalizzata è riutilizzabile anche se esistono corrispondenze letterali. Si uniscono i candidati deduplicando per run, inizio e fine nativi. Nessuna distanza di modifica o approssimazione. I contesti devono concordare ai confini di parola sullo stesso intervallo. Con più conferme si rifiuta la proposta.
- La vista reversibile già usata per il bersaglio permette di confrontare entrambi i contesti eliminando soltanto i trattini di fine riga tra lettere. Gli offset vengono ricondotti ai glifi originali. Restano i trattini interni. La nuova verifica esclude riprese con maiuscola e, per il trattino visibile, composti attestati con trattino sulla stessa pagina senza interruzione. Un trattino lessicale isolato proprio a fine riga può essere tipograficamente indistinguibile da una sillabazione. La distinzione è prudenziale, senza garanzia linguistica universale.
- Il controllo considera l'intera estensione delle prove, dal primo glifo del contesto sinistro all'ultimo del destro. Richiede stesso run e blocco, righe orizzontali consecutive, margine del corpo compatibile anche con marcatore tabulato, interlinea coerente, glifi continui e percorso libero da separatori grafici. Esclude testo monospaziato, caratteri non risolti e superamento dei limiti esistenti di confini e grafica. Il contesto non entra nella selezione.
- La prima prova del caso 3 ha evidenziato una differenza di 4,448 pt sul primo quad dovuta a due spazi di fine riga. Per i soli nuovi recuperi si conserva la geometria degli spazi nativi usata dalla conferma live. La ripetizione ha dato scarto zero per il caso 3. Nessuna variazione al contratto delle coordinate o alla codifica PDF.

## Verifica delle copie e regressioni

Per ciascun recupero è stata aperta una copia separata nel worker, ricreato lo snapshot del replay e confrontato il risultato con quello del corpus. Sono stati eseguiti conferma live, comando nativo, ricerca per identificatore, Undo con verifica di assenza, Redo con verifica di presenza, Save As e riapertura. Una seconda lettura ha verificato tipo, testo sostitutivo ove applicabile, collegamento della motivazione con testo esatto, associazione del barrato al Caret per Replace, quad e hash dei flussi di contenuto di tutte le pagine. **9/9 PASS**, scarto massimo inferiore a 0,000007 pt rispetto ai quad previsti, limite di verifica 0,001 pt. I PDF di ingresso e gli archivi sono rimasti in sola lettura.

I replay storici su snapshot identici hanno riprodotto i record di riferimento successivi a M36.3, inclusa la geometria. M31.1 ha applicato 46/46 interventi e M36 ne ha applicati 31/31. Entrambi hanno superato Save As e riapertura.

I test in `tests/m21_review_fixtures.py` e `tests/test_review_application.py` coprono contesti sinistro, destro e bilaterale, trattino discrezionale, composti, discordanza, dati mancanti, confini grafici, blocchi, colonne, rientri, interlinea, glifi irrisolti, spazi nativi, legature, precedenza letterale, duplicazione e ambiguità residua. Insert e commenti restano fuori dal recupero.

### Comandi e risultati

PowerShell dalla radice con `$env:PYTHONUTF8=1`. I programmi diagnostici, i dati editoriali e le copie sono locali sotto `tmp/m43_2/`, ignorata da Git. Il comando iniziale va riferito alla base prima delle modifiche.

| Comando | Risultato |
|---|---|
| `.venv\Scripts\python.exe tmp/m43_2/check.py before` | 482 confronti, zero differenze dall'archivio |
| `.venv\Scripts\python.exe tmp/m43_2/quick.py` | 9 intervalli univoci |
| `.venv\Scripts\python.exe tmp/m43_2/check.py after` | 9 cambiamenti attesi, 473 record identici |
| `.venv\Scripts\python.exe tmp/m43_2/live.py 3 8 9 16 31 33 35 36 37` | 9 applicazioni isolate e salvataggi riusciti |
| `.venv\Scripts\python.exe tmp/m43_2/replay.py m31 after` | 46/46 |
| `.venv\Scripts\python.exe tmp/m43_2/replay.py m36 after` | 31/31 |
| `.venv\Scripts\python.exe tmp/m43_2/verify.py` | Confronti, conflitti tra proposte e verifiche dopo riapertura superati |
| `.venv\Scripts\python.exe -m pytest -q tests/test_review_application.py -k context_recovery` | 1 superato, 17 deselezionati |
| `.venv\Scripts\python.exe -m pytest -q tests/test_review_application.py -k "multimodal or offline_pipeline_worker or conflicts_and_duplicate or worker_rejects_changed"` | 7 superati, 11 deselezionati, incluso il precedente |
| `git diff --check` e `git diff --cached --exit-code` | PASS, indice vuoto |

### Prestazioni e limiti

Su un passaggio per versione, le 482 chiamate al localizzatore con serializzazione e confronto sono passate da 0,356 a 0,463 s complessivi, circa 0,22 ms in più per proposta in media. La preparazione dei matcher per pagina è passata da 37,31 a 38,82 s. Sono misure indicative, con matcher condiviso per pagina e senza IPC. Il costo aggiuntivo della seconda ricerca e del controllo grafico riguarda solo le disambiguazioni fallite idonee. Il campione non misura la latenza interattiva né isola la variabilità della macchina.

AT-LOC-01..03 sono riferimenti diagnostici. Gate completi, suite completa e collaudi Adobe **NOT RUN**. Nessuna chiamata API, automazione desktop, build o pubblicazione. Revisione indipendente ancora da eseguire prima del consolidamento.
