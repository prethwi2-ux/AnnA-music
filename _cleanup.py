"""
Railway Deployment Cleanup Script
===================================
Run this from your VS Code terminal:
  python _cleanup.py

Deletes all files that are unnecessary for Railway hosting.
The script deletes itself after running.
"""
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()

FILES_TO_DELETE = [
    "test_bot.py",
    "genstring.py",
    "heroku.yml",
    "koyeb.yaml",
    "render.yaml",
    "docker-compose.yml",
    "app.json",
    "app.py",
    ".buildpacks",
    ".sourcery.yaml",
    "logs.txt",
    "MusicBot.session",
    "MusicBot.session-journal",
    "Procfile",        # Replaced by Dockerfile CMD
]

DIRS_TO_DELETE = [
    "Backgrounds",
    "cache",
    "downloads",
]

W = "\033[0m"
G = "\033[92m"
R = "\033[91m"
Y = "\033[93m"

print(f"\n{'='*52}")
print("  ✈️  AlexaMusic — Railway Deployment Cleanup")
print(f"{'='*52}\n")

deleted = []
skipped = []

for fname in FILES_TO_DELETE:
    fpath = ROOT / fname
    if fpath.exists():
        try:
            fpath.unlink()
            print(f"  {G}✅ Deleted:{W}  {fname}")
            deleted.append(fname)
        except Exception as e:
            print(f"  {R}❌ Failed:{W}   {fname}  ({e})")
            skipped.append(fname)
    else:
        print(f"  {Y}⏭  Skipped:{W}  {fname}  (not found)")

for dname in DIRS_TO_DELETE:
    dpath = ROOT / dname
    if dpath.exists():
        try:
            shutil.rmtree(dpath)
            print(f"  {G}✅ Deleted:{W}  {dname}/")
            deleted.append(dname + "/")
        except Exception as e:
            print(f"  {R}❌ Failed:{W}   {dname}/  ({e})")
            skipped.append(dname)
    else:
        print(f"  {Y}⏭  Skipped:{W}  {dname}/  (not found)")

print(f"\n{'='*52}")
print(f"  Deleted {len(deleted)} items.")
if skipped:
    print(f"  {R}Failed:{W} {skipped}")
print(f"\n  {G}✅ Project is ready to push to Railway!{W}")
print(f"{'='*52}\n")
print("  Next steps:")
print("  1. git add -A")
print("  2. git commit -m 'chore: clean up for Railway deployment'")
print("  3. git push")
print("  4. Connect repo to Railway → it auto-detects Dockerfile\n")

# Self-delete
try:
    Path(__file__).unlink()
except Exception:
    pass
