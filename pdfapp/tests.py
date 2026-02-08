from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings
from unittest.mock import patch
import os
import shutil

class PDFUploadTest(TestCase):
    def setUp(self):
        # clean up media root before test if it exists (careful with this in real env, but okay for test env)
        if os.path.exists(settings.MEDIA_ROOT):
            shutil.rmtree(settings.MEDIA_ROOT)

    def tearDown(self):
        # clean up after test
        if os.path.exists(settings.MEDIA_ROOT):
            shutil.rmtree(settings.MEDIA_ROOT)

    @patch('pdfapp.views.convert_from_path')
    def test_upload_creates_media_dir(self, mock_convert):
        # Mocking convert_from_path so we don't need poppler installed for this test
        # and we return an empty list of pages so the loop doesn't crash
        mock_convert.return_value = []

        client = Client()
        pdf_content = b"%PDF-1.4..."
        pdf_file = SimpleUploadedFile("test.pdf", pdf_content, content_type="application/pdf")

        response = client.post('/', {'pdf_file': pdf_file})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(os.path.exists(settings.MEDIA_ROOT))
        self.assertTrue(os.path.isdir(settings.MEDIA_ROOT))
