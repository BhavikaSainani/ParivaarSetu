import os
import unittest
from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from app.core.config import Settings  # noqa: E402
from app.services.common import DISTRICT_CODES, age_on, jsonable, normalize_name  # noqa: E402


class TestConfig(unittest.TestCase):
    def test_database_url_normalization(self):
        s1 = Settings(DATABASE_URL="postgres://user:pass@host:5432/db")
        s2 = Settings(DATABASE_URL="postgresql://user:pass@host:5432/db")
        s3 = Settings(DATABASE_URL="postgresql+psycopg://user:pass@host:5432/db")
        self.assertEqual(s1.DATABASE_URL, "postgresql+psycopg://user:pass@host:5432/db")
        self.assertEqual(s2.DATABASE_URL, "postgresql+psycopg://user:pass@host:5432/db")
        self.assertEqual(s3.DATABASE_URL, "postgresql+psycopg://user:pass@host:5432/db")

    def test_optional_integration_flags(self):
        s_off = Settings(DATABASE_URL="postgresql://u:p@h/db")
        self.assertFalse(s_off.cloudinary_enabled)
        self.assertFalse(s_off.smtp_enabled)

        s_on = Settings(
            DATABASE_URL="postgresql://u:p@h/db",
            CLOUDINARY_CLOUD_NAME="demo",
            CLOUDINARY_API_KEY="key",
            CLOUDINARY_API_SECRET="secret",
            SMTP_HOST="smtp.example.com",
            SMTP_USER="mailer",
            SMTP_PASSWORD="pw",
        )
        self.assertTrue(s_on.cloudinary_enabled)
        self.assertTrue(s_on.smtp_enabled)


class TestCommonHelpers(unittest.TestCase):
    def test_normalize_name_strips_honorifics_and_variants(self):
        self.assertEqual(normalize_name("Shri Rajeshbhai Patel"), "rajesbai patel")
        self.assertEqual(normalize_name("  Smt. Meera   Sharma "), "mira sarma")
        self.assertEqual(normalize_name(""), "")

    def test_age_on_exact_and_missing(self):
        self.assertIsNone(age_on(None, date(2026, 11, 1)))
        self.assertEqual(age_on(date(2000, 11, 15), date(2026, 11, 14)), 25)
        self.assertEqual(age_on(date(2000, 11, 15), date(2026, 11, 15)), 26)

    def test_jsonable_converts_nested_types(self):
        uid = UUID("12345678-1234-5678-1234-567812345678")
        dt = datetime(2026, 11, 20, 10, 30, tzinfo=timezone.utc)
        payload = {"id": uid, "amount": Decimal("1250.50"), "created_at": dt, "items": [date(2026, 11, 20)]}
        encoded = jsonable(payload)
        self.assertEqual(encoded["id"], str(uid))
        self.assertEqual(encoded["amount"], 1250.5)
        self.assertEqual(encoded["created_at"], "2026-11-20T10:30:00+00:00")
        self.assertEqual(encoded["items"], ["2026-11-20"])

    def test_gujarat_district_codes_present(self):
        self.assertEqual(DISTRICT_CODES["Ahmedabad"], "AHM")
        self.assertEqual(DISTRICT_CODES["Surat"], "SUR")
        self.assertGreaterEqual(len(DISTRICT_CODES), 33)


if __name__ == "__main__":
    unittest.main()
