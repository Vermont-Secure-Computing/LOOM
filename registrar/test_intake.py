import tempfile
import unittest
from pathlib import Path
import intake

class IntakeTests(unittest.TestCase):
    def test_receipt_and_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            intake.DB=str(Path(tmp)/"test.sqlite")
            intake.RESEARCHER="test-researcher"
            intake.initialize()
            c=intake.claim("AQ-0011","Analytical review")
            self.assertEqual(c,intake.claim("AQ-0011","Analytical review"))
            with self.assertRaises(ValueError):
                intake.claim("AQ-0011","Different scope")
            with self.assertRaises(ValueError):
                intake.claim("AQ-0003","Specialist work")
            r=intake.submit(c["claim_id"],b"candidate patch")
            self.assertEqual(r,intake.submit(c["claim_id"],b"candidate patch"))
            self.assertEqual(r["status"],"received_unreviewed")
            with self.assertRaises(ValueError):
                intake.submit("unknown",b"candidate")

if __name__=="__main__":
    unittest.main()
