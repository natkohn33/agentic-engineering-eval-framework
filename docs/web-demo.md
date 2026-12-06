# Web demo deployment

The repository exports a real WSGI application at `app.py`, with the Flask instance implemented in
`aeef.web`. `tool.vercel.entrypoint` is `app:app`; `vercel.json` selects Flask and installs the project
with hash-locked runtime dependencies. This resolves the missing-entry-point deployment error.

Run locally from the repository root:

```bash
python -m pip install --require-hashes -r requirements-web.lock
python -m pip install --no-deps .
python -m flask --app app run --port 8765
```

The web demo needs no API key. Each scenario invokes the existing baseline; the comparison table
reads the committed GPT-6.1 Terra report. The public page never makes live AI calls. Live evaluation
remains the separate, explicitly invoked GitHub workflow.

Security review: paths are chosen from an explicit fixed fixture map; GET routes are read-only;
unknown routes and mutation methods fail; no request body is evaluated; logs are rendered with
textContent, never innerHTML; template output is autoescaped; CSP restricts script/style/connect to
same origin; source observations and expected outputs remain separated. Public data is synthetic.
Bounded fixed inputs keep request work small. There is no user upload, session, account or secret UI.

The deployment bundle explicitly includes required fixtures and the report. Public assets use
Vercel's public directory. The same asset paths work through Flask during local verification.

Design reference: full-screen technical workspace, pure white, navy text/log surface, blue active
scenario and run button, thin gray panel/table dividers, 6px corners, Arial/Helvetica typography.
Desktop uses a fixed scenario rail and flexible evidence/result pane; narrow screens stack them.
No decorative assets or raster UI are shipped. All metrics, logs, buttons and tables are native code.

## Visual and functional verification

The complete-screen reference (`exec-5a096dc8-0083-4a2d-9bcb-02511d616079.png`) and browser screenshots
were inspected together. Browser verification used Chrome through the Browser connector, without a
Playwright fallback. Desktop target was 1487×1058; the browser's scrollbar-adjusted full-page capture
was 1472×1072. Mobile target was 390×844; no horizontal document overflow was observed.

| Comparison point | Verification |
|---|---|
| Copy | Header, headline, scenario labels, run action, result labels, table and synthetic disclaimer match the reference |
| Layout | Scenario rail and evidence/result pane align on desktop; table follows below |
| Typography | Deliberate heading, body, control, monospace log and table scales; no browser-default controls |
| Palette | White background, navy text/log, blue selection and button, gray dividers preserved |
| Container and spacing | Thin outlined 6px panels; consistent gutters; native table rather than screenshot UI |
| Mobile | Stacked workspace, scrollable two-column scenario selector, readable result/table; no horizontal overflow |
| Interaction | Boot case returns initialization/e1; conflicting signals return unknown/abstained with next diagnostic step |

Intentional state difference: initial results stay neutral until the user selects Run diagnostic;
after execution the result matches the reference's populated state. There are no decorative assets,
charts or rasterized controls. Browser extension overlays are outside the application. No material
visual mismatch remains in the tested layout. Above-the-fold copy has no unapproved additions.
