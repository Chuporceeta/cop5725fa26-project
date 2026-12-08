import subprocess
import os
import sys

if __name__ == "__main__":
    print("Running load.py...")
    if "--fetch_data" in sys.argv:
        print("Fetching & augmenting data from OpenAlex...")
        subprocess.run(["uv", "run", "--env-file", ".env", "load.py"], check=True)
    else:
        print("Reading data from file...")
        subprocess.run(["uv", "run", "--env-file", ".env", "load.py", "--no_fetch", "--no_augment"], check=True)
    print("Loading complete!")

    print("Applying Project 3 Schema Changes")
    subprocess.run(["psql", os.getenv("DATABASE_URL"),"-f", "schema-changes.sql"], check=True)
    print("Changes applied!")

    print("Launching dashboard...")
    subprocess.run(["uv", "run", "--env-file", ".env", "streamlit", "run", "final/ARTIFACT/app.py"])
