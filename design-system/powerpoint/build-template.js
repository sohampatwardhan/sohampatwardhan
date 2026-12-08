// Builds the PowerPoint template (.potx) and a sample deck that shows every layout.
// The layouts live in layouts.js so any deck can reuse them.
//
//   NODE_PATH=<folder with pptxgenjs> node build-template.js
const { execFileSync } = require("child_process");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { setup } = require("./layouts.js");

const pres = new pptxgen();
setup(pres);
pres.title = "Soham Patwardhan template";
pres.author = "Soham Patwardhan";

const add = (masterName) => pres.addSlide({ masterName });

let s = add("Title");
s.addText("Presentation title", { placeholder: "title" });
s.addText("Template title slide", { placeholder: "subtitle" });
s.addText("Soham Patwardhan  |  Northeastern University  |  December 8, 2026", { placeholder: "author" });

s = add("Section");
s.addText("Part 1", { placeholder: "kicker" });
s.addText("Section divider", { placeholder: "title" });

s = add("Title Only");
s.addText("Title only", { placeholder: "title" });

s = add("Title and Body");
s.addText("Title and body", { placeholder: "title" });
s.addText(
  [
    { text: "First point stays short and plain", options: { bullet: true, breakLine: true } },
    { text: "Second point goes on its own line", options: { bullet: true, breakLine: true } },
    { text: "A sub-point is indented", options: { bullet: true, indentLevel: 1, breakLine: true } },
    { text: "Last point", options: { bullet: true } },
  ],
  { placeholder: "body" }
);

s = add("Two Columns");
s.addText("Two columns", { placeholder: "title" });
s.addText(
  [
    { text: "Left column", options: { bullet: true, breakLine: true } },
    { text: "Another point", options: { bullet: true } },
  ],
  { placeholder: "left" }
);
s.addText(
  [
    { text: "Right column", options: { bullet: true, breakLine: true } },
    { text: "Another point", options: { bullet: true } },
  ],
  { placeholder: "right" }
);

s = add("Diagram");
s.addText("Diagram on a navy panel", { placeholder: "title" });
s.addText("Caption or one-line takeaway goes here.", { placeholder: "caption" });

s = add("Closing");
s.addText("Questions?", { placeholder: "title" });
s.addText("name@example.com", { placeholder: "contact" });

(async () => {
  const sample = "sohampatwardhan-template-sample.pptx";
  await pres.writeFile({ fileName: sample });
  execFileSync(
    "python3",
    [path.join(__dirname, "postprocess.py"), sample, "--potx", "sohampatwardhan-template.potx"],
    { stdio: "inherit" }
  );
})();
