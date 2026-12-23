"""Compatibility entry point for gnn_research.test_integration.

The shared integration checks are inherited unchanged; only the registered
image count is updated for this repository's added evidence figures.
"""
from pathlib import Path
import sys
import unittest
from struct import unpack

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]
from gnn_research.test_integration import PublicationIntegration as _SharedIntegration  # noqa: E402

ROOT = base


class PublicationIntegration(_SharedIntegration):
    def test_all_registered_images(self):
        for f in (ROOT / "docs/manuscript/figures").glob("*.png"):
            png = f.read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            w, h = unpack(">II", png[16:24])
            self.assertGreaterEqual(w, 1800)
            self.assertGreaterEqual(h, 650)
        self.assertEqual(
            len(list((ROOT / "docs/manuscript/figures").glob("*.png"))),
            11 + int((ROOT / "domain.json").exists()),
        )


# Prevent unittest from collecting the unmodified shared class separately.
del _SharedIntegration


if __name__ == "__main__":
    unittest.main()
