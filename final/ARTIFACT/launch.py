import subprocess
import os

if __name__ == "__main__":
    print("Running load.py...")
    subprocess.run(["uv", "run", "--env-file", ".env", "load.py"], check=True)
    print("Loading complete!")

    print("Applying Project 3 Schema Changes")
    subprocess.run(["psql", os.getenv("DATABASE_URL"),"-f", "schema-changes.sql"], check=True)
    print("Changes applied!")

    print("Launching dashboard...")
    subprocess.run(["uv", "run", "--env-file", ".env", "streamlit", "run", "final/ARTIFACT/app.py"])
