"""Local read-only incident dashboard. No credentials, login, or attack endpoints."""
from pathlib import Path
import os
import sqlite3
from flask import Flask, render_template, request, abort, jsonify
from app.data import dashboard, valid_source

ROOT=Path(__file__).resolve().parents[1]

def create_app(db_path=None):
    app=Flask(__name__)
    app.config["DATABASE"]=Path(db_path or os.environ.get("LAB_DB",ROOT/"evidence/incident.db"))
    @app.after_request
    def headers(response):
        response.headers["Content-Security-Policy"]="default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["X-Frame-Options"]="DENY"
        response.headers["Referrer-Policy"]="no-referrer"
        response.headers["Cache-Control"]="no-store"
        return response
    @app.get("/health")
    def health():
        try:
            dashboard(app.config["DATABASE"])
        except sqlite3.Error:
            return jsonify(status="not-ready"),503
        return jsonify(status="ok")
    @app.get("/")
    def index():
        source=request.args.get("source","")
        if not valid_source(source):
            abort(400,description="Enter a valid IP address.")
        try:
            data=dashboard(app.config["DATABASE"],source)
        except sqlite3.Error:
            abort(503,description="Run the investigation first.")
        return render_template("index.html",source=source,**data)
    return app

if __name__=="__main__":
    create_app().run(host="127.0.0.1",port=8080,debug=False)
