# M38.4 — Consolidamento della rinomina GitHub

**Data** 4 dicembre 2026

**Esito** Continuità verificata dopo la rinomina effettuata dall’utente. Il repository canonico è [Juan-DeDiosMartinez/pdpdf](https://github.com/Juan-DeDiosMartinez/pdpdf).

## Consolidamento di M38.3

Il commit locale `25b12d3cb7d9c986330101c6ef28020e1ec217d2` consolida [M38.3](M38_3_REPORT.md), con l’approvazione dell’utente per la compatibilità PDF bidirezionale e la continuità dei dati. Il consolidamento precedente di M38.2 e M38.2a è `8c8824a115695ea2bfa161924a48f90021f5718b`.

La [qualificazione della futura candidata](ACCEPTANCE_TESTS.md#m38--qualificazione-della-candidata-windows-v0210) include un controllo obbligatorio per la derivazione PDF subito dopo il salvataggio nella stessa scheda, senza riaprire il PDF. Il collaudo comprende **Salva** e **Salva con nome**. Il caso resta da eseguire sulla candidata v0.21.0.

## Continuità del repository pubblico

| Controllo | Esito |
| --- | --- |
| Identità | **PASS.** Il vecchio endpoint API reindirizza a `/repositories/1462873337`. L’endpoint canonico e quello per ID restituiscono entrambi ID **1462873337**, owner `Juan-DeDiosMartinez`, nome `pdpdf` e branch predefinito `main`. [API canonica](https://api.github.com/repos/Juan-DeDiosMartinez/pdpdf) · [API per ID](https://api.github.com/repositories/1462873337) |
| Cronologia e branch | **PASS.** Il nuovo `HEAD` pubblico risolve a `main`, commit `ca26f513af8a2a743a58527c375c7224d5777fc5`, uguale al riferimento locale precedente. I quattro branch pubblici hanno gli stessi riferimenti osservati prima della rinomina. Tutti i commit dei tag storici sono antenati di `origin/main`. |
| Tag e release | **PASS.** I quattro tag, inclusi gli oggetti dei tre tag annotati, coincidono con i riferimenti locali preesistenti. GitHub espone le stesse quattro versioni storiche con i titoli fuPDF. `v0.20.1` resta la release più recente. [Tag](https://github.com/Juan-DeDiosMartinez/pdpdf/tags) · [Release](https://github.com/Juan-DeDiosMartinez/pdpdf/releases) |
| Issue e pull request | **Endpoint accessibili.** La pagina storica delle issue reindirizza alla nuova, con risposta finale HTTP 200. Le liste API pubbliche con `state=all` risultano vuote sia per issue sia per pull request. Non risultano quindi elementi pubblici da confrontare singolarmente. [Issue](https://github.com/Juan-DeDiosMartinez/pdpdf/issues) · [Pull request](https://github.com/Juan-DeDiosMartinez/pdpdf/pulls) |
| Vecchi e nuovi URL | **PASS.** Home, issue, release, pagina v0.20.1, guida di redistribuzione sul branch `main` e avvisi di sicurezza rispondono HTTP 200. Gli URL fuPDF raggiungono gli equivalenti pdpdf con un redirect. Per tutti i 17 asset allegati, il vecchio URL di download risponde HTTP 200 dopo i redirect verso lo slug nuovo e il servizio di download. |

| Tag | ID release GitHub | Commit risolto |
| --- | ---: | --- |
| `v0.18.0` | 451270507 | `abe43a996b70652b61a5a0bb0f31cb2601180659` |
| `v0.19.0` | 462477526 | `9ceb9195b4e0f7dad505054b910df22bb16e6929` |
| `v0.20.0` | 464406840 | `75c4211277e24472420878071c9c83b830bc4652` |
| `v0.20.1` | 464983767 | `c7d3ea9e55daa176da22c2d9f6aeda3eb7d3d971` |

## Integrità degli asset storici

**17/17 asset allegati scaricati e verificati.** Per ciascuno, byte e SHA-256 coincidono con i valori pubblicati dall’API GitHub. Tutte le dieci righe dei quattro `SHA256SUMS.txt` coincidono con gli hash calcolati. Per ciascun `RELEASE-ASSETS.json`, gli hash degli ZIP e l’eventuale hash dell’inventario coincidono e il commit e il tree corrispondono al tag. Gli ZIP caricati manualmente includono i binari e i sorgenti corrispondenti. Gli archivi automatici GitHub “Source code” sono distinti dai pacchetti sorgenti allegati e non sono elencati nei manifest SHA-256. [Asset pubblicati](https://github.com/Juan-DeDiosMartinez/pdpdf/releases)

| Versione | Asset verificati | SHA-256 ZIP Windows x64 | SHA-256 ZIP sorgenti |
| --- | ---: | --- | --- |
| `v0.18.0` | 4 | `5b58b00ce7c3efd06238b3d41e060675420636cd1e479c1a92fb80e2cb9c96b9` | `7430cf95011eb869345018be4011b808127e2e75bbc8fd096767db5af6ea262e` |
| `v0.19.0` | 4 | `6515cc86f1258dc1f1dc256f14d13db8217dabf2b8412fc9913b115087d56c4c` | `b0a5dcdaa21de13197e20cbb3411e4825a4b597080eff8d47ffeeb6c9e3b2ba6` |
| `v0.20.0` | 4 | `f5adf49295b7238f7042baf61636f6391e0c965873268372591a2a451f655668` | `bdd039a7c2d4bf61157ea6c4cd566ba398ad79151648377ecfaa7f7e3b2ebe07` |
| `v0.20.1` | 5 | `adfa11e76ef1ffaac4387e47839bb10c8e2ed66f053db7852e6d68cf4940dc91` | `0731c3f35869b8610aa1e03acb82bfa094d0b430bb18a2a63d12e37f5aba4b65` |

I file `RELEASE-ASSETS.json` e `SHA256SUMS.txt` sono stati verificati per tutte le versioni. Per v0.20.1 è stato verificato anche `BUNDLE-INVENTORY.txt`. Gli ZIP sono stati letti a flusso. Il riscontro completo degli hash dei 17 allegati è in `tmp/m38_4/checked-assets.json`, fuori dall’indice Git. Nomi, tag, asset e release GitHub conservati.

## Remote e stato del checkout

```powershell
git remote set-url origin https://github.com/Juan-DeDiosMartinez/pdpdf.git
git -c credential.helper= ls-remote --symref origin HEAD 'refs/heads/*' 'refs/tags/*'
git -c credential.helper= fetch --no-tags origin
git remote -v
git rev-list --left-right --count origin/main...HEAD
git diff --check
git diff --cached --exit-code
```

Il fetch è riuscito. Fetch e push risultano entrambi configurati su `https://github.com/Juan-DeDiosMartinez/pdpdf.git`. `origin/HEAD` punta a `origin/main`. Il branch locale `codex/m36-multimodal-localization` resta su `25b12d3`, con **0 commit indietro e 8 avanti rispetto a `origin/main`**. Nessuna operazione di push, merge o rebase.

L’indice Git è vuoto. Nel working tree restano le modifiche documentali M38.4 e questo report. `M36_1_REPORT.md` e `M37_3A_REPORT.md` erano già locali e non tracciati. Il codice funzionale, gli identificatori persistenti e la versione `0.20.2` sono invariati.

## Collegamenti aggiornati e riferimenti storici

- `README.md`, `PRIVACY.md` e `CONTRIBUTING.md` usano gli URL canonici di issue e release. Il download stabile nel README mantiene il basename `fuPDF-0.20.1-windows-x64.zip`.
- `SECURITY.md` collega la pagina degli avvisi di sicurezza del repository corrente. Il controllo anonimo accerta l’accessibilità della pagina. L’uso del canale dipende dall’attivazione di `Private vulnerability reporting`.
- `pyproject.toml` aggiorna solo `project.urls.Repository` e `project.urls.Releases`. Il confronto TOML conferma che gli altri valori sono invariati.
- `packaging/windows/SOURCE-OFFER.md`, `THIRD_PARTY_NOTICES.md` nella directory Windows e `WINDOWS-PORTABLE.md` puntano alle guide e alle release sullo slug canonico. Le intestazioni di destinazione della guida Windows sono state riscontrate su `origin/main`.
- I report e le note di release che documentano eventi antecedenti conservano gli URL originari. Il materiale di distribuzione storico conserva anche i nomi degli asset. `pdpdf.org` rimane un dominio candidato.

## Identità pubblica aggiornata dall’utente

**Descrizione proposta**

> Free and open-source PDF editor for professional proofreading, native annotations, AI-assisted review and page management.

**Topic proposti** `pdf`, `pdf-editor`, `pdf-annotation`, `proofreading`, `editorial-review`, `ai-assisted-review`, `pdf-split`, `windows`, `desktop-app`, `pyside6`, `pymupdf`.

L’utente ha confermato il 4 dicembre 2026 di aver aggiornato personalmente la descrizione e i topic del repository. I valori riportati sopra documentano la proposta originale. Il rebranding è concluso e approvato. [Repository pdpdf](https://github.com/Juan-DeDiosMartinez/pdpdf)

## Anomalie e perimetro

Il primo tentativo di interrogare l’API dal sandbox non ha risolto `api.github.com`. La verifica pubblica in sola lettura è riuscita fuori dal sandbox. Le verifiche M38.4 hanno riguardato Git, HTTP, hash e consistenza documentale. Suite completa, build, internazionalizzazione e pubblicazione restano fuori ambito.
