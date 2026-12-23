# M44.4 — Pubblicazione di pdpdf v0.22.1

## Collaudo e Git

**PASS.** All’avvio di M44.4 l’utente ha confermato il superamento del
collaudo manuale complessivo della candidata Windows x64 Windowed M44.3.
La candidata proviene dal commit
`fcd44782eb101b6fe23560bed250d9e41c495ec1`, tree
`2256c6ae1fb6c35846919c0c8bc734898a0a798a`.
[Rapporto M44.3](M44_3_REPORT.md)

Verificati repository canonico pubblico `Juan-DeDiosMartinez/pdpdf`,
ramo predefinito main, permessi di pubblicazione e tutti i blob modificati
nei sette commit in uscita. I controlli di riservatezza hanno dato PASS.
Il main remoto era su `073b668` prima dell’integrazione. Il fast-forward
locale da `661239e` ha preservato i sette commit e il push atomico ha
pubblicato main e il tag annotato `v0.22.1`, oggetto
`a1a3bd0859eb3f2d3503ec158f93e34edbba834b`, sul commit compilato.
Il successivo commit documentale completa la chiusura M44.4.

## Pubblicazione

**PASS.** [Release stabile v0.22.1](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/tag/v0.22.1)
è pubblicata come Latest, con note italiano/inglese. I quattro asset
approvati sono stati scaricati in forma anonima dopo la pubblicazione.
Lo ZIP sorgenti è stato ricomposto integralmente da risposte HTTP 206.
Tutte le dimensioni e gli SHA-256 coincidono con M44.3.

| Asset | Byte | SHA-256 |
| --- | ---: | --- |
| `pdpdf-0.22.1-windows-x64.zip` | 63.396.754 | `8ba8cb9903b364088c3bb308af2955b1958976a6fbff698257568ea905d9be51` |
| `pdpdf-0.22.1-windows-x64-sources.zip` | 273.492.459 | `0c88a684bf94af4c6a38eff1d786e2aa84444b2f05cad38921a3da8dbad1126f` |
| `SHA256SUMS.txt` | 198 | `89cbb03dc902a193a9ca4c5e3e117806491f988efd800c90f43ccb3d664d77c9` |
| `BUNDLE-INVENTORY.txt` | 22.572 | `7d40e67e8dae170fdce9a47dc442308c67be6bd55c2642d4c360e641a554e02c` |

Il pacchetto sorgenti contiene la ricevuta RELEASE-SOURCE.json con commit,
tree e SHA-256 dell’export compilato. La build è quella approvata in M44.3.

## Installazione stabile e rollback

**PASS statico.** Lo stabile è stato aggiornato dallo ZIP locale collaudato,
identico al download pubblico. Verificata l’assenza di processi pdpdf/fuPDF
prima della sostituzione. Tutti i 197 file della v0.22.0 sono stati verificati
prima dello spostamento e nel backup. Tutti i 197 file della v0.22.1 sono
stati verificati nella cartella di staging e nella destinazione finale.

- Stabile `C:\pdpdf\stable`, FileVersion e ProductVersion 0.22.1.
  SHA-256 dell’EXE
  `dc3371d1a0084fb1685fd7a7af16b7178684e3b4f5bdc520b0f012b0d7f64e6a`.
- Backup `C:\pdpdf\stable-backup-pre-v0.22.1`, versione 0.22.0.
  SHA-256 dell’EXE
  `3ec43e710c55f1bd46ab8e0b3b8f9905359be8b440eb17c451a89d7d8793ee10`.
- Conservato il backup precedente `stable-backup-pre-v0.22.0`.
- Collegamenti Desktop e menu Start, comando e icona Apri con, ProgID e
  associazione PDF predefinita verificati prima e dopo. Identici anche
  gli hash delle preferenze e degli archivi locali e la registrazione
  della credenziale API, il cui valore non è stato letto.

Per ripristinare la v0.22.0, chiudere pdpdf, conservare la cartella
`stable` corrente in una nuova directory di recupero e riportare una
copia del backup alla posizione `stable`. Verificare i 197 file rispetto
all’inventario della v0.22.0. I collegamenti puntano alla stessa destinazione.

## Evidenze e verifiche residue

- Suite strict storica pre-M44.2a, **1.854 passati, 4 falliti e 1 skip storico**.
  M44.2a ha superato i quattro fallimenti, 95 regressioni mirate e 20 verifiche
  grafiche. La suite completa successiva è **NOT RUN**.
- M44.3, AT-RC-01 e 48 test mirati di packaging PASS. M44.4,
  collaudo complessivo della candidata PASS confermato dall’utente.
- Avvio dello stabile e verifiche specifiche Adobe Acrobat/InDesign
  **NOT RUN**. Nessuna nuova funzionalità, suite completa, build,
  automazione desktop o richiesta API di revisione IA.

I rapporti locali estranei e il catalogo inglese locale sono preservati.
I soli file documentali di chiusura vengono pubblicati dopo il tag.
Le ricevute locali delle verifiche sono in `tmp/m44_4`.
