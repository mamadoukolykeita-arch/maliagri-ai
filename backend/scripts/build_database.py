"""Construit et vérifie la base SQLite SENEKELA à partir du référentiel JSON."""
import csv, json, os, sqlite3
from pathlib import Path

_DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR = Path(os.environ.get("SENEKELA_DATA_DIR", str(_DEFAULT_DATA_DIR)))
REFERENCE_PATH = _DEFAULT_DATA_DIR / "agro_reference.json"
DB_PATH = DATA_DIR / "senekela.db"

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS regions (
    name TEXT PRIMARY KEY, zone TEXT NOT NULL, lat REAL NOT NULL CHECK (-15 <= lat <= 25),
    lon REAL NOT NULL CHECK (-15 <= lon <= 10), rainfall_min_mm INTEGER NOT NULL CHECK (rainfall_min_mm >= 0),
    rainfall_max_mm INTEGER NOT NULL CHECK (rainfall_max_mm >= rainfall_min_mm),
    temp_c REAL NOT NULL CHECK (10 <= temp_c <= 50), season_start TEXT NOT NULL, season_end TEXT NOT NULL,
    growing_days INTEGER NOT NULL CHECK (growing_days > 0 AND growing_days <= 365),
    dominant_soils TEXT NOT NULL, main_crops TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS soils (
    name TEXT PRIMARY KEY, ph REAL NOT NULL CHECK (4.0 <= ph <= 9.0),
    water_retention TEXT NOT NULL, drainage TEXT NOT NULL, organic_matter TEXT NOT NULL, note TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS crops (
    name TEXT PRIMARY KEY, category TEXT NOT NULL, duration_days INTEGER NOT NULL CHECK (duration_days > 0),
    base_yield_t_ha REAL NOT NULL CHECK (base_yield_t_ha > 0), yield_min_t_ha REAL NOT NULL CHECK (yield_min_t_ha > 0),
    yield_max_t_ha REAL NOT NULL CHECK (yield_max_t_ha >= yield_min_t_ha),
    cost_fcfa_ha INTEGER NOT NULL CHECK (cost_fcfa_ha > 0), price_fcfa_kg INTEGER NOT NULL CHECK (price_fcfa_kg > 0),
    optimal_rain_min_mm INTEGER NOT NULL CHECK (optimal_rain_min_mm >= 0),
    optimal_rain_max_mm INTEGER NOT NULL CHECK (optimal_rain_max_mm >= optimal_rain_min_mm),
    optimal_temp_min_c REAL NOT NULL, optimal_temp_max_c REAL NOT NULL CHECK (optimal_temp_max_c >= optimal_temp_min_c),
    preferred_soils TEXT NOT NULL, seasons TEXT NOT NULL, irrigation_needed_dry INTEGER NOT NULL CHECK (irrigation_needed_dry IN (0,1)),
    drought_tolerance TEXT NOT NULL, nitrogen_requirement_kg_ha INTEGER NOT NULL CHECK (nitrogen_requirement_kg_ha >= 0), description TEXT NOT NULL,
    faostat_yield_kg_ha_2024 REAL, faostat_item TEXT);
CREATE TABLE IF NOT EXISTS crop_region_suitability (
    region TEXT NOT NULL REFERENCES regions(name) ON DELETE CASCADE,
    crop TEXT NOT NULL REFERENCES crops(name) ON DELETE CASCADE,
    score INTEGER NOT NULL CHECK (0 <= score <= 100), PRIMARY KEY (region, crop));
CREATE TABLE IF NOT EXISTS calendars (
    region TEXT NOT NULL REFERENCES regions(name) ON DELETE CASCADE,
    season TEXT NOT NULL, sowing_window TEXT NOT NULL, PRIMARY KEY (region, season));
CREATE TABLE IF NOT EXISTS diseases (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, scientific_name TEXT NOT NULL, crops TEXT NOT NULL,
    severity TEXT NOT NULL, symptom_weights TEXT NOT NULL, symptoms TEXT NOT NULL,
    organic_treatment TEXT NOT NULL, chemical_treatment TEXT NOT NULL, prevention TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS weather_profiles (
    region TEXT PRIMARY KEY REFERENCES regions(name) ON DELETE CASCADE,
    temp_c REAL NOT NULL, humidity_pct INTEGER NOT NULL CHECK (0 <= humidity_pct <= 100),
    rain_prob_pct INTEGER NOT NULL CHECK (0 <= rain_prob_pct <= 100),
    condition TEXT NOT NULL, soil_moisture TEXT NOT NULL, wind_kmh REAL NOT NULL CHECK (wind_kmh >= 0),
    uv_index INTEGER NOT NULL CHECK (0 <= uv_index <= 15));
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL,
    region TEXT NOT NULL REFERENCES regions(name), soil TEXT NOT NULL REFERENCES soils(name),
    area_ha REAL NOT NULL CHECK (area_ha > 0), budget_fcfa REAL NOT NULL CHECK (budget_fcfa >= 0),
    season TEXT NOT NULL, recommended_crop TEXT NOT NULL REFERENCES crops(name),
    compatibility_score INTEGER NOT NULL CHECK (0 <= compatibility_score <= 100),
    estimated_net_profit_fcfa INTEGER NOT NULL, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS market_prices (
    region TEXT NOT NULL REFERENCES regions(name) ON DELETE CASCADE,
    crop TEXT NOT NULL REFERENCES crops(name) ON DELETE CASCADE,
    market TEXT NOT NULL, price_fcfa_kg INTEGER NOT NULL CHECK (price_fcfa_kg > 0),
    survey_date TEXT NOT NULL, source TEXT NOT NULL, confidence TEXT NOT NULL, note TEXT NOT NULL,
    url TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (region, crop));
CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY, title TEXT NOT NULL, category TEXT NOT NULL, source TEXT NOT NULL,
    date TEXT NOT NULL, url TEXT NOT NULL, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sms_subscribers (
    id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT NOT NULL UNIQUE, region TEXT NOT NULL REFERENCES regions(name),
    alert_types TEXT NOT NULL, consent INTEGER NOT NULL CHECK (consent = 1),
    created_at TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0,1)));
CREATE TABLE IF NOT EXISTS field_photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL, observed_date TEXT NOT NULL,
    region TEXT NOT NULL REFERENCES regions(name), crop TEXT NOT NULL REFERENCES crops(name),
    label TEXT NOT NULL, observer TEXT NOT NULL, organization TEXT NOT NULL DEFAULT '',
    consent INTEGER NOT NULL CHECK (consent = 1), file_path TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','validated','rejected')),
    reviewer TEXT, reviewed_at TEXT, review_note TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS field_yields (
    id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL, observed_date TEXT NOT NULL,
    region TEXT NOT NULL REFERENCES regions(name), crop TEXT NOT NULL REFERENCES crops(name),
    season TEXT NOT NULL, year INTEGER NOT NULL, area_ha REAL NOT NULL CHECK (area_ha > 0),
    measured_yield_kg_ha REAL NOT NULL CHECK (measured_yield_kg_ha > 0),
    measurement_method TEXT NOT NULL, observer TEXT NOT NULL, organization TEXT NOT NULL DEFAULT '',
    consent INTEGER NOT NULL CHECK (consent = 1),
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','validated','rejected')),
    reviewer TEXT, reviewed_at TEXT);
CREATE INDEX IF NOT EXISTS idx_analyses_created_at ON analyses(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_field_photos_status ON field_photos(status);
CREATE INDEX IF NOT EXISTS idx_field_yields_status ON field_yields(status);
"""

def _dump(v): return json.dumps(v, ensure_ascii=False, sort_keys=True)

def validate_reference(ref):
    regions = {r["name"] for r in ref["regions"]}
    soils = {s["name"] for s in ref["soils"]}
    crops = {c["name"] for c in ref["crops"]}
    seasons = set(ref["seasons"])
    symptom_ids = {t["id"] for t in ref["symptom_tags"]}
    assert len(regions) >= 10 and len(soils) >= 5 and len(crops) >= 12
    for r in ref["regions"]:
        assert r["rainfall_max_mm"] >= r["rainfall_min_mm"]
        assert set(r["dominant_soils"]) <= soils
        assert set(r["main_crops"]) <= crops
    for c in ref["crops"]:
        assert set(c["preferred_soils"]) <= soils and set(c["seasons"]) <= seasons
        assert c["yield_max_t_ha"] >= c["yield_min_t_ha"]
        assert c["optimal_rain_max_mm"] >= c["optimal_rain_min_mm"]
        assert c["optimal_temp_max_c"] >= c["optimal_temp_min_c"]
    suit = ref["suitability"]
    assert set(suit) == regions
    for region, scores in suit.items():
        assert set(scores) == crops
        for crop, score in scores.items(): assert isinstance(score, (int,float)) and 0 <= score <= 100
    for crop in crops: assert max(scores[crop] for scores in suit.values()) >= 40
    assert set(ref["calendars"]) == regions
    for region, cal in ref["calendars"].items(): assert set(cal) == seasons
    assert set(ref["weather_profiles"]) == regions
    for d in ref["diseases"]:
        assert set(d["symptom_weights"]) <= symptom_ids
        assert all(w > 0 for w in d["symptom_weights"].values())
        assert d["crops"] == ["Toutes cultures"] or set(d["crops"]) <= crops
    prices = ref.get("market_prices", [])
    assert len(prices) >= 30
    for p in prices:
        assert p["region"] in regions and p["crop"] in crops
        assert p["price_fcfa_kg"] > 0 and p["survey_date"] and p["source"]
    docs = ref.get("documents", [])
    assert len(docs) >= 5
    for d in docs:
        assert d["id"] and d["title"] and d["source"] and d["date"] and d["text"]

def _export_csv_files(ref):
    with (DATA_DIR / "crop_data.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["culture","categorie","duree_jours","rendement_base_t_ha","rendement_min_t_ha","rendement_max_t_ha","cout_fcfa_ha","prix_fcfa_kg","pluie_opti_min_mm","pluie_opti_max_mm","temp_opti_min_c","temp_opti_max_c","sols_preferes","saisons","besoin_irrigation_saison_seche","tolerance_secheresse","besoin_azote_kg_ha","faostat_yield_kg_ha_2024","faostat_item"])
        w.writeheader()
        for c in ref["crops"]:
            w.writerow({"culture":c["name"],"categorie":c["category"],"duree_jours":c["duration_days"],"rendement_base_t_ha":c["base_yield_t_ha"],"rendement_min_t_ha":c["yield_min_t_ha"],"rendement_max_t_ha":c["yield_max_t_ha"],"cout_fcfa_ha":c["cost_fcfa_ha"],"prix_fcfa_kg":c["price_fcfa_kg"],"pluie_opti_min_mm":c["optimal_rain_min_mm"],"pluie_opti_max_mm":c["optimal_rain_max_mm"],"temp_opti_min_c":c["optimal_temp_min_c"],"temp_opti_max_c":c["optimal_temp_max_c"],"sols_preferes":"|".join(c["preferred_soils"]),"saisons":"|".join(c["seasons"]),"besoin_irrigation_saison_seche":"oui" if c["irrigation_needed_dry"] else "non","tolerance_secheresse":c["drought_tolerance"],"besoin_azote_kg_ha":c["nitrogen_requirement_kg_ha"],"faostat_yield_kg_ha_2024":c.get("faostat_yield_kg_ha_2024",""),"faostat_item":c.get("faostat_item","")})
    with (DATA_DIR / "soil_data.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["sol","ph_moyen","retention_eau","drainage","matiere_organique","note"])
        w.writeheader()
        for s in ref["soils"]:
            w.writerow({"sol":s["name"],"ph_moyen":s["ph"],"retention_eau":s["water_retention"],"drainage":s["drainage"],"matiere_organique":s["organic_matter"],"note":s["note"]})
    geo = {"type":"FeatureCollection","name":"centroides_regions_mali","features":[{"type":"Feature","properties":{"name":r["name"],"zone":r["zone"]},"geometry":{"type":"Point","coordinates":[r["lon"],r["lat"]]}} for r in ref["regions"]]}
    (DATA_DIR / "mali_geojson.json").write_text(json.dumps(geo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (DATA_DIR / "market_prices.csv").open("w", newline="", encoding="utf-8") as f:
        fieldnames=["region","crop","market","price_fcfa_kg","survey_date","source","confidence","note","url"]
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
        w.writeheader()
        for p in ref["market_prices"]: w.writerow(p)

def build_database(force=False):
    ref = json.loads(REFERENCE_PATH.read_text(encoding="utf-8"))
    validate_reference(ref)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists() and not force:
        with sqlite3.connect(DB_PATH) as conn:
            row = conn.execute("SELECT value FROM meta WHERE key='version'").fetchone()
            if row and row[0] == ref["version"]:
                _export_csv_files(ref); return DB_PATH
    if DB_PATH.exists(): DB_PATH.unlink()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA)
        meta_rows = [("version",ref["version"]),("updated",ref["updated"]),("source_note",ref["source_note"])]
        if ref.get("faostat_source"):
            meta_rows.append(("faostat_source", _dump(ref["faostat_source"])))
        conn.executemany("INSERT INTO meta VALUES (?,?)", meta_rows)
        conn.executemany("INSERT INTO regions VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",[(r["name"],r["zone"],r["lat"],r["lon"],r["rainfall_min_mm"],r["rainfall_max_mm"],r["temp_c"],r["season_start"],r["season_end"],r["growing_days"],_dump(r["dominant_soils"]),_dump(r["main_crops"])) for r in ref["regions"]])
        conn.executemany("INSERT INTO soils VALUES (?,?,?,?,?,?)",[(s["name"],s["ph"],s["water_retention"],s["drainage"],s["organic_matter"],s["note"]) for s in ref["soils"]])
        conn.executemany("INSERT INTO crops VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",[(c["name"],c["category"],c["duration_days"],c["base_yield_t_ha"],c["yield_min_t_ha"],c["yield_max_t_ha"],c["cost_fcfa_ha"],c["price_fcfa_kg"],c["optimal_rain_min_mm"],c["optimal_rain_max_mm"],c["optimal_temp_min_c"],c["optimal_temp_max_c"],_dump(c["preferred_soils"]),_dump(c["seasons"]),int(c["irrigation_needed_dry"]),c["drought_tolerance"],c["nitrogen_requirement_kg_ha"],c["description"],c.get("faostat_yield_kg_ha_2024"),c.get("faostat_item")) for c in ref["crops"]])
        conn.executemany("INSERT INTO crop_region_suitability VALUES (?,?,?)",[(region,crop,score) for region,scores in ref["suitability"].items() for crop,score in scores.items()])
        conn.executemany("INSERT INTO calendars VALUES (?,?,?)",[(region,season,window) for region,cal in ref["calendars"].items() for season,window in cal.items()])
        conn.executemany("INSERT INTO diseases VALUES (?,?,?,?,?,?,?,?,?,?)",[(d["id"],d["name"],d["scientific_name"],_dump(d["crops"]),d["severity"],_dump(d["symptom_weights"]),d["symptoms"],d["organic_treatment"],d["chemical_treatment"],d["prevention"]) for d in ref["diseases"]])
        conn.executemany("INSERT INTO weather_profiles VALUES (?,?,?,?,?,?,?,?)",[(region,p["temp_c"],p["humidity_pct"],p["rain_prob_pct"],p["condition"],p["soil_moisture"],p["wind_kmh"],p["uv_index"]) for region,p in ref["weather_profiles"].items()])
        conn.executemany("INSERT INTO market_prices VALUES (?,?,?,?,?,?,?,?,?)",[(p["region"],p["crop"],p["market"],p["price_fcfa_kg"],p["survey_date"],p["source"],p["confidence"],p["note"],p.get("url","")) for p in ref["market_prices"]])
        conn.executemany("INSERT INTO documents VALUES (?,?,?,?,?,?,?)",[(d["id"],d["title"],d["category"],d["source"],d["date"],d["url"],d["text"]) for d in ref["documents"]])
        conn.commit()
    _export_csv_files(ref)
    return DB_PATH

if __name__ == "__main__":
    path = build_database(force=True)
    with sqlite3.connect(path) as conn:
        for t in ("regions","soils","crops","crop_region_suitability","diseases","calendars","weather_profiles","market_prices","documents"):
            print(t, conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
