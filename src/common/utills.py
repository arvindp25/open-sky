import os
import json

def save_json(data, file_path):
    """Save API response as JSON in a Unity Catalog Volume."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"Saved: {file_path}")
