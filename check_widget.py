import django
from django import forms
print(f"Django Version: {django.get_version()}")
try:
    print(f"Widget: {forms.ClearableFileInput}")
except AttributeError:
    print("ClearableFileInput not found")
