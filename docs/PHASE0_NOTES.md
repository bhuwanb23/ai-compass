# Phase 0 Bootstrap Notes

This file records environment-specific outcomes and decisions made while bootstrapping Phase 0. Update it as commands are run; do not put credentials here.

## Initial host inspection

- Workspace: `/home/user`.
- Python available initially: 3.13.18.
- Node available initially: v20.20.2.
- npm available initially: 10.8.2.
- Git available initially: 2.47.3.
- Python 3.11, Rust (`rustc`/`cargo`), and maturin were not found on the initial `PATH`.
- No global Git author identity was configured; do not create commits as the user without their identity.

## Decisions

- Use `/home/user/ai-compass` as the monorepo root and copy the existing product documentation into its `docs/` folder.
- Track `.env.example` files, not real `.env` files. No keys were supplied.
- Use relative `/api` in the frontend so the Vite development proxy works; avoid a browser-side localhost API URL.
- Add `pydantic-settings` to requirements because the shared configuration uses it; list `httpx` only once.
- Keep the Rust functions as no-op Phase 0 placeholders. Feature logic belongs to Phase 2.
