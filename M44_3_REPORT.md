# M44.3 — Candidata Windows x64 pdpdf v0.22.1

## Consolidamento

Ramo locale `codex/m44-3-v0.22.1`. I commit di M43.2 e M43.3 erano già presenti.
M43.1 è servita come evidenza dell’audit storico.

| Commit | Intervento |
| --- | --- |
| `c3243f5` | M43.2, localizzazione multimodale e sillabazioni. |
| `661239e` | M43.3, istruzioni ed esempi Insert nel prompt multimodale. |
| `5f3508e` | M43.4, nomi di file a capo e conflitti tra correzioni su righe adiacenti. |
| `44eae61` | M43.5, contrasto nel pannello Annotazioni, nelle selezioni e nei dialoghi. |
| `a981c2a` | M43.6 e M44.1a, adattamento di caselle e Callout e rifiuto del ridimensionamento che taglierebbe il testo. |
| `4906bb2` | M44.2a, aggiornamento del catalogo italiano e regressioni strict corrette. |
| `fcd44782eb101b6fe23560bed250d9e41c495ec1` | M44.3, versione, metadati e documentazione. Commit compilato. |

Tree compilato `2256c6ae1fb6c35846919c0c8bc734898a0a798a`.
SHA-256 dell’export applicativo
`ae6de7ab5534ae27e20fec805910045aceded903924033e03b2784ed6eca032d`.

Le note di rilascio sono in italiano e inglese. I collegamenti dei README
continuano a offrire la v0.22.0 pubblicata e rimandano alle note locali
della candidata. I rapporti locali non versionati sono stati conservati
fuori dall’export, compresi M36.1 e M37.3a. Il catalogo sorgente inglese
locale coincide byte per byte con il blob Git. [Note di rilascio](RELEASE_NOTES_0_22_1.md)

## Evidenze precedenti

- **PASS manuale** confermato dall’utente per M43.5, M43.6 e M44.1a
  sul checkout di sviluppo. M44.1 aveva riprodotto due casi di testo
  tagliato nel ridimensionamento manuale. M44.1a li ha risolti e ha
  verificato salvataggio e riapertura di casella e Callout.
- **Suite strict pre-M44.2a** comunicata dall’utente con **1.854 passati,
  4 falliti e 1 skip storico**. Il gruppo ordinario ha dato 1.815 passati,
  4 falliti e 1 skip. Tutti i 39 casi PDF engine sono passati.
- **M44.2a** ha riprodotto e superato tutti e quattro i fallimenti.
  Sono passate anche **95 regressioni mirate** con 24 deselezionati e
  **20 verifiche grafiche** offscreen, cinque per scala al 100%, 125%,
  150% e 200%. Le selezioni si sovrappongono.
- **Suite strict completa dopo M44.2a — NOT RUN.**

## Verifiche M44.3

