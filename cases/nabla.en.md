## Overview

I built Nabla so working with a coding agent doesn’t mean leaving the project every time I need to verify an answer. The conversation sits alongside files, a terminal, a browser, and a document editor. The point isn’t another chat window; it’s getting from a request to a reviewed change and being able to pick up where you left off.

## The problem

“Done” doesn’t show that a change works. When the conversation is in one app, the tests in another, and the preview somewhere else, it takes time to reconstruct what happened and whether it worked—especially when switching projects.

## My approach

I made the **workspace** the organizing unit. Each project brings its sessions and tools together, so its terminals and browser tabs can still be there when you return. I used Pi to run the agent rather than building a second engine for conversations, models, and tools.

## What it does

- **Request and review together.** Work with the agent, inspect changed files, and run checks in the embedded terminal.
- **A browser with independent tabs.** Keep a preview, documentation, and signed-in pages open without replacing the session context.
- **Worktrees from the desktop.** Create a linked checkout as another workspace to experiment without mixing changes into the main checkout.
- **Editable deliverables.** Review Markdown in the document pane and export DOCX with native headings, lists, and tables when the recipient needs to keep editing.
- **Search past conversations.** Find an earlier thread from the desktop even if you don’t remember which session it was in.

## Engineering decisions

- **Separate presentation from execution.** Vue presents state and actions. Rust supervises child processes and translates Pi’s RPC events; a UI reload should not determine the agent’s lifecycle.
- **Keep one source of truth for transcripts.** Pi owns the JSONL conversations. SQLite stores desktop data and provides search without becoming a second transcript store.
- **Local workspace doesn’t mean offline inference.** Workspaces and conversation history live on the desktop. Model requests go wherever the configured provider runs.

## Architecture

The native host connects two distinct surfaces: the tools used to review the work and the Pi process assigned to the session. A rebuildable local index provides search over the transcript files.

{{ARCHITECTURE}}

## Stack

Tauri 2 and Rust for the host, Vue 3 and TypeScript for the interface, Pi as the agent runtime, and SQLite with FTS5 for desktop data and search.

## Technical challenges

- **Keep panes alive while switching context.** Hiding a browser view is not the same as tearing down its webview. Destroying it would reload the page and could lose its state.
- **Isolate an experiment without slowing review down.** Linked worktrees become their own workspaces, so separating a checkout does not require leaving the app to manage it.

## Result

Nabla is a desktop application under active development with public releases. **v0.4.6** brings persistent browser tabs, per-workspace tools, and worktree management together. The release includes builds for Apple silicon macOS, Windows x64, and Linux x64 (`.deb`); check each release for its available artifacts.

## Links

- [Nabla site](https://ipepio.github.io/project-landings/nabla/en.html)
- [Downloads and release notes](https://github.com/ipepio/nabla/releases/latest)
- [RPC runtime implementation](https://github.com/ipepio/nabla/tree/v0.4.6/src-tauri/src/rpc)
- [Source repository](https://github.com/ipepio/nabla)
