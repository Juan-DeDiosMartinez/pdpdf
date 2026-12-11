# M42.2 — Pubblicazione di pdpdf v0.22.0

## Collaudo e Git

L’utente ha confermato il PASS del collaudo manuale della candidata
Windows x64 Windowed all’avvio di M42.2. La build approvata proviene da
`12d17db45c076a1314e5629af49bdd1d54dbbbd1`, tree
`686ec1684741285869ca7fb0ec6a473020ffc662`. [Rapporto della candidata](M42_1_REPORT.md)

Il remote ufficiale e il ramo predefinito `main` sono stati verificati.
Il `main` locale e quello remoto coincidevano su `de953a6` prima
dell’integrazione. Il fast-forward al commit compilato ha preservato
la cronologia del branch `codex/m41-1-redesign`. Un push atomico ha
aggiornato `main` e pubblicato il tag annotato `v0.22.0`, oggetto
`cee0862ccbc4e15767a042c46463105ce572a75a`. Il tag punta al commit
compilato. Il commit finale di `main` è il successivo commit
documentale che contiene questo rapporto, identificabile con
`git log -1 --format=%H -- M42_2_REPORT.md`.

## Release pubblica

**PASS.** GitHub espone `v0.22.0` come Latest stabile, con le note in
inglese. Entrambi gli ZIP sono stati ricontrollati rispetto al commit
compilato e all’export originale prima del caricamento. Gli asset
pubblici sono stati scaricati in forma anonima e confrontati per
dimensione e SHA-256. Lo ZIP sorgenti è stato ricomposto integralmente
da risposte HTTP Range. [Release v0.22.0](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/tag/v0.22.0)

| Asset | Byte | SHA-256 |
| --- | ---: | --- |
| `pdpdf-0.22.0-windows-x64.zip` | 63.378.167 | `6f6481ad27a499873c1167472179dfa8942ea41149f79d040733db27755ff3e4` |
| `pdpdf-0.22.0-windows-x64-sources.zip` | 273.460.838 | `fdd9e78da008f35191d64a261cec8b7efef4856d89678eb84c8f3d02cee8aa17` |
| `SHA256SUMS.txt` | 198 | `28efc52e149ab3f88c2dd351017084018d07fae6dd095924829d78ca330979b8` |
| `BUNDLE-INVENTORY.txt` | 22.572 | `f25af340e44423ef1e87428207ba1ace62d7aaec66bbfb085eb08576f40af0cb` |
| `RELEASE-ASSETS.json` | 639 | `3bf99e68a108b571ff987900471ef8805e8385db58860fa8cfecd65e598f8e4a` |

## Installazione stabile e rollback

**PASS per le verifiche statiche.** Da ZIP pubblico verificato è stata
preparata l’installazione con 197 file. Prima della promozione sono
stati verificati l’assenza di processi pdpdf/fuPDF e il backup dei 190
file della v0.21.0. I backup precedenti sono stati preservati.

- Stabile `C:\pdpdf\stable\pdpdf.exe`. SHA-256
  `3ec43e710c55f1bd46ab8e0b3b8f9905359be8b440eb17c451a89d7d8793ee10`.
  Verificati PE x64 Windowed, FileVersion e ProductVersion 0.22.0 e
  tutte e sette le risoluzioni della nuova icona.
- Backup `C:\pdpdf\stable-backup-pre-v0.22.0`. SHA-256 del suo
  eseguibile `c13bdd354b79e4f3cc36911fc06911ea5ffeb3f1624081575ba4f9a6df195164`.
- Verificati i collegamenti del Desktop e del menu Start, i comandi e
  l’icona di Apri con, il ProgID e l’associazione predefinita PDF.
  Il confronto prima/dopo conferma l’identità delle preferenze,
  degli archivi e della registrazione della credenziale API.
  Il valore della chiave non è stato letto.

Per il rollback, chiudere pdpdf, rinominare la directory `stable` in
una nuova directory di recupero sotto `C:\pdpdf` e riportare una copia
del backup alla posizione `C:\pdpdf\stable`. Verificare i 190 file
contro l’inventario della v0.21.0. Collegamenti e Apri con puntano al
percorso stabile e valgono anche dopo il rollback.

La nuova installazione non è stata avviata. Nessuna ricompilazione,
modifica ai prompt, suite completa o automazione desktop in M42.2.
