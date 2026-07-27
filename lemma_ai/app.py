"""
Flask application factory for the Lemma Impressions AI web interface.
"""

from __future__ import annotations

import logging
import os
import tempfile
from pathlib import Path

from flask import Flask, request, render_template, jsonify

from lemma_ai import config
from lemma_ai.parser import parse_log
from lemma_ai.analyzer import analyze


def create_app() -> Flask:
    """Application factory — creates and configures the Flask app."""
    app = Flask(
        __name__,
        template_folder=str(config.BASE_DIR / "templates"),
        static_folder=str(config.BASE_DIR / "static"),
    )

    app.config["SECRET_KEY"] = config.SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_BYTES

    # ── Logging ───────────────────────────────────────────────
    logging.basicConfig(level=config.LOG_LEVEL, format=config.LOG_FORMAT)
    logger = logging.getLogger(__name__)

    # ── Routes ────────────────────────────────────────────────

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/health")
    def health():
        return jsonify(status="ok", version="1.0.0")

    @app.route("/analyze", methods=["POST"])
    def analyze_route():
        f = request.files.get("logfile")
        if not f or not f.filename:
            return jsonify(error="No file uploaded"), 400

        ext = Path(f.filename).suffix.lower()
        if ext not in config.ALLOWED_EXTENSIONS:
            return jsonify(error=f"Unsupported file type '{ext}'"), 400

        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            f.save(tmp.name)
            tmp_path = tmp.name

        try:
            impressions = parse_log(tmp_path)
            if not impressions:
                return jsonify(error="No impression events found in this file."), 400
            result = analyze(impressions)
            return jsonify(result)
        except Exception as exc:
            logger.exception("Analysis failed")
            return jsonify(error=str(exc)), 500
        finally:
            os.unlink(tmp_path)

    return app
