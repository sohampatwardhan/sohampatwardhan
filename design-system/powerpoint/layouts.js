// Soham Patwardhan PowerPoint layouts. Shared by every deck.
//
//   const { setup } = require("<design-system>/powerpoint/layouts.js");
//   const pres = new (require("pptxgenjs"))();
//   const { C, W, H } = setup(pres);        // sets 16:9 wide, theme fonts, defines the layouts
//   ... pres.addSlide({ masterName: "Title and Body" }) ...
//   await pres.writeFile({ fileName: "deck.pptx" });
//   then:  python3 <design-system>/powerpoint/postprocess.py deck.pptx
//
// Colors and fonts come from ../tokens.json (see the "powerpoint" section).
const tokens = require("../tokens.json");

const hex = (name) => tokens.colors[name].hex.replace("#", "").toUpperCase();
const slot = tokens.powerpoint.slots;
const extra = tokens.powerpoint.extraColors;

const THEME = {
  name: tokens.powerpoint.themeName,
  headFontFace: tokens.fonts.heading.family,
  bodyFontFace: tokens.fonts.body.family,
  colors: Object.assign(
    Object.fromEntries(Object.entries(slot).map(([k, v]) => [k, hex(v)])),
    Object.fromEntries(Object.entries(extra).map(([k, v]) => [k, v.replace("#", "").toUpperCase()]))
  ),
};

const W = 13.333;
const H = 7.5;
const MX = 0.7; // side margin
const CW = W - 2 * MX; // content width

function setup(pres) {
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  // Scheme slots: text1 = dk1 navy, background1 = lt1 paper, text2 = dk2 navylight,
  // background2 = lt2 tint, accent1 = gold, accent2 = orange.

  const darkBackground = () => ({ rect: { x: 0, y: 0, w: W, h: H, fill: { color: C.text1 } } });

  // Title bar on every content layout: navy bar with a gold stripe under it.
  const titleBar = () => [
    { rect: { x: 0, y: 0, w: W, h: 1.3, fill: { color: C.text1 } } },
    { rect: { x: 0, y: 1.3, w: W, h: 0.07, fill: { color: C.accent1 } } },
    {
      placeholder: {
        options: {
          name: "title", type: "title", x: MX, y: 0.2, w: CW, h: 0.9,
          fontSize: 36, bold: true, color: C.background1, align: "left", valign: "middle", margin: 0,
        },
        text: "Slide title",
      },
    },
  ];

  const bodyPh = (name, x, y, w, h, extraOpts = {}) => ({
    placeholder: {
      options: Object.assign(
        { name, type: "body", x, y, w, h, fontSize: 20, color: C.text1, align: "left", valign: "top", margin: 0 },
        extraOpts
      ),
      text: "Click to add text",
    },
  });

  const pageNumber = { x: W - 1.2, y: H - 0.55, w: 0.6, h: 0.3, color: C.text1, fontSize: 12, align: "right" };

  pres.defineSlideMaster({
    title: "Title",
    objects: [
      darkBackground(),
      {
        placeholder: {
          options: {
            name: "title", type: "title", x: 0.9, y: 2.0, w: W - 1.8, h: 1.7,
            fontSize: 48, bold: true, color: C.background1, align: "left", valign: "bottom", margin: 0,
          },
          text: "Presentation title",
        },
      },
      bodyPh("subtitle", 0.9, 3.9, W - 1.8, 0.9, { fontSize: 24, color: C.accent1 }),
      bodyPh("author", 0.9, 5.7, W - 1.8, 0.9, { fontSize: 18, color: C.background1 }),
    ],
  });

  pres.defineSlideMaster({
    title: "Section",
    objects: [
      darkBackground(),
      bodyPh("kicker", 0.9, 2.6, W - 1.8, 0.6, { fontSize: 20, color: C.accent1 }),
      {
        placeholder: {
          options: {
            name: "title", type: "title", x: 0.9, y: 3.2, w: W - 1.8, h: 1.5,
            fontSize: 44, bold: true, color: C.background1, align: "left", valign: "top", margin: 0,
          },
          text: "Section title",
        },
      },
    ],
  });

  pres.defineSlideMaster({ title: "Title Only", objects: titleBar(), slideNumber: pageNumber });

  pres.defineSlideMaster({
    title: "Title and Body",
    objects: [...titleBar(), bodyPh("body", MX, 1.85, CW, 4.9)],
    slideNumber: pageNumber,
  });

  pres.defineSlideMaster({
    title: "Two Columns",
    objects: [
      ...titleBar(),
      bodyPh("left", MX, 1.85, CW / 2 - 0.3, 4.9),
      bodyPh("right", MX + CW / 2 + 0.3, 1.85, CW / 2 - 0.3, 4.9),
    ],
    slideNumber: pageNumber,
  });

  // Diagram: a navy panel so diagrams look the same on a light slide.
  pres.defineSlideMaster({
    title: "Diagram",
    objects: [
      ...titleBar(),
      { rect: { x: MX, y: 1.8, w: CW, h: 4.3, fill: { color: C.text1 } } },
      bodyPh("caption", MX, 6.3, CW - 0.8, 0.7, { fontSize: 16 }),
    ],
    slideNumber: pageNumber,
  });

  pres.defineSlideMaster({
    title: "Closing",
    objects: [
      darkBackground(),
      {
        placeholder: {
          options: {
            name: "title", type: "title", x: 0.9, y: 2.6, w: W - 1.8, h: 1.3,
            fontSize: 48, bold: true, color: C.background1, align: "left", valign: "bottom", margin: 0,
          },
          text: "Questions?",
        },
      },
      bodyPh("contact", 0.9, 4.2, W - 1.8, 1.2, { fontSize: 20, color: C.accent1 }),
    ],
  });

  return { C, W, H, MX, CW, THEME };
}

module.exports = { setup, THEME, W, H, MX, CW };
