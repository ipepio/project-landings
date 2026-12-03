## Overview

I built Inkline to write documentation in Markdown and deliver it without switching tools. One file can be a README you’re drafting, a technical note you’re reviewing, or the source of a document someone else can edit in Word. Inkline brings those tasks together without imposing a project format or moving files into a service.

## The problem

Markdown is easy to version and reuse, but not every reader wants to work in Markdown. Jumping among an editor, a viewer, and a converter adds copies and extra steps just when the focus should be on reviewing the document.

## My approach

I kept the `.md` file as the **working source**. Reading, editing, and split preview are ways of opening the same file, not separate workflows. Export makes a copy for the recipient; it never becomes the document you have to maintain.

## What it does

- **Viewer, editor, and split preview.** Switch between reading, writing, and comparing source with output.
- **Folders and editor groups.** Open local files, revisit recent documents, and keep a reference in the second group. Edits appear in both groups when they show the same file.
- **Technical documentation.** GitHub-flavored Markdown, Shiki-highlighted code, and Mermaid diagrams in the preview.
- **Outputs for people who don’t use Markdown.** Export standalone HTML, DOCX, or ODT and keep the Markdown for editing or version control.

## Engineering decisions

- **Separate editing from presentation.** CodeMirror edits the text; markdown-it parses it; Shiki and Mermaid enhance the preview. Changing views does not transform the source file.
- **Export structure, not a picture.** For DOCX and ODT, Inkline builds a block model and Rust writes native office packages. Headings, lists, and tables stay editable, without a promise of pixel-for-pixel parity with the web preview.
- **Make saving a native operation.** The desktop uses atomic write-and-replace. The web demo preserves the experience of editing and previewing a sample without pretending to offer the same filesystem access.

## Architecture

Tauri handles file access. In the interface, the edited Markdown feeds preview and export. The preview uses Shiki and Mermaid; native office outputs build their own document from the parsed structure.

{{ARCHITECTURE}}

## Stack

Tauri 2 and Rust, React and TypeScript, CodeMirror 6, markdown-it, Shiki, and Mermaid.

## Technical challenges

- **Two editor groups without duplicating a document.** Each group keeps its own tabs and view. When both point to the same file, they share the edits.
- **Export across operating systems.** The Rust writer generates DOCX and ODT without relying on Word, LibreOffice, or Pandoc being installed.

## Result

The public demo lets you edit a sample and switch to split view before installing anything. For working with your own folders and exporting office formats, **v0.3.2** provides desktop builds for Apple silicon macOS, Windows x64, and Linux x64.

## Links

- [Landing: from file to deliverable](https://ipepio.github.io/project-landings/inkline/en.html)
- [Interactive demo](https://inkline.ipepio.com/app/)
- [Official website](https://inkline.ipepio.com/en.html)
- [Downloads](https://github.com/ipepio/inkline-md/releases/latest)
- [Source repository](https://github.com/ipepio/inkline-md)
