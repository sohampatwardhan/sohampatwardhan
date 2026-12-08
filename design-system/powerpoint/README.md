# PowerPoint template

| File | What it is |
| --- | --- |
| `sohampatwardhan-template.potx` | The template. Open it in PowerPoint to start a new deck. |
| `sohampatwardhan-template-sample.pptx` | One slide per layout, to check the design at a glance. |
| `build-template.js`, `finish-template.py` | Scripts that generate both files. |

## Layouts

Title, Section, Title Only, Title and Body, Two Columns, Diagram (a navy panel for diagrams) and Closing.

The theme colors and fonts come from the [design system](../README.md). Install the fonts in [`../fonts/`](../fonts/) before using the template, or PowerPoint will substitute other fonts.

## Rebuild

Needs Node with `pptxgenjs` and Python 3. `PPTX_SKILL_DIR` points at the folder that holds the `apply_theme.js` helper.

```bash
NODE_PATH=<folder with node_modules> PPTX_SKILL_DIR=<skill folder> node build-template.js
python3 finish-template.py
```

## Known limits

- The rendering check was done in LibreOffice without Space Grotesk or Inter loaded, so it showed a serif fallback font. With the fonts installed in PowerPoint, text may wrap slightly differently.
- The diagram panel has square corners.
