"""Keep historical evidence and verify the preprint metadata at release."""

from pathlib import Path
import hashlib
import json
import re
import struct
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT / "packages"), str(ROOT)]
from gnn_research import test_publication as previous


class PublicationTests(previous.PublicationTests):
    def test_unreleased_author_metadata(self):
        """Compare the historical reservation with the final DOI and byline."""
        r = json.loads((ROOT / "docs/manuscript/reservation.json").read_bytes())
        self.assertFalse(r["submitted"])
        self.assertEqual(r["file_count"], 0)
        self.assertEqual(
            r["title"], json.loads((ROOT / "evidence/pilot.json").read_bytes())["title"]
        )
        self.assertEqual(r["doi"], "10.5281/zenodo." + str(r["deposition_id"]))
        self.assertEqual(
            r["doi"], json.loads((ROOT / "publication.json").read_bytes())["doi"]
        )
        text = (ROOT / "docs/manuscript/config.yaml").read_text()
        for line in [
            "email: daniel@activeinference.institute",
            "orcid: 0000-0001-6232-9096",
            "release_status: published",
            "doi: " + r["doi"],
        ]:
            self.assertIn(line, text)
        self.assertNotIn("(reserved)", text)
        self.assertNotIn("doi_status:", text)

    def test_citation(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        x = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(project["version"], x["version"])
        for key in ["doi", "version", "title"]:
            self.assertIn(x[key], (ROOT / "CITATION.cff").read_text())
        self.assertEqual(
            (ROOT / "README.md").read_text().splitlines()[0], "# " + x["title"]
        )

    def test_sensitivity_bindings(self):
        data = json.loads((ROOT / "data/measurements.json").read_bytes())
        self.assertIn("exploratory/margins.json", data["exploratory_sources"])
        for k, v in data["exploratory_sources"].items():
            self.assertEqual(
                hashlib.sha256((ROOT / k).read_bytes()).hexdigest(), v["sha256"]
            )
            self.assertEqual(json.loads((ROOT / k).read_bytes()), v["data"])
        if (ROOT / "domain.json").exists():
            for k in ("primary", "second"):
                x = json.loads((ROOT / "exploratory" / (k + ".json")).read_bytes())
                old = json.loads(
                    (ROOT / "evidence" / ("public-" + k + ".json")).read_bytes()
                )
                self.assertEqual(x["labels"], old["labels"])
                self.assertTrue(x["exploratory"])
                self.assertFalse(x["smoke"])
                self.assertEqual(x["n"], 512)
                self.assertEqual(len(x["levels"]) * 2, len(x["cells"]))
                for i, name in ((0, "stress"), (len(x["levels"]) - 1, "restored")):
                    self.assertEqual(
                        x["cells"][i]["gain"], old["phases"][name]["summary"]["gain"]
                    )

    def test_figure_inventory_and_representations(self):
        registry = json.loads(
            (ROOT / "docs/manuscript/figures/figure_registry.json").read_bytes()
        )["figures"]
        domain = (ROOT / "domain.json").exists()
        pngs = sorted((ROOT / "docs/manuscript/figures").glob("*.png"))
        self.assertEqual(len(pngs), 11 + int(domain))
        self.assertEqual(len(registry), 10 + int(domain))
        self.assertEqual({row["filename"] for row in registry}, {p.name for p in pngs} - {"cover.png"})
        body = "\n".join(
            p.read_text() for p in sorted((ROOT / "docs/manuscript").glob("0*.md"))
        )
        for row in registry:
            self.assertTrue(row["metadata"]["alt_text"].strip())
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            for field in (row["label"], row["caption"], row["metadata"]["alt_text"]):
                self.assertIn(field, body)
            self.assertIn("@" + row["label"], body)
        for png in pngs:
            raw = png.read_bytes()
            width, height = struct.unpack(">II", raw[16:24])
            self.assertGreaterEqual(width, 1800, png.name)
            self.assertGreaterEqual(height, 650, png.name)
            self.assertEqual(raw[25], 2, png.name)
        cover = json.loads((ROOT / "publication.json").read_bytes())
        config_text = " ".join((ROOT / "docs/manuscript/config.yaml").read_text().split())
        self.assertIn(" ".join(cover["alt"].split()), config_text)

    def test_new_figures_are_data_bound(self):
        rows = {
            row["label"]: row
            for row in json.loads(
                (ROOT / "docs/manuscript/figures/figure_registry.json").read_bytes()
            )["figures"]
        }
        summary = json.loads((ROOT / "evidence/public-summary.json").read_bytes())
        audit = json.loads((ROOT / "evidence/public-audit.json").read_bytes())
        generative = json.loads((ROOT / "evidence/generative.json").read_bytes())
        robust = json.loads((ROOT / "evidence/robustness.json").read_bytes())
        model = json.loads((ROOT / "evidence/model-study.json").read_bytes())
        contrast = generative["phases"]["heldout"]["contrast"]
        protocol_alt = rows["fig:protocol"]["metadata"]["alt_text"]
        self.assertIn(str(summary["pairs"]), protocol_alt)
        self.assertIn(str(summary["ties"]), protocol_alt)
        self.assertIn(str(audit["categorical_probes"]), protocol_alt)
        self.assertIn(f"{audit['settings']} settings with restored", protocol_alt)
        self.assertIn(
            f"{len(audit['rejected_corruptions'])} corruption classes rejected",
            protocol_alt,
        )
        self.assertIn(f"{contrast['mean']:.5f}", protocol_alt)
        self.assertIn(f"{contrast['se']:.5f}", protocol_alt)
        sensitivity_alt = rows["fig:sensitivity"]["metadata"]["alt_text"]
        for case in robust["cases"].values():
            for scenario in case["scenarios"]:
                counts = scenario["counts"]
                self.assertIn(
                    f"{scenario['fresh_cost_multiplier']}x fresh {counts['fresh']}/101 repeat {counts['repeat']} stop {counts['stop']}",
                    sensitivity_alt,
                )
        filter_alt = rows["fig:filter-gap"]["metadata"]["alt_text"]
        self.assertIn(f"{model['strict_gap_count']} of {model['filter_count']}", filter_alt)
        self.assertIn(
            f"{model['filters'][model['largest_gap']]['gap_nats']:.6f}", filter_alt
        )
        held_alt = rows["fig:panel7"]["metadata"]["alt_text"]
        self.assertIn(f"+{contrast['mean']:.5f}", held_alt)
        self.assertIn(f"SE {contrast['se']:.5f}", held_alt)
        cover = json.loads((ROOT / "publication.json").read_bytes())
        self.assertIn(f"{contrast['mean']:.5f}", cover["alt"])
        self.assertIn(
            f"{model['strict_gap_count']} of {model['filter_count']} passive filters",
            cover["alt"],
        )
        self.assertIn("Scope: synthetic finite models", cover["alt"])

    def test_formal_blocks_equations_and_tables(self):
        files = sorted((ROOT / "docs/manuscript").glob("0*.md"))
        body = "\n".join(path.read_text() for path in files)
        self.assertNotRegex(
            body, r"\b(Definition|Proposition|Theorem|Lemma|Corollary|Example|Remark|Axiom|Claim)\s+\d+\b"
        )
        self.assertNotRegex(body, r"\\(?:tag|nonumber|notag)\b")
        blocks = re.findall(
            r"^::: \{#((?:def|prop|lem|thm|cor|rem|ax|claim|ex):[\w-]+) \.(\w+) title=\"([^\"]+)\"\}",
            body,
            re.M,
        )
        self.assertGreaterEqual(len(blocks), 9)
        self.assertEqual(len(blocks), len({b[0] for b in blocks}))
        self.assertEqual(len(re.findall(r"^::: \{", body, re.M)), len(blocks))
        self.assertEqual(len(re.findall(r"^:::\s*$", body, re.M)), len(blocks))
        for label, kind, title in blocks:
            self.assertTrue(title.strip())
            self.assertIn("." + kind, body)
            self.assertIn("@" + label, body)
        ids = re.findall(
            r"\#((?:def|prop|lem|thm|cor|rem|ax|claim|ex|eq|fig|tbl):[\w-]+)",
            body,
        )
        self.assertEqual(len(ids), len(set(ids)))
        refs = set(
            re.findall(
                r"@((?:def|prop|lem|thm|cor|rem|ax|claim|ex|eq|fig|tbl):[\w-]+)",
                body,
            )
        )
        self.assertFalse(refs - set(ids))
        self.assertFalse(set(ids) - refs)
        equations = re.findall(r"\{#eq:([\w-]+)\}", body)
        self.assertGreaterEqual(len(equations), 15)
        for key in equations:
            self.assertIn("@eq:" + key, body)
        tables = re.findall(r"\{#tbl:([\w-]+)\}", body)
        self.assertGreaterEqual(len(tables), 9)
        for key in tables:
            self.assertIn("@tbl:" + key, body)
        for label in re.findall(r"\{#fig:([\w-]+)\}", body):
            self.assertIn("@fig:" + label, body)

    def test_tie_table_matches_public_summary(self):
        summary = json.loads((ROOT / "evidence/public-summary.json").read_bytes())
        margins = json.loads((ROOT / "exploratory/margins.json").read_bytes())
        text = (ROOT / "docs/manuscript/04_discussion.md").read_text()
        total = 0
        for key, value in margins.items():
            domain = key.removeprefix("gnn-domain-").replace("-", " ").capitalize()
            domain = {
                "Replication design": "Replication design",
                "Proof repair": "Proof repair",
                "Supply chains": "Supply chains",
                "Causal discovery": "Causal discovery",
                "Case law": "Case law",
            }.get(domain, domain)
            if domain == "Replication design":
                pass
            first = summary["studies"][value["primary"]["study"]]["phases"]
            second = summary["studies"][value["second"]["study"]]["phases"]
            counts = [
                first["mechanism"]["ties"],
                first["stress"]["ties"],
                second["mechanism"]["ties"],
                second["stress"]["ties"],
            ]
            total += sum(counts)
            row_label = {
                "gnn-domain-bees": "Bees",
                "gnn-domain-replication-design": "Replication design",
                "gnn-domain-proof-repair": "Proof repair",
                "gnn-domain-music": "Music",
                "gnn-domain-supply-chains": "Supply chains",
                "gnn-domain-astronomy": "Astronomy",
                "gnn-domain-ants": "Ants",
                "gnn-domain-causal-discovery": "Causal discovery",
                "gnn-domain-transit": "Transit",
                "gnn-domain-case-law": "Case law",
            }[key]
            self.assertIn(
                f"| {row_label} | {counts[0]} | {counts[1]} | {counts[2]} | {counts[3]} |",
                text,
            )
        self.assertEqual(total, summary["ties"])

    def test_component_bindings(self):
        for p, h in json.loads((ROOT / "publication.json").read_bytes())[
            "components"
        ].items():
            self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest(), h, p)


if __name__ == "__main__":
    unittest.main()
