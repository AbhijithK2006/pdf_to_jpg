import os
import django
from django.conf import settings
from django.test import Client

# Configure Django settings manually if not already configured
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'converter.settings')
django.setup()

# Allow testserver for Client
settings.ALLOWED_HOSTS += ['testserver', 'localhost', '127.0.0.1']

def check_pages():
    c = Client()
    pages = [
        '/',
        '/pdf-to-jpg/',
        '/merge/',
        '/split/',
        '/rotate/',
        '/img-to-pdf/',
    ]

    for path in pages:
        try:
            response = c.get(path)
            print(f"GET {path}: {response.status_code}")
            if response.status_code != 200:
                 # Print first 200 chars of content
                print(f"Content: {response.content.decode('utf-8', errors='ignore')[:200]}")
        except Exception as e:
            print(f"GET {path}: FAILED with {e}")

if __name__ == '__main__':
    check_pages()
