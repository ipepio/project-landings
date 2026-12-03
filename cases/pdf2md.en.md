## Overview

I built pdf2md to recover text and structure from PDFs without sending them to a service. The app distinguishes pages with readable text from pages that need OCR, reconstructs blocks, and lets you review the Markdown before export. It is an **implemented prototype in the repository**, with no public installer yet.

## The problem

A PDF preserves the appearance of a page, not necessarily its reading order. Copy and paste can interleave two columns or flatten a table. A scanned page can look perfectly readable to a person while containing no characters to copy.

## My approach

I decided **how to read each page before deciding how to write the document**. Use the native text layer if it’s usable; otherwise rasterize the page and run local OCR. Both paths feed a shared model, so layout analysis and export don’t have to know where each fragment came from.

## What it does

- **PDF viewer and output preview.** Navigate the document and review the generated Markdown before deciding what to export.
- **Selective extraction and OCR.** Combine native text and CPU recognition in a mixed PDF instead of automatically recognizing every page.
- **Recover structure.** Reconstruct reading order, headings, lists, and tables where possible rather than emitting a flat sequence of lines.
- **Portable export.** Save Markdown with relative paths to preserved images. The result can be reviewed in another editor or kept in a repository.

## Engineering decisions

- **Use PDFium for opening and analysis.** The app doesn’t reimplement the PDF format. The Rust core extracts or rasterizes pages and lets local OCR models handle recognition.
- **Keep OCR, layout, and writing separate.** A reading-order failure belongs in a block-analysis test, not in an ad hoc string replacement at the end of export.
- **Plan for review and cancellation.** The pipeline reports page-level progress and releases temporary rasters. Preview matters because exporting does not make a difficult scan reliable.

## Architecture

The Vue UI reaches the conversion core through Tauri. PDFium analyzes the pages; native text and OCR output join in a shared document model. The pipeline reconstructs reading order and produces Markdown the interface can show before saving.

{{ARCHITECTURE}}

## Stack

Tauri 2, Vue 3, and TypeScript on the desktop; Rust for conversion, PDFium for PDF processing, PP-OCRv6 on CPU for recognition, and GitHub-flavored Markdown output.

## Technical challenges

- **Don’t mistake two columns for a table.** The repository has separate synthetic documents for both. A grid should keep its rows and cells; two prose columns should be read consecutively.
- **Use OCR without degrading usable text.** A mixed document should retain its digital text and recognize only the pages that need it, rather than replacing everything with a prediction.

## Result

Commit **`b577111`** implements the viewer, conversion, preview, and export. I ran the core on the synthetic table PDF. The landing shows both the input and the actual Markdown output, with rows and columns preserved. All six layout regression tests for tables and columns also passed. This isn’t a promise of typographic fidelity or universal accuracy: it’s editable Markdown to review, not a visual duplicate of the original.

## Links

- [Landing and table example](https://ipepio.github.io/project-landings/pdf2md/en.html)
- [Source and local setup](https://github.com/ipepio/pdf2md#quickstart)
- [Synthetic test PDFs](https://github.com/ipepio/pdf2md/blob/b577111f42a9309242169c143dcbc5d2da518174/fixtures/MANIFEST.md)
- [Pipeline implementation](https://github.com/ipepio/pdf2md/blob/b577111f42a9309242169c143dcbc5d2da518174/crates/pdf2md-core/src/pipeline/mod.rs)
