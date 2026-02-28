---
trigger: always_on
---

For every bug fix or update, create a `.md` log in `docs/ai-logs/` using the format `YYYY-MM-DD__HH:MM__title.md`.

**Each file must include:**

1. **Context:** Describe the issue and paste relevant error traces.
2. **Implementation:** List exact file paths changed and logic used.
3. **Files Affected:** Explicitly list file paths for easy scanning in future.
4. **Verification:** Provide the specific terminal commands to verify the fix.
5. **Technical Debt:** Flag any "quick fixes" or potential side effects for future reference.