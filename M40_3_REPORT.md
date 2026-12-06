# M40.3 — Pubblicazione di pdpdf v0.21.0

## Collaudo e provenienza

L’utente ha confermato il PASS del collaudo manuale della candidata
Windows x64 portabile Windowed, compresa la verifica prevista da
AT-M38-05 dopo **Salva** e **Salva con nome**. Il commit documentale
`14eee7ee366be60a61e2df57b6e74c6c6bf1d7a0` registra il PASS, aggiorna
roadmap e accettazione e contiene le note della release in inglese.
[Rapporto M40.2](M40_2_REPORT.md) · [Note v0.21.0](RELEASE_NOTES_0_21_0.md)

La suite strict precedente ha riportato 1.822 passati, 2 falliti e uno
skip storico, con tutti i 37 test del motore PDF passati. Le
riesecuzioni mirate di M40.1a hanno superato i casi corretti. Questo
esito resta distinto dal collaudo manuale della candidata.
[Rapporto M40.1](M40_1_REPORT.md)

## Git e audit prima della pubblicazione

- Remote di fetch e push `https://github.com/Juan-DeDiosMartinez/pdpdf.git`.
  Verificati anche repository pubblico, ramo predefinito `main` e
  assenza di una release v0.21.0 precedente.
- `main` integrato in fast-forward da `ca26f51` a `14eee7e`. Il primo
  push di M40.3 ha aggiornato `main` e creato il tag in modo atomico.
  Il tag annotato `v0.21.0`, oggetto
  `ce76809e2cfd932cd179b690e565fb7bd21e0d07`, punta al commit
  effettivamente compilato `78cced9bd3160f4bfd234c9a2fcf01eaa3551ec1`,
  tree `b3543421c2ba0af3c02a104a824dde69ae5e6486`.
- `git diff --check origin/main..HEAD` e audit di **14 commit,
  123 percorsi e 187 blob distinti** prima del primo push. La scansione
  ha cercato credenziali, chiavi private, documenti, corpus e output
  diagnostici. L’unico token ammesso dal controllo è il valore fittizio
  già previsto da un test offline. Due revisioni precedenti del rapporto
  M40.1 contenevano una riga di comando con il percorso locale del
  checkout, rimossa prima della build. Quelle revisioni rimangono nella
  cronologia del commit compilato.
- I due prompt approvati e gli identificatori di compatibilità
  `/fuPDFCorrection`, `fuPDF/OpenAI`, `%LOCALAPPDATA%\fuPDF\review-jobs`
  e `FUPDF_*` conservano i valori della candidata M40.2.

## Asset approvati

I cinque asset della candidata sono stati ricontrollati prima del
caricamento. Lo ZIP sorgenti conserva l’export originale del commit
compilato e la ricevuta `RELEASE-SOURCE.json`. La release usa i file
collaudati byte per byte.

| Asset | Byte | SHA-256 |
| --- | ---: | --- |
| `pdpdf-0.21.0-windows-x64.zip` | 63.271.200 | `871516c80387de268482c4b8040140a0782b74ffd159bb84788cf55ab16a7294` |
| `pdpdf-0.21.0-windows-x64-sources.zip` | 273.330.122 | `50b50c66ddd087599d0ddb42224d793aa1746330298795a5fd3460dace029cb9` |
| `BUNDLE-INVENTORY.txt` | 21.653 | `c3c261a6f05636e0f334a208a3b89751a1e68fc3a3e2a6869b18c859bf8d68b3` |
| `RELEASE-ASSETS.json` | 639 | `12aec8719dc1ace0ac8ef6807a88e13ad0e511cff7b156ef263f781a00143b89` |
| `SHA256SUMS.txt` | 198 | `ce316e5ffe5b2e29d7fbfda81fa375b75823cad6204d5af7d05462aee86c6468` |

## Pubblicazione e verifica pubblica

**PASS.** GitHub espone `v0.21.0` come ultima release stabile, con le
note in inglese. Tutti e cinque gli asset sono stati scaricati in
forma anonima e corrispondono alle dimensioni e agli SHA-256 qui
riportati. Lo ZIP sorgenti è stato verificato anche ricomponendo
integralmente le risposte HTTP Range del CDN.
[Release v0.21.0](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/tag/v0.21.0)

## Installazione stabile e integrazione Windows

**PASS per le verifiche statiche.** L’installazione è stata eseguita
dallo ZIP binario pubblico dopo il confronto integrale di dimensione e
SHA-256. Nessun processo fuPDF o pdpdf risultava attivo prima della
copia e della promozione della nuova stabile.

- `C:\pdpdf\stable\pdpdf.exe` è la nuova stabile. I 190 file
  coincidono con l’inventario. FileVersion e ProductVersion sono 0.21.0.
  SHA-256 dell’eseguibile
  `c13bdd354b79e4f3cc36911fc06911ea5ffeb3f1624081575ba4f9a6df195164`.
- `C:\fuPDF\stable-backup-pre-v0.21.0` conserva la versione precedente
  con tutti i 186 file verificati. SHA-256 dell’eseguibile
  `5f33b9191a23c04f161659c0049d0af12fdbad001b33cc030a8db7dfa6718160`.
  La stabile fuPDF precedente e il relativo collegamento sono rimasti
  al loro posto come percorso di ripiego.
- Creati e riletti i collegamenti `pdpdf.lnk` su Desktop e nel menu
  Start. Registrati per l’utente `Applications\pdpdf.exe`,
  `pdpdf.PDF` e la voce relativa in `OpenWithProgids` per i PDF.
- L’associazione PDF esistente è rimasta invariata. Il ProgID
  osservato è `winupdf`. Il confronto prima e dopo comprende la chiave
  `UserChoice`, la registrazione fuPDF e il collegamento storico.
  Credenziali, preferenze e archivi di revisione rimangono nelle
  posizioni esistenti.

## Conclusione

La documentazione è consolidata su `main`. Il tag rimane sul commit
compilato. Le release precedenti e l’installazione fuPDF sono
conservate. Il nuovo EXE non è stato avviato. Suite completa,
ricompilazione, automazione desktop e chiamate OpenAI sono **NOT RUN**.
I due rapporti locali preesistenti di M36 e M37 sono rimasti intatti.
