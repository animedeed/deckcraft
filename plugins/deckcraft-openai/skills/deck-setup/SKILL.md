---
name: deck-setup
description: Check Deckcraft's execution environment and recommend missing tools during plugin setup or first use. Use for onboarding, dependency checks and choosing optional verification tools for HTML or PowerPoint.
---

# Set up Deckcraft

Use the user's language, including Russian. Consult [the companion tool guide](../../TOOLS.md) for the documented installation links and [runtime notes](../../RUNTIME.md) for environment discovery.

1. Determine the current execution host and intended output (HTML, PPTX, both, or design-only). Infer the format from the request if possible. Check the current host's tools. In a ChatGPT web/mobile chat, check the attached execution environment, where available.
2. If building and a shell is available, run `<python> scripts/check_environment.py` once per unchanged execution environment from the installed plugin root. Use the host Python or an existing virtual environment. A nonzero exit can still yield a diagnostic report. A design-only task can proceed before this check.
3. Report what is ready, then offer only actionable missing items. Python and the libraries in `requirements.txt` are required for a build. Playwright and a Chromium browser are useful for automated HTML checks. PowerPoint is useful for a native slide show. Suggest Modern Web Guidance for custom web UI and animation when the skill is available on the user's surface. Reuse existing tools and use the links in the tool guide.
4. Offer a choice such as proceeding with the available tools or installing selected missing items. If all relevant tools are available, continue. If execution is unavailable in the current chat, continue with the brief and explain how to build in a supported environment. Installation requires the user's explicit request. Use an isolated environment for Python packages. The diagnostic is read-only.

For a first brief, give a short Tools paragraph even when the user asks for planning only. In that case a diagnostic is optional, and any unverified availability must be stated as conditional. Continue the original task whenever possible. Reuse a recent diagnostic in the same chat until the host changes. Run setup again on request.
