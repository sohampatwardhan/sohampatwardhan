# PowerPoint

| File | What it is |
| --- | --- |
| `sohampatwardhan-template.potx` | The template. Open it in PowerPoint to start a new deck. |
| `sohampatwardhan-template-sample.pptx` | One slide per layout, to check the design at a glance. |
| `layouts.js` | The layouts as code. Any deck script can reuse them. |
| `postprocess.py` | Writes the theme colors into a generated deck and puts the design in the real slide master (paper background, title bar with gold stripe, title and body text styles, orange bullets). Layouts inherit from the master; Title, Section and Closing use a navy background. Also makes the `.potx`. |
| `build-template.js` | Builds the sample deck and the template. |

## Slide master

The look lives in the slide master, so editing it in PowerPoint (View > Slide Master) restyles every layout. The `.potx` is saved from that master. Change colors and fonts in `tokens.json`, not by hand, then rebuild.

## Layouts

Title, Section, Title Only, Title and Body, Two Columns, Diagram (a light gray panel for diagrams) and Closing.

Colors and fonts come from [`../tokens.json`](../tokens.json). Install the fonts in [`../fonts/`](../fonts/) before using the template, or PowerPoint will substitute other fonts.

## Build your own deck from code

Needs Node with `pptxgenjs` and Python 3. No other tools.

```js
const pptxgen = require("pptxgenjs");
const { setup } = require("<design-system>/powerpoint/layouts.js");

const pres = new pptxgen();
setup(pres);                                   // wide 16:9, theme fonts, all layouts
const s = pres.addSlide({ masterName: "Title and Body" });
s.addText("My title", { placeholder: "title" });
s.addText([{ text: "A point", options: { bullet: true } }], { placeholder: "body" });
await pres.writeFile({ fileName: "deck.pptx" });
```

```bash
python3 <design-system>/powerpoint/postprocess.py deck.pptx
```

Fill placeholders by name (`title`, `body`, `subtitle`, `author`, `left`, `right`, `caption`, and so on) and never set position, size or color on them, so the layout stays in charge.

## Rebuild the template

```bash
NODE_PATH=<folder with node_modules> node build-template.js
```

## Known limits

- The rendering check was done in LibreOffice without Space Grotesk or Inter loaded, so it showed a serif fallback font. With the fonts installed in PowerPoint, text may wrap slightly differently.
- The diagram panel has square corners.
