# website

Static site built with Vite. `build/project_data.py` writes `public/data.json` only from validated results; `build/check_projection.py` compares it back.

```
npm ci
npm run build     # writes dist/
npm run check     # projection check
npm run preview   # serves on 127.0.0.1
```

Set `SITE_BASE` to the path the host serves the site under before building (default `./`). `tools/check_export.py <file>` checks an exported file's provenance.