I test sono stati eseguiti dalla radice con Qt offscreen e un profilo
locale dedicato. Il comando esatto dei test mirati è riportato sotto.
La build usa CPython 3.14.10 x64 e un venv isolato, con le dipendenze
fissate verificate contro i RECORD e installazione offline.

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
$env:LOCALAPPDATA = Join-Path $PWD 'tmp/m44_3/test-profile'
$env:PYTEST_ADDOPTS = $null
& .\.venv\Scripts\python.exe -B packaging/translations.py check
& .\.venv\Scripts\python.exe -B -m pytest -q --tb=short -p tests.pytest_no_pdf_engine tests/test_packaging_bootstrap.py tests/test_packaging_environment.py tests/test_packaging_resources.py tests/test_windows_source_archives.py
git diff --check 073b668..fcd4478
```

- **48 test di packaging passati** in 2,43 s.
- **Linguist PASS**. Italiano con 438 traduzioni complete, inglese con 7 plurali
  con fallback al testo sorgente per le altre 431 stringhe.
- **Diff Git PASS**. Le modifiche funzionali e grafiche sono quelle
  consolidate dalle milestone precedenti.

Il driver locale riprende la procedura M42.1. Usa
`packaging/windows/build.ps1 -Mode Windowed -DistributionCandidate -SystemVCRuntime`
dalla cartella estratta. Driver, log diagnostici e inventario di provenienza
interno restano nella directory ignorata `tmp/m44_3`.

```powershell
& .\.venv\Scripts\python.exe -I -B tmp/m44_3/preserve.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tmp/m44_3/build_candidate.ps1
& .\tmp\m44_3\input\app\.venv\Scripts\python.exe -I -B tmp/m44_3/verify_candidate.py
```

## Artefatti e accettazione statica

Directory `dist/windows/v0.22.1-rc/`. Il portabile estratto si trova
in `pdpdf/` e contiene 197 file per 141.283.109 byte.

| Artefatto | Byte | SHA-256 |
| --- | ---: | --- |
| `pdpdf-0.22.1-windows-x64.zip` | 63.396.754 | `8ba8cb9903b364088c3bb308af2955b1958976a6fbff698257568ea905d9be51` |
| `pdpdf-0.22.1-windows-x64-sources.zip` | 273.492.459 | `0c88a684bf94af4c6a38eff1d786e2aa84444b2f05cad38921a3da8dbad1126f` |
| `SHA256SUMS.txt` | 198 | `89cbb03dc902a193a9ca4c5e3e117806491f988efd800c90f43ccb3d664d77c9` |
| `BUNDLE-INVENTORY.txt` | 22.572 | `7d40e67e8dae170fdce9a47dc442308c67be6bd55c2642d4c360e641a554e02c` |
| `pdpdf/pdpdf.exe` | 8.796.452 | `dc3371d1a0084fb1685fd7a7af16b7178684e3b4f5bdc520b0f012b0d7f64e6a` |

**AT-RC-01 — PASS.**

- **PE** AMD64 PE32+, sottosistema Windows GUI, identità pdpdf,
  FileVersion e ProductVersion 0.22.1, versione numerica 0.22.1.0.
  Tutti e sette i frame dell’icona PE coincidono con l’ICO. L’EXE è
  privo di firma e usa il CRT Microsoft Visual C++ x64 di sistema.
- **Risorse** verificate su 24 file, inclusi marchi, otto font,
  licenze dei font, glifi e cataloghi applicativi IT/EN. Inclusi 98
  QM con i cataloghi Qt base italiano e inglese. Entrambi i prompt
  coincidono byte per byte con le sorgenti. SHA-256 multimodale
  `c075b329506ee88df0870e287c37c65f3cbe7dc24fe34a8a610fc07501dbbed3`
  e testuale
  `65463ca2de6fed94facfd6625719d9cdd55499f252a01bc3bf3374888ab6f872`.
- **Dipendenze e licenze** verificate su 47 DLL/PYD x64, 45 import di
  sistema, 22 file di licenza, testo AGPL e avvisi. Preflight,
  provenienza nativa, contenuto portabile e `pip check` riusciti.
- **Integrità e corrispondenza** verificate alla riapertura di entrambi gli
  ZIP con CRC, unicità e sicurezza dei percorsi e hash delle singole voci.
  L’export di 601 file coincide con quello rigenerato dal commit. Il
  bytecode di 153 moduli applicativi coincide con la compilazione delle
  sorgenti estratte. Verificati i dieci archivi upstream e la ricevuta
  `RELEASE-SOURCE.json`, SHA-256
  `3174fbe2274abad55bde02bf961cc154f70863280c4dd7da94540a3f35d4f9f8`.
- **Riservatezza** verificata su sorgenti, bundle e bytecode decompresso.
  I controlli non hanno rilevato documenti editoriali privati,
  archivi dei job, credenziali effettive, percorsi del profilo personale
  o diagnostica riservata. Nell’export sono presenti la fixture Adobe
  pubblica e il token fittizio di un test offline.
- **Conservazione** verificata prima e dopo il packaging. SHA-256
  invariati per 1.704 file di distribuzioni precedenti, 54 di build
  precedenti, 197 dello stabile pdpdf v0.22.0, 190 del suo backup e
  186 dello stabile storico fuPDF. Al primo controllo il verificatore
  puntava al nome del backup sbagliato. La ripetizione con il percorso
  corretto ha usato la baseline originale.

## Checklist per il collaudo manuale

- [ ] Verificare lo SHA-256 dello ZIP binario. Estrarlo in una directory di
  prova separata, con `_internal` accanto a `pdpdf.exe`. Avviare offline su
  Windows x64 con il CRT Microsoft di sistema. Verificare icona, versione
  0.22.1, avvio senza console, apertura da un percorso Unicode, rendering e
  chiusura del worker con la scheda.
- [ ] Provare italiano e inglese con riavvio a valle del cambio lingua.
  Controllare il pannello Annotazioni, le selezioni, le risposte lunghe,
  i dialoghi e le pagine affiancate anche a scala frazionaria.
- [ ] Su copie di PDF sintetici, provare casella e Callout con testo breve,
  lungo e formattato. Confermare con Ctrl+Invio e con perdita di focus,
  verificare l’adattamento e la posizione della punta. Provare un
  ridimensionamento valido e uno che taglierebbe l’ultima riga, quindi
  undo/redo, Salva, Salva con nome e riapertura.
- [ ] Dopo Salva e dopo Salva con nome, derivare un PDF dalla stessa
  scheda ancora aperta e verificare l’ultima revisione secondo AT-M38-05.
- [ ] Aprire entrambi i profili della revisione e verificare i testi
  bilingui di configurazione e consenso senza inviare richieste.

I gate manuali **AT-RC-02–04, AT-I18N-09 e AT-M38-05** sulla candidata sono
**NOT RUN**. Anche i gate Adobe Acrobat e InDesign sono **NOT RUN**.
Il collaudo della candidata spetta all’utente. L’EXE non è stato avviato.
Nessuna automazione desktop o chiamata API reale.
Alla chiusura di M44.3 la candidata era locale in attesa di approvazione.
All’avvio di M44.4 l’utente ha confermato il PASS del collaudo manuale
complessivo della candidata esatta.
