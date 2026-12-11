# M41.2a — Rifinitura finale dell’interfaccia

Il filetto proveniva dal bordo superiore da 1 px logico del `QStatusBar`,
disegnato nel colore `COLORS.divider` nella finestra di lavoro. Il bordo
è ora trasparente, come nella schermata iniziale. Il visualizzatore e la
barra di stato condividono l’antracite `#41413D`. Lo spessore del bordo
resta riservato e le altre regole grafiche conservano i valori approvati.

La verifica AT-M33.1-01 campiona i pixel a cavallo della giunzione nel
margine antracite del visualizzatore, con un PDF aperto. Il test copre
anche il ritorno alla schermata iniziale.

~~~powershell
$env:QT_QPA_PLATFORM = 'offscreen'
& '.\.venv\Scripts\python.exe' -m pytest -q --tb=short tests/test_document_chrome_m17a2.py -k contextual_chrome
~~~

**Esito:** 1 test passato, 26 deselezionati. Collaudo visivo Windows da
eseguire al termine di M41.2a. In apertura di M42.1 l’utente ha confermato
il completamento del collaudo manuale e l’approvazione del redesign.

Per il collaudo dalla radice del progetto in PowerShell:

~~~powershell
& '.\.venv\Scripts\python.exe' -m pdf_annotator
~~~
