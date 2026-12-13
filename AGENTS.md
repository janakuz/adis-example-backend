\# Project Context: Local Smart Music Player Backend



\## Architecture \& Domain Rules

\- This is the stateless backend API for a hybrid Android music player.

\- Do NOT store or replicate local user music libraries (tracks, artists, or albums) on the server. Identify external albums strictly using their MusicBrainz ID (`mbid`) strings.

\- Follow the exact database schema defined in `@docs/erd.mmd` (`USER\_SUBSCRIPTION` and `SERVER\_RECOMMENDATION\_LOG`).

\- Match the exact class names, attributes, and method signatures defined in `@docs/class-diagram.puml`.



\## Tech Stack \& Standards

\- \*\*Language:\*\* Python 3.11+

\- \*\*Framework:\*\* FastAPI with Pydantic models for request/response validation.

\- \*\*Database:\*\* PostgreSQL

\- \*\*Audio DSP:\*\* Use `librosa` only inside the isolated `AudioAnalytics` service class.



\## Security \& Constraints

\- Never hardcode API keys (Google Play Billing, Last.fm, MusicBrainz) or database URLs. Always load them from environment variables (`.env`).

\- Always verify `subscription\_status == True` and `token\_expiration` before executing `PlaylistSequencer` logic.

\- When implementing a feature, first generate `pytest` unit tests matching the Gherkin acceptance criteria in `@docs/user-stories.md`.





