import sys
print("Hello from Python", flush=True)
try:
    import urllib.request
    print("urllib imported", flush=True)
except ImportError as e:
    print(f"Import failed: {e}", flush=True)
sys.exit(0)
