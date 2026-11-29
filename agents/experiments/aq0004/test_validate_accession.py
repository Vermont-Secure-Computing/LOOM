"""Synthetic-only checks. No historical or terrestrial data are implied."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from validate_accession import validate

class AccessionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.csv = Path(self.temp.name) / "sample.csv"
        self.manifest = Path(self.temp.name) / "manifest.json"
        self.sample = ("period,population_start,births,deaths,net_migration,population_end\n"
                       "2020,100,8,3,-2,103\n2021,103,7,4,1,107\n")
        self.meta = dict(record_id="synthetic-only", geography="synthetic",
                         observation_start="2020", observation_end="2021",
                         release_date="not applicable", retrieval_utc="not applicable",
                         source_url="not applicable", license="generated test fixture",
                         units="persons", status="provisional", sampling_frame="closed synthetic",
                         boundary_flux="net migration included",
                         tags=dict(P="synthetic", R="annual", Q="D: synthetic",
                                   M="unknown: provisional", E="bound"))

    def run_case(self, sample=None, tags=None):
        raw = (self.sample if sample is None else sample).encode("utf-8")
        self.csv.write_bytes(raw)
        manifest = dict(self.meta)
        if tags is not None:
            manifest["tags"] = tags
        manifest["sha256"] = hashlib.sha256(raw).hexdigest()
        self.manifest.write_text(json.dumps(manifest))
        return validate(self.manifest, self.csv)

    def test_positive(self):
        self.assertEqual(self.run_case()["status"], "PASS")

    def test_identity_mismatch(self):
        bad = self.sample.replace("2021,103,7,4,1,107", "2021,103,7,4,1,108")
        self.assertTrue(any("identity residual" in e for e in self.run_case(bad)["errors"]))

    def test_missing_tags(self):
        self.assertEqual(self.run_case(tags={"P": "synthetic"})["status"], "FAIL")

    def test_bad_digest(self):
        self.run_case()
        manifest = json.loads(self.manifest.read_text())
        manifest["sha256"] = "0" * 64
        self.manifest.write_text(json.dumps(manifest))
        self.assertTrue(any("sha256 mismatch" in e for e in validate(self.manifest, self.csv)["errors"]))

    def test_fractional_people(self):
        bad = self.sample.replace("2020,100,8,3,-2,103", "2020,100,8.5,3,-2,103")
        self.assertEqual(self.run_case(bad)["status"], "FAIL")

    def test_large_integers(self):
        # No floating-point loss for integer strings above 2**53
        large = 9007199254740993
        sample = ("period,population_start,births,deaths,net_migration,population_end\n"
                  f"2020,{large},1,0,0,{large+1}\n")
        self.assertEqual(self.run_case(sample)["status"], "PASS")

if __name__ == "__main__":
    unittest.main()
