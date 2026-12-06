# pdpdf v0.21.0

This is the first multilingual release of pdpdf. The Windows x64 portable
package passed manual qualification. The release tag identifies the exact
source commit used to build the tested package.

## New in this release

- **fuPDF becomes pdpdf.** New Windows portable builds use `pdpdf.exe`
  and the refreshed app icon and wordmark.
- **English and Italian interface.** Choose **Automatic**, **Italiano**,
  or **English** under **View → Language**. Changes apply on the next launch.
  Automatic falls back to English when the system language is unsupported.
  Native Windows file pickers continue to follow Windows.
- **AI review in the document’s original language.** Both review profiles
  let you choose the language of explanations and editorial comments.
  The default follows the app interface. New AI annotations use `pdpdf AI`.
- **Localized names for extracted PDFs.** The app suggests `_extracted.pdf`
  or `_estratto.pdf`. Filenames chosen by the user and names for split ranges
  retain their existing handling.

## Compatibility, privacy, and Windows

Existing PDF correction markers and annotation authors are preserved.
Review archives and saved credentials keep their historical fuPDF identifiers.
Reading, annotation, and page operations work offline. Optional AI review
sends the material described in the [privacy notice](PRIVACY.md) and can
incur API charges.

Keep the complete portable folder together, including `_internal`.
The executable is unsigned and requires the Microsoft Visual C++ x64
Redistributable. Verify the ZIP downloads with `SHA256SUMS.txt`.
See the [Windows portable instructions](packaging/windows/WINDOWS-PORTABLE.md)
and [README](README.md) for runtime requirements and usage.
