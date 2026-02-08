import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'converter.settings')
django.setup()

try:
    from pdfapp.forms import PDFMergeForm
    print("Import Successful")
except Exception as e:
    print(f"Import Failed: {e}")
