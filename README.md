# pdpdf

[Italiano](README.it.md) · [Privacy notice](PRIVACY.md)

pdpdf, formerly fuPDF, is a free and open-source PDF reader and annotation app
for Windows. Work across independent tabs and save native PDF annotations while
preserving the original page text.

## Features

- Continuous vertical scrolling, single-page and two-page layouts, an optional
  separate cover, zoom, and search in selectable text.
- Pen, Text Box, Highlight, and Callout. The annotation sidebar lets you jump
  to comments and read their replies.
- Native editorial comments that request deletion, insertion, or replacement
  of text. Use Save, Save As, Undo, and Redo during editing.
- Split PDFs and extract selected pages into separate files, including current
  annotations. Use physical page numbers starting at 1.
- Optional AI-assisted review. Reading, annotation, and page operations work
  offline.

## Download and run on Windows

[Download pdpdf v0.21.0 for Windows x64](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/download/v0.21.0/pdpdf-0.21.0-windows-x64.zip) ·
[Release notes and checksums](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/tag/v0.21.0)

The [v0.22.0 candidate notes](RELEASE_NOTES_0_22_0.md) cover the interface
redesign and the more selective multimodal review profile.

The historical [fuPDF v0.20.1 release](https://github.com/Juan-DeDiosMartinez/pdpdf/releases/tag/v0.20.1)
uses the original archive and executable names.

Windows 11 x64 is the reference platform. Historical Windows 10 coverage is
documented in the [Windows qualification guide](tests/manual/windows_release_qualification.md).
The portable package includes Python. See
[portable package instructions](packaging/windows/WINDOWS-PORTABLE.md) for
the Visual C++ x64 runtime requirement and unsigned builds.

Extract the whole ZIP and keep the executable alongside the full
`_internal` folder. For pdpdf builds, launch `pdpdf.exe`. Drop a PDF on the
welcome screen, choose **File → Open**, or press **Ctrl+O**.

## Language

Choose **View → Language → Automatic**, **Italiano**, or **English**. Automatic
follows the system language where supported and falls back to English. A changed
preference takes effect the next time pdpdf starts. Native Windows file and
folder pickers follow the Windows language.

## Split and extract pages

Choose **File → Split and Extract Pages…**. Select split points or select
the pages to extract by using thumbnails or entering page ranges. Extracted
pages follow source order. The suggested extracted filename ends in
`_extracted.pdf` in English and `_estratto.pdf` in Italian.

Derived files include confirmed annotations, even if they have not been saved
in the source yet. Some document-level metadata, attachments, bookmarks,
accessibility tags, and links to excluded pages may be dropped. Derived files
do not retain source signatures or certification. Some forms or selections
cannot be exported safely. See [derivation policy and limits](M35_1_REPORT.md).

## Optional AI review

Open a PDF, choose **File → AI Review…**, and use **API Key… → Save Key** to save
an OpenAI API key in Windows Credential Manager. Choose a profile, model, and
physical page range before selecting **Start Review**. API usage can incur
charges on your OpenAI account.

- **Multimodal Review (Schoolbooks)** sends prepared PDF extracts and a page
  map. Extracts can include adjacent context pages, images, and annotations.
  Accessory metadata and embedded files are removed from the extracts.
- **Text Review** sends extracted text, page references, and relevant notes.
  PDF files, page images, and coordinates stay local.

Both profiles send the optional editorial context you enter. Documents are
reviewed in their original language. **Language of explanations** defaults
to **Same as interface**, with **Italiano** and **English** overrides for
explanations and editorial comments. Review any applied native annotations
before saving. See the [privacy notice](PRIVACY.md) for the transmitted data
and the treatment of local review files.

## Run from source

Use standard CPython 3.14.10 x64. These PowerShell commands start from a
checkout without an existing `.venv`.

~~~powershell
py install --target=.runtime/python31410 3.14.10-64
& '.\.runtime\python31410\python.exe' -m venv .venv
$pdpdfPython = '.\.venv\Scripts\python.exe'
& $pdpdfPython -m pip install -e .
& $pdpdfPython -m pdf_annotator
~~~

See [Contributing](CONTRIBUTING.md) for tests and translation catalogs, and
[Windows packaging](tests/manual/windows_packaging.md) for portable builds.

## Compatibility and support

Existing corrections use `/fuPDFCorrection`. The app continues to use
`%LOCALAPPDATA%\fuPDF\review-jobs` for review archives and `fuPDF/OpenAI` in
Windows Credential Manager. New AI annotations use the author `pdpdf AI`.
Existing annotation authors are preserved.

Acrobat and InDesign behavior is qualified separately. See the
[Adobe fixture procedure](tests/manual/public_pdf_fixtures.md) and
[acceptance tests](ACCEPTANCE_TESTS.md) for the documented scope.

pdpdf is licensed under [GNU AGPLv3](LICENSE) (`AGPL-3.0-only`). See
[third-party notices](THIRD_PARTY_NOTICES.md) for dependency terms.
Report bugs with synthetic examples through
[GitHub Issues](https://github.com/Juan-DeDiosMartinez/pdpdf/issues).
For vulnerabilities, see [SECURITY.md](SECURITY.md).
