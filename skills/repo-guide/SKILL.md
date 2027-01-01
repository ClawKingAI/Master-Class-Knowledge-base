---
name: repo-guide
description: "Find and use the documents stored in the Master-Class-Knowledge-base repository. Use when an agent needs to locate a file, read the markdown notes, or answer from the knowledge base without inventing missing facts."
---

# Master-Class-Knowledge-base

1. Read [AGENTS.md](../../AGENTS.md).
2. Read [README.md](../../README.md).
3. Open the matching file from the repository root. Markdown notes are [STATUS.md](../../STATUS.md), [REVELATIONS_EXECUTIVE_SUMMARY.md](../../REVELATIONS_EXECUTIVE_SUMMARY.md), and [REVELATIONS_SHAREABLE.md](../../REVELATIONS_SHAREABLE.md). The saved application form is [APPLICATION.html](../../APPLICATION.html). Other source files are PDF, DOCX, XLSX, RTFD, and PNG documents listed in the README.
4. Run the existing checks: this repository has no existing test suite. After changing agent-ready source files, run `python3 scripts/agent-ready/check_standard.py .` and `python3 scripts/agent-ready/test_agent_ready.py`.
5. Finish with the four-line completion report defined in [AGENTS.md](../../AGENTS.md).
