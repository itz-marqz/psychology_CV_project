# CLAUDE.md

## Anti-Sterile UI Rule
- Unslop removes only cheap AI cliches: stock purple gradients, pointless blur/glow, uniform SaaS card grids.
- NEVER make UI boring or monotone as a side effect of cleanup.
- NEVER silently remove 3D, Canvas, WebGL or complex interactive elements.
- Major redesign or removal of such elements requires 2-3 concepts approved by the user first.

## Verification First
- Backend (`julia-telegram-bot`): run `pytest` and keep it green before reporting done.
- Frontend (`julia-cv-site`): verify with Playwright MCP at 1440px and 390px; zero console errors required.

## Project Notes
- `julia-cv-site/app.py` serves only `index.html` and files under `images/`. Keep site assets there.
- Never commit `.zip` archives, `.DS_Store`, personal documents (contracts, passports) or `.env`.
- Bot tests: `cd julia-telegram-bot && python3 -m pytest tests`. `pytest` is not in `requirements.txt` (deploy manifest).
