# CLAUDE.md

This file provides context and guidance for Claude when working in this repository.

## Project Overview

This is a personal portfolio project. It is currently in early stages with no build system or framework yet established.

## Repository Structure

```
portfolio/
├── README.md               # Project overview
├── CLAUDE.md               # This file — Claude context and instructions
└── .claude/
    ├── settings.json       # Claude Code settings (hooks, permissions)
    └── hooks/
        └── session-start.sh  # SessionStart hook for remote sessions
```

## Development Guidelines

- Keep the codebase simple and well-organized.
- Commit often with clear, descriptive messages.
- Prefer editing existing files over creating new ones unless necessary.

## Session Start Hook

A `SessionStart` hook is configured at `.claude/hooks/session-start.sh`. It runs automatically at the start of each remote Claude Code session.

- Currently a no-op (no dependencies to install).
- Update it when a package manager or build tool is added.

## Common Tasks

### Adding a dependency manager

If this project adopts a package manager, update `.claude/hooks/session-start.sh` to install dependencies. For example:

- **Node.js**: add `npm install` to the hook
- **Python**: add `pip install -r requirements.txt` to the hook

### Running tests

No test suite is configured yet. Add test commands here once one is set up.

### Linting

No linter is configured yet. Add lint commands here once one is set up.
