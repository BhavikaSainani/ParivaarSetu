import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from jose import jwt  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.core.security import create_token  # noqa: E402
from app.services.eligibility import _cmp, _describe  # noqa: E402
from app.services.relationships import inverse_type  # noqa: E402


class TestSecurity(unittest.TestCase):
    def test_create_token_roundtrip(self):
        token = create_token("user-123", "CITIZEN")
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        self.assertEqual(payload["sub"], "user-123")
        self.assertEqual(payload["role"], "CITIZEN")
        self.assertIn("exp", payload)


class TestEligibilityComparators(unittest.TestCase):
    def test_numeric_and_range_operators(self):
        self.assertTrue(_cmp(">=", 62, 60))
        self.assertFalse(_cmp("<", 62, 60))
        self.assertTrue(_cmp("between", 25, [18, 35]))
        self.assertFalse(_cmp("between", 40, [18, 35]))

    def test_membership_and_string_operators(self):
        self.assertTrue(_cmp("==", "Ahmedabad", "ahmedabad"))
        self.assertTrue(_cmp("in", "BPL", ["AAY", "bpl"]))
        self.assertTrue(_cmp("not_in", "APL", ["AAY", "BPL"]))
        self.assertTrue(_cmp("contains", "Gujarat State", "gujarat"))

    def test_existence_boolean_and_unknown_values(self):
        self.assertTrue(_cmp("exists", "GJ-AHM-26-000001", None))
        self.assertFalse(_cmp("exists", "", None))
        self.assertTrue(_cmp("is_true", True, None))
        self.assertTrue(_cmp("is_false", False, None))
        self.assertIsNone(_cmp(">=", None, 60))

    def test_rule_description_messages(self):
        rule = {"field": "age", "op": ">=", "value": 60, "label": "Age 60 or above"}
        self.assertIn("met", _describe(rule, 65, True))
        self.assertIn("not met", _describe(rule, 45, False))
        self.assertIn("information missing", _describe(rule, None, None))


class TestRelationshipInverse(unittest.TestCase):
    def test_parent_child_and_sibling_inverses(self):
        female = SimpleNamespace(gender="FEMALE")
        male = SimpleNamespace(gender="MALE")
        self.assertEqual(inverse_type("FATHER", female), "DAUGHTER")
        self.assertEqual(inverse_type("MOTHER", male), "SON")
        self.assertEqual(inverse_type("SON", female), "MOTHER")
        self.assertEqual(inverse_type("BROTHER", female), "SISTER")
        self.assertEqual(inverse_type("SPOUSE", male), "SPOUSE")
        self.assertEqual(inverse_type("GUARDIAN", female), "WARD")


if __name__ == "__main__":
    unittest.main()
