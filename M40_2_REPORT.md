# M40.2 — Candidata pdpdf v0.21.0 per Windows x64

**6 dicembre 2026 · Portabile, Windowed, CRT Microsoft di sistema**

## Commit e risultati precedenti

| Commit locale | Contenuto |
| --- | --- |
| `3215c77` | Consolidamento dedicato di M40.1a, con fixture linguistiche isolate e regressioni corrette. |
| `8d9458c` | Versione 0.21.0, risorse PE, documentazione della candidata e verifica dei cataloghi applicativi nel gate portabile. |
| `78cced9bd3160f4bfd234c9a2fcf01eaa3551ec1` | Commit compilato, con i byte originali dei prompt nei blob Git. Tree `b3543421c2ba0af3c02a104a824dde69ae5e6486`. |

La suite strict completa di M40.1, eseguita dall’utente, ha riportato
**1.822 passati, 2 falliti e 1 skip storico**. Tutti i **37 test del
motore PDF** sono passati. In M40.1a i due casi corretti sono poi passati
in italiano e inglese. La prima selezione mirata ha rilevato anche la
vecchia aspettativa del contatore pagine. Dopo la correzione, la
riesecuzione finale di M40.1a ha riportato **8 passati**, con **3 ulteriori
controlli mirati passati** in un comando separato. La suite completa
successiva alle correzioni rimane da eseguire. [Rapporto M40.1](M40_1_REPORT.md)

## Build e sorgenti

Build da un export Git esatto del commit indicato, con
CPython 3.14.10 x64, PyInstaller 6.22.3, PySide6/Qt 6.11.2 e PyMuPDF
1.28.2. L’ambiente virtuale separato riusa i pacchetti fissati della
cache locale, verificati sui rispettivi `RECORD`, con installazione
offline e `pip check`. I dieci archivi sorgente upstream sono verificati
contro il manifest versionato. L’archivio applicativo compilato ha
SHA-256 `42ba8fa435cac008c3ba91a9575f4beda5074af65ef502a2f41d2a4236c43ba8`.

La configurazione Git precedente convertiva i fine riga CRLF dei prompt
in LF nei blob. Gli attributi applicati in M40.2 preservano i fine riga
approvati anche negli export del repository. Il confronto ignorando i
fine riga conferma che il testo è identico al commit M40.1a.

| Prompt | SHA-256 approvato |
| --- | --- |
| `prompt.txt` | `7d134cb14248b57f0f677565872b5278d32ec4c67508f0f9d458a4f9eb476512` |
| `textual_prompt.txt` | `65463ca2de6fed94facfd6625719d9cdd55499f252a01bc3bf3374888ab6f872` |

Comandi dalla radice del checkout. I driver di lavoro, log e ricevute
locali sono in `tmp/m40_2`.

```powershell
& .\.venv\Scripts\python.exe -B tmp/m40_2/preserve.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tmp/m40_2/build_candidate.ps1
& .\tmp\m40_2\input\app\.venv\Scripts\python.exe -I -B tmp/m40_2/verify_candidate.py
```

Il driver invoca `packaging/windows/build.ps1 -Mode Windowed
-DistributionCandidate -SystemVCRuntime` nella copia isolata.

## Artefatti

Directory locale `dist/windows/v0.21.0-rc/`. L’eseguibile estratto è
`dist/windows/v0.21.0-rc/pdpdf/pdpdf.exe`.

| Artefatto | Byte | SHA-256 |
| --- | ---: | --- |
| [pdpdf-0.21.0-windows-x64.zip](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/download/v0.21.0/pdpdf-0.21.0-windows-x64.zip) | 63.271.200 | `871516c80387de268482c4b8040140a0782b74ffd159bb84788cf55ab16a7294` |
| [pdpdf-0.21.0-windows-x64-sources.zip](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/download/v0.21.0/pdpdf-0.21.0-windows-x64-sources.zip) | 273.330.122 | `50b50c66ddd087599d0ddb42224d793aa1746330298795a5fd3460dace029cb9` |
| [BUNDLE-INVENTORY.txt](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/download/v0.21.0/BUNDLE-INVENTORY.txt) | 21.653 | `c3c261a6f05636e0f334a208a3b89751a1e68fc3a3e2a6869b18c859bf8d68b3` |
| [SHA256SUMS.txt](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/download/v0.21.0/SHA256SUMS.txt) | 198 | `ce316e5ffe5b2e29d7fbfda81fa375b75823cad6204d5af7d05462aee86c6468` |
| [RELEASE-ASSETS.json](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/download/v0.21.0/RELEASE-ASSETS.json) | 639 | `12aec8719dc1ace0ac8ef6807a88e13ad0e511cff7b156ef263f781a00143b89` |
| `pdpdf.exe` | 8.756.284 | `c13bdd354b79e4f3cc36911fc06911ea5ffeb3f1624081575ba4f9a6df195164` |

Il bundle estratto contiene **190 file, 141.157.367 byte**. Lo ZIP
sorgenti contiene l’export Git con **569 file**, la ricevuta
`RELEASE-SOURCE.json`, dieci archivi upstream e il relativo inventario.

## Verifiche statiche

**AT-RC-01 — PASS.**

