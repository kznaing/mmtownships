import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SOURCE = BASE_DIR / "mmtownships.json"
OUTPUT_DIR = BASE_DIR / "data"
INDEX_PATH = BASE_DIR / "townships-index.json"


def main():
    with SOURCE.open(encoding="utf-8") as f:
        data = json.load(f)

    features = data["features"]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    seen = {}
    written = 0
    states = {}

    for feature in features:
        code = feature.get("properties", {}).get("TS_PCODE")
        if not code:
            print(f"Skipping feature with missing TS_PCODE: {feature.get('id')}")
            continue
        if code in seen:
            raise ValueError(f"Duplicate TS_PCODE {code!r} found")
        seen[code] = feature

        out_path = OUTPUT_DIR / f"{code}.json"
        with out_path.open("w", encoding="utf-8") as f:
            json.dump(feature, f, ensure_ascii=False, separators=(",", ":"))
        written += 1

        properties = feature["properties"]
        state = properties.get("ST") or "Unknown"
        states.setdefault(state, []).append(
            {
                "code": code,
                "name": properties.get("TS") or code,
                "nameMm": properties.get("TS_MMR") or "",
            }
        )

    index = {"states": [{"name": name, "townships": items} for name, items in states.items()]}
    with INDEX_PATH.open("w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, separators=(",", ":"))

    print(f"Wrote {written} files to {OUTPUT_DIR}")
    print(f"Wrote township index to {INDEX_PATH}")


if __name__ == "__main__":
    main()
