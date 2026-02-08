from django import forms
import django
from django.conf import settings
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'converter.settings') # Mock settings
try:
    django.setup()
except:
    pass

print(f"Django: {django.get_version()}")

try:
    w = forms.FileInput(attrs={'multiple': True})
    print("FileInput with multiple: OK")
except Exception as e:
    print(f"FileInput with multiple: FAILED - {e}")

try:
    w = forms.ClearableFileInput(attrs={'multiple': True})
    print("ClearableFileInput with multiple: OK")
except Exception as e:
    print(f"ClearableFileInput with multiple: FAILED - {e}")

class TestForm(forms.Form):
    f = forms.FileField(widget=forms.FileInput(attrs={'multiple': True}))

print("Form class definition: OK")
