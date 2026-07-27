"""
WSGI entry point — used by production servers (Gunicorn, uWSGI, etc.)

Usage:
    gunicorn wsgi:app --bind 0.0.0.0:5000 --workers 4
"""

from lemma_ai.app import create_app

app = create_app()

if __name__ == "__main__":
    app.run()
