# pdpdf Privacy Notice

pdpdf was previously named fuPDF. The review archive path and Windows
Credential Manager entry retain the old name so existing data remains accessible.

## Working locally

You can open, read, search, annotate, save and split PDFs or extract pages on
your computer without an internet connection or an account. pdpdf has no
telemetry, analytics, cloud sync, automatic update checks or automatic crash
report uploads. The desktop app contacts OpenAI only as part of an AI review
you start or retry. Links you open in a browser are handled by that browser
and the linked site.

Saved PDFs and derived PDFs can contain annotations and document metadata.
Manual annotations can include your Windows display or sign-in name as the
author. Check comments, metadata and attachments before sharing a PDF.

## Optional AI review

When you select **Start Review** (**Avvia revisione**), pdpdf prepares batches
locally and sends them over HTTPS directly to the OpenAI Responses API using
your API key. Both review modes send the review instructions, model and
request settings, output format and any editorial details you enter, including
the work, intended audience and additional instructions. Blank fields are
omitted. A retry can send a batch again. The API can incur charges on your
OpenAI account.

The app sends the effective language for explanations and editorial comments
as part of the review instructions. **Same as interface** uses the language
currently shown in pdpdf. You can also choose Italian or English explicitly.
The source passages are sent in their original language. The interface
language preference is stored locally in `%LOCALAPPDATA%\pdpdf\settings.ini`.
New AI annotations carry the author name `pdpdf AI`. Existing authors are
preserved.

- **Multimodal review** sends PDF extracts containing the selected physical
  pages and up to one adjacent context page on each side of a batch. It sends a
  map linking extract pages to physical pages in the original. Extracts come
  from the current open document and include text, images, layout and
  annotations, including unsaved edits. Before sending, pdpdf strips
  document metadata, XMP, other accessory PDF data and embedded files,
  including annotation attachments. A file attachment annotation can keep
  its comment and visible appearance without the file. If pdpdf cannot
  safely prepare and verify an extract, it skips sending that batch.
  The request names the extract `pages.pdf`.
- **Text review** sends extracted text in JSON, including block identifiers,
  page numbers and relevant notes and references. Passages may cross the
  selected range, and linked notes may come from other pages. The PDF,
  page images, coordinates and detailed source mappings stay on your computer.

Start a review only if you are authorized to send the material, including any
context pages, notes, annotations and editorial details. This removal only
applies to the PDF extracts sent for multimodal review. Text, images and
annotations can still reveal personal or confidential information. The
original PDF, local snapshot and PDFs saved, split or extracted through the
normal commands retain their usual handling. You can use manual review offline.

## API key and OpenAI data handling

If you save a key in **API Key…** (**Chiave API…**), pdpdf stores it in Windows Credential
Manager for the current Windows user under `fuPDF/OpenAI`. If no saved key is
available, pdpdf can read the development environment variable
`OPENAI_API_KEY`. It uses the key in the HTTPS authorization header. The
review archive has no field for the key. Use **API Key… → Delete Key**
to remove the saved copy. Clear the environment variable separately if you
set it. Revoking the key is done in your OpenAI account.

OpenAI processes API requests under the terms and data controls applicable to
your API account or project. pdpdf sends `store: false` on both review modes
to opt out of saving the response as application state through that setting.
OpenAI documents separate processing and retention, including abuse-monitoring
logs that may contain request and response content and are generally kept for
up to 30 days by default. Exceptions and account-specific controls apply,
including special rules for file inputs. OpenAI says API data is excluded from
model training by default unless you explicitly opt in. See the [OpenAI API
data controls](https://developers.openai.com/api/docs/guides/your-data) and
[OpenAI Services Agreement](https://openai.com/policies/services-agreement/).

## Local review files and deletion

- pdpdf can keep a full working snapshot of the open PDF and separate
  multimodal extracts in a local temporary folder. Extracts are released
  when no longer needed. The snapshot can remain available for retries until
  it is released or you close the document. An interruption can leave
  temporary files behind. Local save and page extraction can also create
  temporary files, and a failed save can leave a recovery copy.
- Job files under `%LOCALAPPDATA%\fuPDF\review-jobs` stay on your computer
  without an automatic expiry. The multimodal archive can contain editorial
  details in its manifest, proposals quoting document text, results and
  attempt records. Text review writes a report with results and usage
  information, including a hash of the effective instructions for each
  provider attempt. Its separate proposal archive is off by default. If you opt
  in, it can contain quoted text, suggested changes and reasons, including
  proposals that pdpdf did not apply.
- General diagnostic logs are separate. The portable app without a console
  normally writes them to `%LOCALAPPDATA%\pdpdf\logs` or to
  `%TEMP%\pdpdf\logs` if that location is unavailable. Logs can contain
  technical identifiers and paths from diagnostic traces.

To remove an archive, identify the job with **Open Archive** (**Apri archivio**), close pdpdf,
then delete that job's folder in File Explorer. You can also remove just
`textual_proposals.json` if you enabled it. You can delete diagnostic logs
and confirmed leftover temporary files after closing the app. Saved PDFs,
exported copies and any data already sent to OpenAI are managed separately.

## Privacy questions

For general questions, use the public [GitHub Issues](https://github.com/Juan-DeDiosMartinez/pdpdf/issues). Keep documents,
API keys, private logs and personal information out of public posts. For a
security vulnerability, see [SECURITY.md](SECURITY.md).
