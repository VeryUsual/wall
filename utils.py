import json


def validate_pack_manifest(manifest_path):
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        if "id" in manifest:
            return True
    except json.JSONDecodeError as e:
        print(f"Invalid manifest.json. Error \"{e.msg}\" on line {e.lineno}.")