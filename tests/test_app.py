import io
import os
import tempfile
import unittest

from app import create_app


class EchoFilterTestCase(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        root = self.tempdir.name
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test-key", "DATABASE": os.path.join(root, "test.db"), "MODEL_PATH": os.path.join(root, "model.joblib"), "MODEL_METADATA_PATH": os.path.join(root, "report.json"), "TRAINING_DATA": os.path.join(os.path.dirname(__file__), "..", "data", "training_reviews.csv")})
        self.client = self.app.test_client()

    def tearDown(self):
        self.tempdir.cleanup()

    def register_and_login(self, username="alice"):
        self.client.post("/register", data={"username": username, "password": "safe-password"})
        return self.client.post("/login", data={"username": username, "password": "safe-password"}, follow_redirects=True)

    def test_auth_and_manual_analysis(self):
        self.assertEqual(self.client.get("/dashboard").status_code, 302)
        self.assertIn(b"Analyze one review", self.register_and_login().data)
        response = self.client.post("/analyze", data={"platform": "Amazon", "review_text": "The battery lasts six hours and delivery was quick."}, follow_redirects=True)
        self.assertIn(b"Batch #", response.data)
        self.assertIn(b"Download Excel report", response.data)

    def test_csv_validation_and_export(self):
        self.register_and_login()
        invalid = self.client.post("/upload", data={"review_file": (io.BytesIO(b"text\nhello\n"), "wrong.csv")}, content_type="multipart/form-data", follow_redirects=True)
        self.assertIn(b"review_text column", invalid.data)
        valid = self.client.post("/upload", data={"review_file": (io.BytesIO(b"review_text,platform\nBest product ever!!!,Amazon\n"), "reviews.csv")}, content_type="multipart/form-data", follow_redirects=False)
        self.assertEqual(valid.status_code, 302)
        exported = self.client.get(valid.headers["Location"] + "/export")
        self.assertEqual(exported.status_code, 200)
        self.assertEqual(exported.mimetype, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    def test_users_cannot_access_each_others_batches(self):
        self.register_and_login("alice")
        location = self.client.post("/analyze", data={"review_text": "A practical review with ordinary details."}).headers["Location"]
        self.client.post("/logout")
        self.register_and_login("bob")
        self.assertEqual(self.client.get(location).status_code, 404)


if __name__ == "__main__":
    unittest.main()
