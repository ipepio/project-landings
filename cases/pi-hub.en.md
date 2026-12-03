## Overview

I built pi-hub as a self-hosted runtime for Pi agents whose work outlasts a single chat. Each agent keeps its sessions, model configuration, and workspace. An operator can manage them from a panel or use the same API to integrate their own tools.

## The problem

A terminal session is enough to start a task. It stops being enough when there are several agents and more than one conversation per agent. When the operator returns to the panel or opens Telegram, they need to know which context they’re using. And when a request is interrupted, they can’t assume the agent is already free to start another one.

## My approach

I separated **operating the runtime** from **running an agent**. The Manager is the entry point and supervises the lifecycle; a Runner handles one agent. Web and Telegram use a shared session catalogue without overwriting each other’s selected conversation.

## What it does

- **Persistent agents.** Assign a model, workspace, and configuration to each profile, then return to its conversations later.
- **Manage from the panel or API.** Operate the runtime and agent lifecycle without knowing each agent’s PID or internal port.
- **Independent channels.** Use the web panel and configure Telegram if you need it. Switching sessions in one channel doesn’t switch the other.
- **Turn control.** The same agent can’t run two turns at once. If the HTTP connection drops, the Manager requests cancellation and waits for the Runner to close the turn before admitting another.

## Engineering decisions

- **One external contract.** The panel uses the Manager’s versioned API. The WebSocket link to the Runner stays behind that boundary, so client integrations don’t depend on an individual process.
- **Persist state instead of trusting a connection.** SQLite holds the session catalogue and turn records. On restart, the Manager reconciles records against Runner state and closes orphaned turns without pretending it can replay a lost stream.
- **Self-hosted by design.** Operators configure model providers, credentials, and data. There is no public SaaS panel to hand agents over to.

## Architecture

The panel exchanges requests and events with the Manager. The Manager talks to Runners through an internal channel. Each Runner uses Pi to execute a turn and holds its agent’s session files; the Manager persists the catalogue and control state.

{{ARCHITECTURE}}

## Stack

Node.js and TypeScript; Pi in the Runners; SQLite for Manager state; HTTP/SSE to the panel, internal WebSocket, and Docker or systemd deployment.

## Technical challenges

- **Distinguish sessions, turns, and connections.** A conversation can hold many turns, and a connection can close before the active turn finishes. Confusing those identities can duplicate work or cancel it by accident.
- **Upgrade without losing existing context.** The catalogue can adopt the old main session without moving its files. Legacy history that isn’t a resumable session is not presented as one.

## Result

The reference release, **v0.12.0**, makes sessions a first-class part of the runtime: a durable catalogue, channel-specific selection, and per-agent concurrency. You can inspect the API, install with Docker, and run your own instance. The landing shows the control flow without exposing a live runtime.

## Links

- [pi-hub site](https://ipepio.github.io/project-landings/pi-hub/en.html)
- [Docker setup](https://github.com/ipepio/pi-hub/blob/v0.12.0/README.md#instalación-rápida-con-docker)
- [Manager API](https://github.com/ipepio/pi-hub/blob/v0.12.0/docs/manager-api-v1.md)
- [Session catalogue](https://github.com/ipepio/pi-hub/blob/v0.12.0/docs/agent-sessions.md)
- [v0.12.0 release](https://github.com/ipepio/pi-hub/releases/tag/v0.12.0)
- [Source repository](https://github.com/ipepio/pi-hub)
