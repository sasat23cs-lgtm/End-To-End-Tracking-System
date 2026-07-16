"""
Entry point. From the project root:

    python run.py

Make sure you've run `python seed.py` at least once first to create
the database, an admin account, and demo reference data.
"""
from backend.app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", True))
