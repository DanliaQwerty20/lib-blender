from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import os

from fastapi.testclient import TestClient
import app


class PanelTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        data = Path(folder.name)
        queue = app.PublicationQueue(data / "test.sqlite")
        queue.initialize()
        sandbox = patch.multiple(app, DATA=data, queue=queue, LIVE=False, PASSWORD="test", BASE="")
        sandbox.start()
        self.addCleanup(sandbox.stop)
        self.client = TestClient(app.app, headers={"Origin": "http://testserver"})
        self.client.auth = ("admin", "test")

    def test_isolation(self):
        self.assertEqual(TestClient(app.app).get(app.API).status_code, 401)
        self.assertEqual(self.client.post(app.API + "/1/retry", headers={"Origin":"https://other.invalid"}).status_code, 403)
        self.assertEqual(self.client.get("/publisher-media/abc.mp4").status_code, 404)

    def test_queue(self):
        video = Path(os.environ["TEST_VIDEO"]).read_bytes() if "TEST_VIDEO" in os.environ else b"0000ftypisom"
        for platform in ("youtube", "instagram"):
            data = dict(platform=platform, title="Example", publishAt="2099-12-01T10:00:00Z")
            files = {"video": ("example.mp4", video, "video/mp4")}
            response = self.client.post(app.API, data=data, files=files)
            self.assertEqual(response.status_code, 201, response.text)
            job = response.json()["id"]
            self.assertEqual(self.client.post(app.API, data=data, files=files).json()["id"], job)
            url = f"{app.API}/{job}"
            self.assertEqual(self.client.get(url+"/video").content, video)
            self.assertFalse(app.publish_one())
            result = self.client.post(url+"/reschedule", json={"publishAt":"2020-01-01T01:00:00Z"})
            self.assertEqual(result.status_code, 200)
            self.assertTrue(app.publish_one())
            self.assertEqual(app.queue.get_item(job)["status"], "simulated")
        items = self.client.get(app.API).json()["items"]
        self.assertEqual(len(items), 2)
        self.assertNotIn("media_token", items[0])