| Ambito | Risultato |
| --- | --- |
| PE, icona e identità | PE32+ AMD64, sottosistema GUI, `FileVersion` e `ProductVersion` 0.21.0, versione numerica 0.21.0.0, nome originale `pdpdf.exe` e nome prodotto `pdpdf`. Le sette risorse icona corrispondono al file ICO approvato. |
| Cataloghi, grafica e prompt | 98 QM, di cui 96 upstream Qt. Presenti `qtbase_it.qm`, `qtbase_en.qm`, `pdpdf_it.qm` e `pdpdf_en.qm`. I due QM applicativi, i due prompt, logo, wordmark, icona e font corrispondono ai file sorgente. Per i prompt coincidono anche entrambi gli SHA-256 approvati. |
| Dipendenze e licenze | 47 DLL/PYD x64 identiche alle corrispondenti dipendenze della candidata v0.20.1 e alle fonti di provenienza registrate. Controllati 45 import di DLL di sistema. Verificati 22 file di licenza delle dipendenze, il testo AGPL, avvisi Windows, privacy e sicurezza. |
| ZIP e provenienza | Entrambi gli ZIP sono stati riaperti e verificati per CRC, percorsi univoci e assenza di link. Gli hash delle singole voci coincidono con i file di origine. L’export sorgenti è stato rigenerato dal commit con SHA-256 identico. Il confronto tra bytecode distribuito e sorgenti ha verificato 150 moduli applicativi. |
| Riservatezza | La scansione dei file distribuiti e degli archivi interni, incluso il bytecode decompresso, non ha rilevato credenziali effettive, documenti privati, archivi di revisione o diagnostica. Nei sorgenti sono presenti la fixture PDF Adobe pubblica e il token fittizio di un test offline. |
| Repository e retrocompatibilità | Il `pyproject.toml` nel bundle e il remote `origin` concordano su `Juan-DeDiosMartinez/pdpdf`. Conservati `/fuPDFCorrection`, `fuPDF/OpenAI`, `%LOCALAPPDATA%\fuPDF\review-jobs` e le variabili `FUPDF_*` usate da build e test. |
| Distribuzioni precedenti | Hash invariati per 1.307 file delle distribuzioni precedenti, 54 file di build precedenti e 186 file dell’installazione stabile. |

## Test automatici mirati

**33 passati, 3 deselezionati**. Le tre esclusioni riguardano verifiche
UI. I due cataloghi applicativi passano l’estrazione e la ricompilazione
riproducibili di Qt Linguist. `git diff --check` superato.

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& .\.venv\Scripts\python.exe -B packaging/translations.py check
& .\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine `
  tests/test_packaging_environment.py tests/test_packaging_resources.py tests/test_windows_source_archives.py `
  -k 'not resources_and_branding_ignore_current_directory and not welcome_version_comes_from_source_and_portable_project and not global_window_icon_keeps_square_pixmaps_across_dpi'
```

## Checklist per il collaudo manuale

**AT-RC-02–04, AT-I18N-09 sulla candidata e AT-M38-05 — PASS confermato dall’utente all’avvio di M40.3.**
Usare PDF sintetici, una cartella di prova esterna al checkout e un
profilo Windows separato. La candidata è priva di firma e richiede il
Microsoft Visual C++ Redistributable x64 v14 di sistema. Seguire le
[istruzioni Windows](packaging/windows/WINDOWS-PORTABLE.md).

1. Confrontare lo SHA-256 dello ZIP, estrarlo in una nuova cartella e
   lasciare `_internal` accanto a `pdpdf.exe`. Avviare dalla cartella
   estratta e verificare versione **v0.21.0**, marchio e icona.
2. Provare avvio offline, apertura da **File** e da argomento, percorso
   Unicode, due schede indipendenti, rendering, ricerca, zoom, chiusura
   delle schede e isolamento dei worker. Provare **Automatico**,
   **Italiano** ed **English** con riavvio, verificando UI e testi Qt
   standard. I selettori nativi seguono la lingua di Windows.
3. Creare un’annotazione e una correzione nativa, quindi salvare e riaprire
   una copia. Verificare contenuto di pagina, tipo nativo, relazioni,
   geometrie, autore e motivazioni. Le verifiche Adobe applicabili si
   registrano separatamente.
4. **AT-M38-05.** Aprire un PDF sintetico con correzioni native e
   motivazioni. Modificare un’annotazione e usare **Salva**. Appena il
   salvataggio termina, dalla stessa scheda, usare **Dividi ed estrai
   pagine…** senza riaprire il PDF. Nel derivato verificare la revisione
   appena salvata, l’annotazione modificata, le correzioni, le motivazioni,
   la geometria e il contenuto. Verificare che la derivazione lasci
   intatto il PDF salvato. Ripetere dopo **Salva con nome** e controllare
   anche il nome suggerito dell’estratto in entrambe le lingue.
5. Aprire **Revisione con IA…** e passare tra i due profili. Verificare
   consenso, costi e le tre scelte della lingua delle motivazioni nelle
   due lingue dell’interfaccia. Chiudere senza premere **Avvia revisione**.

Il collaudo della candidata è distinto dai PASS manuali già registrati
per M39. L’utente ha approvato la pubblicazione degli stessi artefatti.

L’EXE candidato non è stato avviato. Suite completa, automazione desktop,
chiamate API, push, merge, tag e pubblicazione sono **NOT RUN**.
Al termine di M40.2 l’indice Git era vuoto e HEAD puntava al commit
compilato. Questo rapporto documenta lo snapshot di build separatamente.
