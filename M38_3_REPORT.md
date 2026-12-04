# M38.3 — Compatibilità e continuità dei dati dopo il rebranding

## Consolidamento e approvazione

| Riferimento | Commit |
| --- | --- |
| fuPDF v0.20.2, sorgenti della candidata pre-rebranding | `19dbd67597eed92e338bcec6f252554491ab44a3` |
| M38.2 e M38.2a, consolidati in un commit locale | `8c8824a115695ea2bfa161924a48f90021f5718b` |

L’utente ha approvato la nuova identità grafica, i colori e le proporzioni del wordmark, la schermata iniziale e la corretta visualizzazione dell’icona sulla taskbar in entrambi i monitor. L’approvazione è dell’utente. M38.3 non ha ripetuto queste prove desktop. [Audit M38.1](M38_1_REPORT.md) · [Rebranding M38.2](M38_2_REPORT.md) · [Icona Windows M38.2a](M38_2A_REPORT.md)

Il commit di consolidamento include l’audit sanitizzato e le modifiche già approvate. Il confronto con `19dbd67` non mostra differenze nei motori PDF e revisione, nel dominio dei comandi o nel backend credenziali. Al termine di M38.3 il report era nel working tree con indice vuoto. I report locali `M36_1_REPORT.md` e `M37_3A_REPORT.md` sono rimasti intatti.

In M38.4 l’utente ha approvato gli esiti di compatibilità bidirezionale e
continuità dei dati documentati qui. La derivazione immediatamente dopo il
salvataggio, nella stessa sessione, resta obbligatoria per la candidata
v0.21.0.

## Compatibilità PDF bidirezionale

La prova usa i sorgenti fuPDF esportati con `git archive` da `19dbd67` e i sorgenti pdpdf del commit consolidato, in processi distinti. Riusa la fixture sintetica di tre pagine M19.2, i comandi applicativi e il worker reale. I percorsi di prova includono spazi e Unicode. Le annotazioni e il contenuto sono ispezionati con le fixture esistenti in processi separati dal processo Qt.

| Controllo | fuPDF scrive → pdpdf riapre e opera | pdpdf scrive → fuPDF riapre e opera |
| --- | --- | --- |
| Riconoscimento delle tre correzioni Delete, Insert, Replace e delle motivazioni, delle quattro annotazioni manuali (Pen, Highlight, FreeText, Callout) e della nota nativa standalone | PASS | PASS |
| Modifica supportata su annotazione importata | PASS, spostamento FreeText, undo/redo e Save As. Un solo oggetto annotazione cambia, con la geometria attesa e autore originale. | PASS, stessa sequenza. |
| Cancellazione dei tre gruppi di correzione, undo/redo e salvataggio | PASS, confrontato l’inventario dopo undo, verificata l’assenza del marcatore e dei gruppi nel PDF salvato dopo redo, ripristinati i gruppi con undo e Save. | PASS, stessa sequenza. |
| Riapertura del file salvato e derivazione dal PDF riaperto | PASS, estrazione delle tre pagine dal file con gruppi ripristinati e riapertura del derivato. | PASS, stessa sequenza. |
| Integrità | PASS, `/fuPDFCorrection` v1, identità `/NM`, relazioni `/IRT` e `/RT`, popup, testo Unicode delle motivazioni, autori, geometrie e oggetti non interessati dalla modifica. Origine annotata invariata byte per byte. | PASS, stessi controlli. Questa direzione conserva l’autore `pdpdf` quando il file viene aperto da fuPDF. |

Entrambe le fixture annotate contengono 20 oggetti nativi, inclusi popup, membri del gruppo Replace e risposte. Sono stati confrontati testo, hash degli stream, geometria e raster del contenuto di pagina, escludendo le annotazioni in un’istanza di sola verifica in memoria. Sui PDF sintetici con FreeText, l’estrazione predefinita e il confronto raster diretto mostravano differenze già nella baseline fuPDF. Il confronto isolato, rimuovendo `/Annots` solo nella copia in memoria, ha confermato l’identità del contenuto sottostante. Nessuna riscrittura dei PDF usati come sorgenti della prova.

