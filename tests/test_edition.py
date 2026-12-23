"""Compatibility entry point for gnn_research.test_edition.

The shared publication inventory check is extended here for this repository's
registered cover plates, in-text panels and three additional evidence figures.
All scientific checks are inherited unchanged from the vendored test class.
"""
from pathlib import Path
import json
import math
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]
from gnn_research.test_edition import ManuscriptTests as _SharedManuscriptTests  # noqa: E402

ROOT = base
PAPER = ROOT / "docs/manuscript"


class ManuscriptTests(_SharedManuscriptTests):
    def test_publication_inputs(self) -> None:
        pilot = json.loads((ROOT / "evidence/pilot.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())["figures"]
        summary = json.loads((ROOT / "evidence/generative.json").read_bytes())
        spec = summary["spec"]
        data = summary["phases"]["heldout"]
        names = [spec["baseline"], spec["proposal"]]
        names.extend(name for name in data["scores"] if name not in names)
        direction = "Lower" if spec["direction"] == "min" else "Higher"
        held = dict(
            title="Held-out performance",
            unit=spec["unit"],
            labels=[name.replace("_", " ") for name in names],
            values=[data["scores"][k]["mean"] for k in names],
            caption=(
                f"Mean {spec['unit']} across the {data['n']} held-out worlds. "
                f"{direction} values are preferred; whiskers show ±1 SE and the first "
                "two rows form the paired comparison."
            ),
        )
        if (ROOT / "domain.json").exists():
            paired = rows.pop()
            self.assertEqual(paired["filename"], "paired.png")
            text = (PAPER / "04_discussion.md").read_text()
            for field in (paired["label"], paired["caption"], paired["metadata"]["alt_text"]):
                self.assertIn(field, text)
        self.assertEqual(len(rows), 10)
        self.assertEqual(len(pilot["panels"]), 4)
        base_rows = rows[:7]
        self.assertEqual(
            [row["label"] for row in rows[7:]],
            ["fig:protocol", "fig:sensitivity", "fig:filter-gap"],
        )
        extra = json.loads((ROOT / "evidence/robustness.json").read_text())
        panels = pilot["panels"] + [
            extra["panel"],
            json.loads((ROOT / "evidence/extension.json").read_text())["plot"],
            held,
        ]
        for i, (panel, row) in enumerate(zip(panels, base_rows, strict=True), 1):
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(panel["values"])
            self.assertTrue(
                all(
                    type(n) in (int, float) and math.isfinite(n)
                    for n in panel["values"]
                )
            )
            self.assertEqual(panel["caption"].strip().replace("\n", " "), row["caption"])
            self.assertGreater((PAPER / "figures" / row["filename"]).stat().st_size, 3000)
            chapter = (
                PAPER / ("00" + chr(96 + i) + "_plate.md" if i < 5 else "03_results.md")
            ).read_text()
            self.assertIn(row["label"], chapter)
            self.assertIn(row["caption"], chapter)
            self.assertIn(row["metadata"]["alt_text"], chapter)
        for row in rows[7:]:
            self.assertIn(row["label"], "\n".join(p.read_text() for p in PAPER.glob("0*.md")))
            self.assertGreater(
                (PAPER / "figures" / row["filename"]).stat().st_size, 3000
            )
        self.assertTrue((PAPER / "figures/cover.png").is_file())


# Keep the shared class out of unittest's module scan so only this updated
# inventory class is collected; all of its methods are inherited unchanged.
del _SharedManuscriptTests


if __name__ == "__main__":
    unittest.main()
