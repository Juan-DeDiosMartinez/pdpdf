# M42.1 — Candidata Windows x64 pdpdf v0.22.0

## Consolidamento e provenienza

| Commit | Contenuto |
| --- | --- |
| `640afb3` | Redesign della finestra principale, M41.1–M41.1e. |
| `5bee1e4` | Finestre operative, menu e rimozione del filetto, M41.2–M41.2a. |
| `e150338` | Solo prompt multimodale aggiornato dall’utente. |
| `12d17db45c076a1314e5629af49bdd1d54dbbbd1` | Versione, documentazione e metadati. Commit compilato. |

L’utente ha confermato il collaudo di M41.1e all’avvio di M41.2, quello
di M41.2 all’avvio di M41.2a e l’approvazione del redesign completo
all’avvio di M42.1. Queste conferme riguardano il checkout di sviluppo.
I test mirati precedenti hanno dato 217 passati per M41.1, seguiti
da 33, 21, 19, 18 e 12 nei rispettivi interventi M41.1a–M41.1e.
M41.2 ha dato 29 passati e M41.2a un passaggio mirato. Gli esiti
precedenti non si sommano ai test della candidata.

Il prompt multimodale ha SHA-256
`fce814e3c5793b2a5c6c762365d0d2a9eaa26a509d646d531618759fe6576b4f`.
Il confronto con il blob Git conserva i byte ricevuti. Il prompt
testuale mantiene SHA-256
`65463ca2de6fed94facfd6625719d9cdd55499f252a01bc3bf3374888ab6f872`.
Il diff rispetto al consolidamento M41.1 conferma che il contratto
JSON, il motore PDF e i localizzatori sono invariati. I rapporti
locali M36 e M37 sono rimasti fuori dai commit.

## Verifiche rieseguite

- **106 test mirati passati, 53 deselezionati**. Packaging, risorse,
  archivi sorgente, localizzazione, trasporto e pianificazione della
  revisione con fixture e verifica del consenso bilingue.
- **Cataloghi italiani e inglesi** verificati tramite estrazione e
  ricompilazione riproducibili.
- **Caricamento del prompt** verificato separatamente attraverso il
  registro del profilo multimodale e il costruttore della richiesta.
  Confermati gli ampliamenti linguistici e lo schema JSON strict.
  La verifica è locale e non usa il trasporto HTTP.

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -B packaging/translations.py check
& '.\.venv\Scripts\python.exe' -B -m pytest -q --tb=short tests/test_packaging_environment.py tests/test_packaging_resources.py tests/test_windows_source_archives.py tests/test_localization.py tests/test_review_transport.py tests/test_review_jobs.py tests/test_ui_localization.py -k 'not test_ui_localization or review_consent_status_and_exact_cost'
~~~

## Procedura di packaging

Export Git del commit esatto in `tmp/m42_1/input/app`, ambiente virtuale
isolato e dipendenze fissate copiate dalla cache locale con controllo
dei RECORD. Il driver usa `packaging/windows/build.ps1 -Mode Windowed
-DistributionCandidate -SystemVCRuntime`. Driver, log e ricevute locali
sono in `tmp/m42_1`.

Tree compilato `686ec1684741285869ca7fb0ec6a473020ffc662`. SHA-256
dell’export applicativo
`c82533c18dcc2d32b8d3360e1b87d93a00efdc5dde2675a5cfae351da829db8e`.

~~~powershell
& '.\.venv\Scripts\python.exe' -B tmp/m42_1/preserve.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tmp/m42_1/build_candidate.ps1
& '.\tmp\m42_1\input\app\.venv\Scripts\python.exe' -I -B tmp/m42_1/verify_candidate.py
~~~

## Artefatti e verifica statica

Directory `dist/windows/v0.22.0-rc/`. Eseguibile estratto
`dist/windows/v0.22.0-rc/pdpdf/pdpdf.exe`.

| Artefatto | Byte | SHA-256 |
| --- | ---: | --- |
| `pdpdf-0.22.0-windows-x64.zip` | 63.378.167 | `6f6481ad27a499873c1167472179dfa8942ea41149f79d040733db27755ff3e4` |
| `pdpdf-0.22.0-windows-x64-sources.zip` | 273.460.838 | `fdd9e78da008f35191d64a261cec8b7efef4856d89678eb84c8f3d02cee8aa17` |
| `SHA256SUMS.txt` | 198 | `28efc52e149ab3f88c2dd351017084018d07fae6dd095924829d78ca330979b8` |
| `BUNDLE-INVENTORY.txt` | 22.572 | `f25af340e44423ef1e87428207ba1ace62d7aaec66bbfb085eb08576f40af0cb` |
| `RELEASE-ASSETS.json` | 639 | `3bf99e68a108b571ff987900471ef8805e8385db58860fa8cfecd65e598f8e4a` |
| `pdpdf/pdpdf.exe` | 8.777.342 | `3ec43e710c55f1bd46ab8e0b3b8f9905359be8b440eb17c451a89d7d8793ee10` |

**AT-RC-01 — PASS.**

- **PE.** AMD64 PE32+ con sottosistema Windows GUI, FileVersion e
  ProductVersion 0.22.0, versione numerica 0.22.0.0 e sette frame icona
  verificati contro l’ICO. La candidata è priva di firma e richiede
  il CRT Microsoft Visual C++ x64 di sistema.
- **Risorse.** Verificati 24 file, inclusi marchi chiari e scuri, font
  con licenze, quattro glifi delle scrollbar, cataloghi pdpdf e i
  due prompt. Il bundle contiene 98 QM, inclusi i cataloghi Qt base
  per italiano e inglese.
- **Provenienza e integrità.** CRC, percorsi e hash delle voci verificati
  alla riapertura di entrambi gli ZIP. L’export di 593 file coincide
  con quello rigenerato dal commit. Verificati i dieci archivi upstream
  e il bytecode di 152 moduli applicativi rispetto alle sorgenti.
- **Dipendenze e licenze.** Verificati 47 DLL/PYD x64, 45 import di
  sistema, 22 file di licenza, testo AGPL e avvisi. Il portabile
  estratto contiene 197 file per 141.261.873 byte.
- **Riservatezza e conservazione.** La scansione di sorgenti, bundle
  e bytecode non ha trovato credenziali effettive o PDF privati.
  Sono presenti la fixture Adobe pubblica e il token fittizio di un
  test offline. Hash invariati per 1.502 file di distribuzioni
  precedenti, 54 di build precedenti e 376 delle installazioni
  stabili pdpdf e fuPDF.

## Checklist per il collaudo manuale

- Confrontare lo SHA-256 dello ZIP, estrarlo in una directory di prova
  separata e lasciare `_internal` accanto a `pdpdf.exe`. Verificare
  icona, marchio e versione v0.22.0 all’avvio.
- Provare offline apertura da menu e da argomento, percorso Unicode,
  schede, zoom, ricerca, palette, scrollbar e barra di stato. Cambiare
  lingua e riavviare. Controllare i dialoghi operativi in italiano e inglese.
- Su copie di PDF sintetici, provare annotazioni, Salva, Salva con nome e
  derivazione dalla stessa scheda secondo AT-M38-05.
- Aprire la configurazione dei due profili della revisione e verificare
  testi di consenso e opzioni di lingua. Chiudere senza avviare richieste.

Durante M42.1 l’eseguibile compilato non è stato avviato. All’avvio di
M42.2 l’utente ha confermato il PASS del collaudo manuale complessivo
della candidata Windows x64 associata al commit indicato sopra.
