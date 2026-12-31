"""Accès unique à la base agronomique SENEKELA (SQLite)."""
import csv, io, json, sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from scripts.build_database import DB_PATH, REFERENCE_PATH, build_database

_ready = False

def ensure_database(force=False):
    global _ready
    if not _ready or force:
        build_database(force=force)
        _ready = True

@contextmanager
def connection():
    ensure_database()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()

def _loads(v): return json.loads(v)
def _rows(rows): return [dict(r) for r in rows]

def meta():
    with connection() as conn:
        return {r["key"]: r["value"] for r in conn.execute("SELECT key,value FROM meta")}

def regions():
    with connection() as conn:
        out = []
        for r in conn.execute("SELECT * FROM regions ORDER BY name"):
            d = dict(r); d["dominant_soils"]=_loads(d["dominant_soils"]); d["main_crops"]=_loads(d["main_crops"]); out.append(d)
        return out

def soils():
    with connection() as conn: return _rows(conn.execute("SELECT * FROM soils ORDER BY name"))

def crops():
    with connection() as conn:
        out = []
        for r in conn.execute("SELECT * FROM crops ORDER BY name"):
            d=dict(r); d["preferred_soils"]=_loads(d["preferred_soils"]); d["seasons"]=_loads(d["seasons"]); d["irrigation_needed_dry"]=bool(d["irrigation_needed_dry"]); out.append(d)
        return out

def suitability():
    with connection() as conn:
        out={}
        for r in conn.execute("SELECT region,crop,score FROM crop_region_suitability"): out.setdefault(r["region"],{})[r["crop"]]=r["score"]
        return out

def calendars():
    with connection() as conn:
        out={}
        for r in conn.execute("SELECT region,season,sowing_window FROM calendars"): out.setdefault(r["region"],{})[r["season"]]=r["sowing_window"]
        return out

def weather_profiles():
    with connection() as conn: return {r["region"]: dict(r) for r in conn.execute("SELECT * FROM weather_profiles")}

def diseases():
    with connection() as conn:
        out=[]
        for r in conn.execute("SELECT * FROM diseases ORDER BY name"):
            d=dict(r); d["crops"]=_loads(d["crops"]); d["symptom_weights"]=_loads(d["symptom_weights"]); out.append(d)
        return out

def market_prices(region=None, crop=None):
    q = "SELECT * FROM market_prices WHERE 1=1"
    args = []
    if region: q += " AND region=?"; args.append(region)
    if crop: q += " AND crop=?"; args.append(crop)
    q += " ORDER BY region, crop"
    with connection() as conn: return _rows(conn.execute(q, args))

def documents():
    with connection() as conn: return _rows(conn.execute("SELECT * FROM documents ORDER BY id"))

def add_sms_subscriber(phone, region, alert_types):
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connection() as conn:
        conn.execute("INSERT INTO sms_subscribers (phone,region,alert_types,consent,created_at,active) VALUES (?,?,?,1,?,1) ON CONFLICT(phone) DO UPDATE SET region=excluded.region, alert_types=excluded.alert_types, active=1", (phone, region, ",".join(alert_types), created_at))
        conn.commit()

def sms_subscribers(active_only=True):
    with connection() as conn:
        q = "SELECT id,phone,region,alert_types,created_at,active FROM sms_subscribers"
        if active_only: q += " WHERE active=1"
        q += " ORDER BY id DESC"
        return _rows(conn.execute(q))

def remove_sms_subscriber(phone):
    with connection() as conn:
        cur = conn.execute("UPDATE sms_subscribers SET active=0 WHERE phone=?", (phone,))
        conn.commit()
        return cur.rowcount > 0

def reference():
    ref = json.loads(REFERENCE_PATH.read_text(encoding="utf-8"))
    return {"version":ref["version"],"updated":ref["updated"],"source_note":ref["source_note"],"real_data_sources":ref.get("real_data_sources",[]),"faostat_source":ref.get("faostat_source"),"seasons":ref["seasons"],"irrigation_seasons":ref["irrigation_seasons"],"symptom_tags":ref["symptom_tags"],"regions":regions(),"soils":soils(),"crops":crops(),"suitability":suitability(),"calendars":calendars(),"diseases":[{k:v for k,v in d.items() if k!="symptom_weights"} for d in diseases()],"market_prices":market_prices(),"documents":documents()}

def save_analysis(payload):
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connection() as conn:
        cur = conn.execute("""INSERT INTO analyses (created_at,region,soil,area_ha,budget_fcfa,season,recommended_crop,compatibility_score,estimated_net_profit_fcfa,payload)
            VALUES (?,?,?,?,?,?,?,?,?,?)""", (created_at,payload["region"],payload["soil"],payload["area_ha"],payload["budget_fcfa"],payload["season"],payload["recommended_crop"],payload["compatibility_score"],payload["estimated_net_profit_fcfa"],json.dumps(payload,ensure_ascii=False)))
        conn.commit()
        return int(cur.lastrowid)

def list_analyses(limit=20):
    limit = max(1, min(int(limit), 100))
    with connection() as conn:
        return _rows(conn.execute("SELECT id,created_at,region,soil,area_ha,budget_fcfa,season,recommended_crop,compatibility_score,estimated_net_profit_fcfa FROM analyses ORDER BY id DESC LIMIT ?", (limit,)))

def delete_analysis(analysis_id):
    with connection() as conn:
        cur = conn.execute("DELETE FROM analyses WHERE id=?", (int(analysis_id),))
        conn.commit()
        return cur.rowcount > 0

def analyses_csv():
    cols=["id","created_at","region","soil","area_ha","budget_fcfa","season","recommended_crop","compatibility_score","estimated_net_profit_fcfa"]
    out=io.StringIO(); w=csv.DictWriter(out, fieldnames=cols, extrasaction="ignore"); w.writeheader()
    with connection() as conn:
        for r in conn.execute(f"SELECT {', '.join(cols)} FROM analyses ORDER BY id DESC"): w.writerow(dict(r))
    return out.getvalue()

ensure_database()