**Limite già presente.** Il profilo delle correzioni gestite importate permette la cancellazione del gruppo, con ripristino tramite undo. L’editing in-place del testo della correzione o della sua motivazione non è esposto da queste versioni. La modifica diretta provata è quella di una FreeText importata. Il testo del commento standalone è stato riconosciuto e preservato. Le operazioni usano le capacità esistenti senza estenderle.

## Continuità dei dati locali

| Controllo sintetico | Esito |
| --- | --- |
| Radice `%LOCALAPPDATA%\fuPDF\review-jobs` e manifest v1 | **PASS.** fuPDF ha creato job concluso, parziale e interrotto. pdpdf ha ricostruito stato e report, confrontando i report pubblicati dove presenti e rispettando lo stato incerto delle richieste interrotte. fuPDF ha quindi letto il job aggiunto da pdpdf nella stessa radice. La verifica riguarda i file del ledger, senza ripresa di snapshot chiusi. |
| Assenza di migrazione, duplicazione o perdita | **PASS.** Inventario e SHA-256 dei file storici invariati prima e dopo l’accesso da pdpdf e la successiva lettura da fuPDF. Le sole nuove voci nel profilo sintetico sono il job intenzionalmente creato nella radice storica e il nuovo log. Nessuna seconda radice `review-jobs`. |
| Credenziale `fuPDF/OpenAI` | **PASS.** Due adapter delle rispettive versioni hanno condiviso un backend in memoria. Scrittura con fuPDF, lettura e sostituzione con pdpdf, rilettura con fuPDF, cancellazione con pdpdf e assenza confermata da entrambi. Ulteriori **7 test per versione** del vault simulato, inclusi errori e cancellazione idempotente. Il vault reale e la chiave reale dell’utente non sono stati aperti. |
| Log | **PASS.** Vecchio log sotto `%LOCALAPPDATA%\fuPDF\logs` intatto. Nuovo percorso `%LOCALAPPDATA%\pdpdf\logs` e ripiego `%TEMP%\pdpdf\logs` con AppData sintetico indisponibile. |

## Risultati e riproduzione delle verifiche mirate

| Verifica | Esito |
| --- | --- |
| AT-M38-03, AT-EDIT-01–04 e parte pertinente di AT-DERIVE-02 | **PASS nei casi incrociati da sorgente.** Due generazioni, due sequenze di modifica/salvataggio e due estrazioni da riapertura. |
| AT-M38-04 | **PASS** con profilo sintetico e backend credenziali simulato. |
| AT-M38-05 | **NOT RUN.** Procedura predisposta per la candidata definitiva. |
| Igiene Git | `git diff --check` e `git diff --cached --exit-code` superati. Nessun commit M38.3, push o release. |

Il driver locale è `tmp/m38_3/check_continuity.py`. Riusa `tests.m192_helpers`, `tests.test_motivated_corrections_m192`, `tests.test_save_m15` e le richieste da `tests.test_derived_documents`. Il test del vault condiviso è `tmp/m38_3/check_shared_credential.py`. Driver, copie PDF e profilo sintetico restano nella directory temporanea ignorata da Git. Gli script vanno rieseguiti con directory di prova nuove. I test automatizzati hanno usato `QT_QPA_PLATFORM=offscreen` e non hanno mostrato o pilotato finestre desktop.

```powershell
# La root corrente è il checkout pdpdf. Per ogni fase, eseguire il driver
# dalla root dei sorgenti indicati, con PYTHONPATH impostato a "<checkout>;<checkout>/src".
# Usare la stessa .venv del checkout pdpdf e TEMP/TMP sotto tmp/m38_3.
git archive --format=zip --output=tmp/m38_3/fuPDF-19dbd67.zip 19dbd67
Expand-Archive -LiteralPath 'tmp/m38_3/fuPDF-19dbd67.zip' -DestinationPath 'tmp/m38_3/fuPDF-src'
```

| Checkout corrente | Argomenti per `python -B <root-pdpdf>/tmp/m38_3/check_continuity.py` |
| --- | --- |
| fuPDF, poi pdpdf | `seed "<prova-da-fuPDF>" fuPDF fuPDF`, poi `edit "<prova-da-fuPDF>" pdpdf fuPDF` e `derive "<prova-da-fuPDF>" pdpdf fuPDF` |
| pdpdf, poi fuPDF | `seed "<prova-da-pdpdf>" pdpdf pdpdf`, poi `edit "<prova-da-pdpdf>" fuPDF pdpdf` e `derive "<prova-da-pdpdf>" fuPDF pdpdf` |
| fuPDF → pdpdf → fuPDF | `local-seed "<profilo>" fuPDF fuPDF` → `local-edit "<profilo>" pdpdf fuPDF` → `local-verify "<profilo>" fuPDF fuPDF` |

In ciascun checkout, `python -B -m pytest -q -p no:cacheprovider -p tests.pytest_no_pdf_engine tests/test_windows_credentials.py` ha dato 7 passati. Dal checkout pdpdf, `python -B tmp/m38_3/check_shared_credential.py` ha superato la verifica incrociata col backend in memoria.

Il primo tentativo del driver ha usato una nota da 20 punti, poi corretta all’impronta prescritta di 16. Il confronto di contenuto è stato corretto come descritto sopra. La richiesta IPC di derivazione del primo driver subito dopo Save ha incontrato una risposta non corrispondente e un avviso di preflight in entrambe le versioni. La verifica conclusiva ha riaperto il file ripristinato, atteso l’inventario e atteso la risposta della richiesta specifica. La derivazione immediatamente dopo Save da una GUI Windows resta un caso della qualifica della candidata.

## Procedura Windows per la candidata v0.21.0

**Da eseguire durante la qualificazione della candidata.** Preparare un paio di PDF sintetici e annotare quale applicazione apre oggi i PDF. Chiudere fuPDF e pdpdf prima dello scambio, e usare copie separate se si confrontano le due app contemporaneamente.

1. Verificare hash e provenienza dello ZIP autorizzato di pdpdf v0.21.0. Estrarre il bundle in `C:\pdpdf\stable` come directory nuova, con `pdpdf.exe` e la sua `_internal` nella stessa cartella. Conservare l’installazione stabile fuPDF, il suo eseguibile e il collegamento precedente durante la qualifica.
2. Creare sul desktop `pdpdf.lnk` con destinazione `C:\pdpdf\stable\pdpdf.exe`, directory di avvio `C:\pdpdf\stable` e icona dell’eseguibile. Provare l’avvio diretto e dal collegamento. In una normale PowerShell, passare un PDF con nome e percorso Unicode e con spazi, per esempio `& 'C:\pdpdf\stable\pdpdf.exe' 'C:\QA pdpdf\Bozze città\Prova 日本語.pdf'`. Provare anche «Apri con» da Esplora file, selezionando il nuovo eseguibile, e verificare che si apra il PDF esatto.
3. Per rendere pdpdf il gestore predefinito, scegliere manualmente `.pdf` in **Impostazioni → App → App predefinite** e selezionare pdpdf. Confermare con doppio clic su un PDF sintetico. Se si vuole mantenere il gestore esistente, usare «Apri con» per la singola apertura. [Microsoft Support, app predefinite in Windows](https://support.microsoft.com/en-us/windows/apps/change-default-apps-in-windows)
4. Sul profilo di qualifica, verificare l’accesso alla radice degli archivi, la posizione dei log e il funzionamento dell’app in modalità offline. Per il vault usare un profilo di prova e valori sintetici o controllare solamente che l’app riconosca lo stato della credenziale, evitando operazioni sul segreto reale. Verificare in particolare Save seguito da derivazione nella stessa sessione, oltre alla derivazione dopo riapertura.
5. Se occorre tornare indietro, chiudere pdpdf e i worker, avviare fuPDF dal collegamento e dalla directory precedenti e, se il predefinito era stato cambiato, ripristinare il gestore annotato tramite Impostazioni. Lasciare in sede archivio e credenziale condivisi, e mantenere i due insiemi di log separati. Riaprire le copie salvate nel collaudo con fuPDF e confermare la disponibilità delle motivazioni. Le due installazioni restano distinte fino alla decisione sul ritiro della precedente.

## Verifiche rimandate

**NOT RUN in M38.3** per installazione e rollback reali, associazioni e shortcut Windows, qualifica del bundle v0.21.0 e dell’EXE su Windows pulito, suite completa, chiamate API reali e verifiche Adobe Acrobat/InDesign. Registro, collegamenti, installazione stabile e remote GitHub sono rimasti intatti. Internazionalizzazione, rinomina GitHub e pubblicazione restano attività separate.
