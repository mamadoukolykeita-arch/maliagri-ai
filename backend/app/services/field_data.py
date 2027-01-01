"""Collecte et validation honnête de données terrain réelles (photos étiquetées, relevés parcellaires).

Aucune donnée n'est générée ni pré-remplie : le jeu terrain démarre à zéro.
Une photo ou un relevé n'est compté comme « réel validé » qu'après revue par un
agronome muni du jeton AGRONOMIST_REVIEW_TOKEN configuré côté serveur.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
import sqlite3
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from app.services import data_store
from app.services.leaf_scanner import CLASSES, extract_features

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DATA_DIR = Path(os.environ.get("SENEKELA_DATA_DIR", str(DEFAULT_DATA_DIR)))
PHOTO_DIR = DATA_DIR / "field_photos"
EVAL_PATH = DATA_DIR / "field_evaluation.json"

MIN_PHOTOS_PER_CLASS = 20
MIN_YIELD_RECORDS = 30
EXPORT_SCHEMA = "senekela-field-v1"
MAX_IMPORT_BYTES = 100 * 1024 * 1024

TABLES = """
CREATE TABLE IF NOT EXISTS field_photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    observed_date TEXT NOT NULL,
    region TEXT NOT NULL REFERENCES regions(name),
    crop TEXT NOT NULL REFERENCES crops(name),
    label TEXT NOT NULL,
    observer TEXT NOT NULL,
    organization TEXT NOT NULL DEFAULT '',
    consent INTEGER NOT NULL CHECK (consent = 1),
    file_path TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','validated','rejected')),
    reviewer TEXT,
    reviewed_at TEXT,
    review_note TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS field_yields (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    observed_date TEXT NOT NULL,
    region TEXT NOT NULL REFERENCES regions(name),
    crop TEXT NOT NULL REFERENCES crops(name),
    season TEXT NOT NULL,
    year INTEGER NOT NULL,
    area_ha REAL NOT NULL CHECK (area_ha > 0),
    measured_yield_kg_ha REAL NOT NULL CHECK (measured_yield_kg_ha > 0),
    measurement_method TEXT NOT NULL,
    observer TEXT NOT NULL,
    organization TEXT NOT NULL DEFAULT '',
    consent INTEGER NOT NULL CHECK (consent = 1),
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','validated','rejected')),
    reviewer TEXT,
    reviewed_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_field_photos_status ON field_photos(status);
CREATE INDEX IF NOT EXISTS idx_field_yields_status ON field_yields(status);
"""


def ensure_tables():
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    with data_store.connection() as conn:
        conn.executescript(TABLES)
        conn.commit()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _check_token(token: str | None):
    expected = os.getenv("AGRONOMIST_REVIEW_TOKEN")
    if not expected:
        raise PermissionError("Revue agronome non configurée (AGRONOMIST_REVIEW_TOKEN absent côté serveur)")
    if not token or token != expected:
        raise PermissionError("Jeton de revue agronome invalide")


def _valid_refs():
    return ({r["name"] for r in data_store.regions()}, {c["name"] for c in data_store.crops()})


def add_photo(*, image_bytes: bytes, region: str, crop: str, label: str,
              observed_date: str, observer: str, organization: str = "", consent: bool = False) -> dict:
    regions, crops = _valid_refs()
    if not consent:
        raise ValueError("Consentement explicite du contributeur requis")
    if region not in regions or crop not in crops:
        raise ValueError("Région ou culture inconnue")
    if label not in CLASSES:
        raise ValueError(f"Étiquette invalide ; attendu : {', '.join(CLASSES)}")
    if not observer.strip() or not observed_date.strip():
        raise ValueError("Observateur et date d'observation obligatoires")
    if not image_bytes or len(image_bytes) > 8 * 1024 * 1024:
        raise ValueError("Image requise (maximum 8 Mo)")
    from app.services.leaf_scanner import extract_features as _check_image
    _check_image(image_bytes)  # rejette les images illisibles
    ensure_tables()
    with data_store.connection() as conn:
        cur = conn.execute(
            """INSERT INTO field_photos (created_at,observed_date,region,crop,label,observer,organization,consent,file_path,status)
               VALUES (?,?,?,?,?,?,?,1,'','pending')""",
            (_now(), observed_date, region, crop, label, observer.strip(), organization.strip()),
        )
        pid = int(cur.lastrowid)
        rel = f"field_photos/photo_{pid}.jpg"
        (DATA_DIR / rel).write_bytes(image_bytes)
        conn.execute("UPDATE field_photos SET file_path=? WHERE id=?", (rel, pid))
        conn.commit()
    return get_photo(pid)


def get_photo(photo_id: int) -> dict | None:
    ensure_tables()
    with data_store.connection() as conn:
        row = conn.execute("SELECT * FROM field_photos WHERE id=?", (photo_id,)).fetchone()
    return dict(row) if row else None


def list_photos(status: str | None = None) -> list[dict]:
    ensure_tables()
    with data_store.connection() as conn:
        q = "SELECT id,created_at,observed_date,region,crop,label,observer,organization,status,reviewer,reviewed_at,review_note FROM field_photos"
        args = []
        if status:
            q += " WHERE status=?"
            args.append(status)
        q += " ORDER BY id DESC LIMIT 200"
        return [dict(r) for r in conn.execute(q, args)]


def review_photo(photo_id: int, *, reviewer: str, token: str | None,
                 decision: str, note: str = "") -> dict:
    _check_token(token)
    if decision not in ("validated", "rejected", "pending"):
        raise ValueError("Décision invalide")
    if not reviewer.strip():
        raise ValueError("Nom de l'agronome réviseur obligatoire")
    ensure_tables()
    with data_store.connection() as conn:
        cur = conn.execute(
            "UPDATE field_photos SET status=?,reviewer=?,reviewed_at=?,review_note=? WHERE id=?",
            (decision, reviewer.strip(), _now(), note.strip(), photo_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise LookupError("Photo introuvable")
    return get_photo(photo_id)


def add_yield(*, region: str, crop: str, season: str, year: int, area_ha: float,
              measured_yield_kg_ha: float, measurement_method: str, observed_date: str,
              observer: str, organization: str = "", consent: bool = False) -> dict:
    regions, crops = _valid_refs()
    if not consent:
        raise ValueError("Consentement explicite du contributeur requis")
    if region not in regions or crop not in crops:
        raise ValueError("Région ou culture inconnue")
    if not (1990 <= year <= 2100) or area_ha <= 0 or measured_yield_kg_ha <= 0:
        raise ValueError("Année, surface et rendement mesuré doivent être positifs")
    if not observer.strip() or not measurement_method.strip() or not observed_date.strip():
        raise ValueError("Observateur, méthode de mesure et date obligatoires")
    ensure_tables()
    with data_store.connection() as conn:
        cur = conn.execute(
            """INSERT INTO field_yields (created_at,observed_date,region,crop,season,year,area_ha,measured_yield_kg_ha,
               measurement_method,observer,organization,consent,status)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,1,'pending')""",
            (_now(), observed_date, region, crop, season.strip(), year, area_ha,
             measured_yield_kg_ha, measurement_method.strip(), observer.strip(), organization.strip()),
        )
        rid = int(cur.lastrowid)
        conn.commit()
    return get_yield(rid)


def get_yield(record_id: int) -> dict | None:
    ensure_tables()
    with data_store.connection() as conn:
        row = conn.execute("SELECT * FROM field_yields WHERE id=?", (record_id,)).fetchone()
    return dict(row) if row else None


def list_yields(status: str | None = None) -> list[dict]:
    ensure_tables()
    with data_store.connection() as conn:
        q = "SELECT * FROM field_yields"
        args = []
        if status:
            q += " WHERE status=?"
            args.append(status)
        q += " ORDER BY id DESC LIMIT 200"
        return [dict(r) for r in conn.execute(q, args)]


def review_yield(record_id: int, *, reviewer: str, token: str | None, decision: str) -> dict:
    _check_token(token)
    if decision not in ("validated", "rejected", "pending"):
        raise ValueError("Décision invalide")
    if not reviewer.strip():
        raise ValueError("Nom de l'agronome réviseur obligatoire")
    ensure_tables()
    with data_store.connection() as conn:
        cur = conn.execute(
            "UPDATE field_yields SET status=?,reviewer=?,reviewed_at=? WHERE id=?",
            (decision, reviewer.strip(), _now(), record_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise LookupError("Relevé introuvable")
    return get_yield(record_id)


def _yield_fingerprint(row: dict) -> tuple:
    return (
        str(row.get("observed_date", "")), str(row.get("region", "")), str(row.get("crop", "")),
        str(row.get("season", "")), int(row.get("year", 0)), round(float(row.get("area_ha", 0)), 4),
        round(float(row.get("measured_yield_kg_ha", 0)), 4), str(row.get("measurement_method", "")).strip(),
        str(row.get("observer", "")).strip(), str(row.get("organization", "")).strip(),
    )


def export_bundle() -> bytes:
    """Exporte le jeu terrain réel (métadonnées + photos) en archive ZIP réimportable."""
    ensure_tables()
    with data_store.connection() as conn:
        photos = [dict(r) for r in conn.execute("SELECT * FROM field_photos ORDER BY id")]
        yields = [dict(r) for r in conn.execute("SELECT * FROM field_yields ORDER BY id")]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", json.dumps({
            "schema": EXPORT_SCHEMA,
            "exported_at": _now(),
            "counts": {"photos": len(photos), "yields": len(yields)},
            "note": "Sauvegarde du jeu terrain réel SENEKELA IA. Les données validées ne le restent "
                    "au réimport que si un agronome muni du jeton serveur réimporte l'archive.",
        }, ensure_ascii=False, indent=2))
        zf.writestr("photos.json", json.dumps(photos, ensure_ascii=False, indent=2))
        zf.writestr("yields.json", json.dumps(yields, ensure_ascii=False, indent=2))
        for p in photos:
            path = DATA_DIR / p["file_path"]
            if path.is_file():
                arcname = "photos/" + PurePosixPath(p["file_path"]).name
                zf.write(path, arcname=arcname)
        if EVAL_PATH.is_file():
            zf.write(EVAL_PATH, arcname="evaluation.json")
    return buf.getvalue()


def import_bundle(zip_bytes: bytes, *, reviewer: str = "", token: str | None = None) -> dict:
    """Réimporte une archive exportée par /api/field/export, sans doublons.

    Si l'archive contient des données « validated », le jeton agronome serveur est
    obligatoire : l'import ne peut jamais contourner la revue agronome.
    """
    if not zip_bytes or len(zip_bytes) > MAX_IMPORT_BYTES:
        raise ValueError("Archive ZIP requise (maximum 100 Mo)")
    try:
        zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
        names = set(zf.namelist())
        manifest = json.loads(zf.read("manifest.json"))
        photos = json.loads(zf.read("photos.json"))
        yields = json.loads(zf.read("yields.json"))
    except (zipfile.BadZipFile, KeyError, ValueError) as exc:
        raise ValueError(f"Archive terrain invalide : {exc}") from exc
    if manifest.get("schema") != EXPORT_SCHEMA:
        raise ValueError(f"Schéma d'archive non reconnu (attendu {EXPORT_SCHEMA})")
    if not isinstance(photos, list) or not isinstance(yields, list) or len(photos) + len(yields) > 5000:
        raise ValueError("Contenu de l'archive invalide ou trop volumineux")
    if any(row.get("status") == "validated" for row in photos + yields):
        _check_token(token)
        if not reviewer.strip():
            raise ValueError("Nom de l'agronome réviseur requis pour réimporter des données validées")

    regions, crops = _valid_refs()
    ensure_tables()
    with data_store.connection() as conn:
        existing_hashes = set()
        for (fp,) in conn.execute("SELECT file_path FROM field_photos"):
            path = DATA_DIR / fp
            if path.is_file():
                existing_hashes.add(hashlib.sha256(path.read_bytes()).hexdigest())
        existing_yields = {_yield_fingerprint(dict(r)) for r in conn.execute("SELECT * FROM field_yields")}

    staged_photos, staged_yields = [], []
    seen_hashes, seen_yields = set(), set()
    for p in photos:
        if p.get("consent") != 1 or p.get("status") not in ("pending", "validated", "rejected"):
            raise ValueError("Métadonnée photo invalide (consentement ou statut)")
        if p.get("region") not in regions or p.get("crop") not in crops or p.get("label") not in CLASSES:
            raise ValueError("Région, culture ou étiquette invalide dans l'archive")
        name = PurePosixPath(str(p.get("file_path", ""))).name
        if not name.startswith("photo_") or not name.endswith(".jpg") or "photos/" + name not in names:
            raise ValueError(f"Fichier photo absent de l'archive : {name}")
        image_bytes = zf.read("photos/" + name)
        if not image_bytes or len(image_bytes) > 8 * 1024 * 1024:
            raise ValueError(f"Image illisible ou trop volumineuse : {name}")
        extract_features(image_bytes)
        digest = hashlib.sha256(image_bytes).hexdigest()
        if digest in existing_hashes or digest in seen_hashes:
            continue
        seen_hashes.add(digest)
        staged_photos.append((p, image_bytes))
    for y in yields:
        if y.get("consent") != 1 or y.get("status") not in ("pending", "validated", "rejected"):
            raise ValueError("Métadonnée relevé invalide (consentement ou statut)")
        if y.get("region") not in regions or y.get("crop") not in crops:
            raise ValueError("Région ou culture invalide dans l'archive")
        fp = _yield_fingerprint(y)
        if fp in existing_yields or fp in seen_yields:
            continue
        seen_yields.add(fp)
        staged_yields.append(y)

    written = []
    try:
        with data_store.connection() as conn:
            for p, image_bytes in staged_photos:
                cur = conn.execute(
                    """INSERT INTO field_photos (created_at,observed_date,region,crop,label,observer,organization,consent,file_path,status,reviewer,reviewed_at,review_note)
                       VALUES (?,?,?,?,?,?,?,1,'',?,?,?,?)""",
                    (p.get("created_at") or _now(), p["observed_date"], p["region"], p["crop"], p["label"],
                     p["observer"], p.get("organization") or "", p["status"], p.get("reviewer"),
                     p.get("reviewed_at"), p.get("review_note") or ""),
                )
                pid = int(cur.lastrowid)
                rel = f"field_photos/photo_{pid}.jpg"
                target = DATA_DIR / rel
                target.write_bytes(image_bytes)
                written.append(target)
                conn.execute("UPDATE field_photos SET file_path=? WHERE id=?", (rel, pid))
            for y in staged_yields:
                conn.execute(
                    """INSERT INTO field_yields (created_at,observed_date,region,crop,season,year,area_ha,measured_yield_kg_ha,
                       measurement_method,observer,organization,consent,status,reviewer,reviewed_at)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,1,?,?,?)""",
                    (y.get("created_at") or _now(), y["observed_date"], y["region"], y["crop"], y["season"],
                     int(y["year"]), float(y["area_ha"]), float(y["measured_yield_kg_ha"]),
                     y["measurement_method"], y["observer"], y.get("organization") or "",
                     y["status"], y.get("reviewer"), y.get("reviewed_at")),
                )
            conn.commit()
    except Exception:
        for path in written:
            path.unlink(missing_ok=True)
        raise
    evaluate_validated(force=True)
    return {
        "imported_photos": len(staged_photos), "skipped_photos": len(photos) - len(staged_photos),
        "imported_yields": len(staged_yields), "skipped_yields": len(yields) - len(staged_yields),
        "validated_status_preserved": any(row.get("status") == "validated" for row in photos + yields),
        "note": "Doublons ignorés ; aucune donnée n'a été générée. Le statut « validé » n'est conservé "
                "que si le jeton agronome serveur a été fourni.",
    }


def status() -> dict:
    ensure_tables()
    with data_store.connection() as conn:
        photos = [dict(r) for r in conn.execute("SELECT label,status FROM field_photos")]
        yields = [dict(r) for r in conn.execute("SELECT status FROM field_yields")]
    by_label = Counter(p["label"] for p in photos if p["status"] == "validated")
    validated_photos = sum(by_label.values())
    validated_yields = sum(1 for y in yields if y["status"] == "validated")
    enough_classes = sum(1 for c in CLASSES if by_label.get(c, 0) >= MIN_PHOTOS_PER_CLASS)
    leaf_ready = enough_classes >= 6
    yield_ready = validated_yields >= MIN_YIELD_RECORDS
    return {
        "photos": {
            "pending": sum(1 for p in photos if p["status"] == "pending"),
            "validated": validated_photos,
            "rejected": sum(1 for p in photos if p["status"] == "rejected"),
            "validated_by_class": {c: by_label.get(c, 0) for c in CLASSES},
            "classes_ready": enough_classes,
            "min_per_class": MIN_PHOTOS_PER_CLASS,
            "review_configured": bool(os.getenv("AGRONOMIST_REVIEW_TOKEN")),
        },
        "yields": {
            "pending": sum(1 for y in yields if y["status"] == "pending"),
            "validated": validated_yields,
            "rejected": sum(1 for y in yields if y["status"] == "rejected"),
            "min_records": MIN_YIELD_RECORDS,
        },
        "model_validation": {
            "leaf_scan": "validé_terrain" if leaf_ready else "non_validé_terrain",
            "crop_yield": "validé_terrain" if yield_ready else "non_validé_terrain",
            "synthetic_only": not (leaf_ready and yield_ready),
            "message": (
                "Jeu terrain insuffisant : les modèles restent indicatifs (entraînés sur des jeux synthétiques calibrés)."
                if not (leaf_ready and yield_ready)
                else "Évaluation terrain disponible : consulter /api/field/evaluation."
            ),
            "evaluation_available": leaf_ready or yield_ready,
        },
        "storage_note": (
            "Sans disque persistant (Render Free), exporter le jeu terrain en ZIP avant chaque "
            "redéploiement puis le réimporter ensuite ; un disque persistant ou un stockage objet "
            "reste recommandé pour une conservation automatique."
        ),
    }


def _wilson_ci(correct: int, total: int, z: float = 1.96) -> list[float]:
    if total == 0:
        return [0.0, 0.0]
    p = correct / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]


def evaluate_validated(force: bool = False) -> dict:
    """Évalue les modèles uniquement sur des données terrain validées par un agronome."""
    st = status()
    if st["model_validation"]["evaluation_available"] and EVAL_PATH.exists() and not force:
        return json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    leaf_ready = st["model_validation"]["leaf_scan"] == "validé_terrain"
    yield_ready = st["model_validation"]["crop_yield"] == "validé_terrain"
    report = {
        "evaluable": leaf_ready or yield_ready,
        "evaluated_at": _now(),
        "leaf_scan": {"evaluable": leaf_ready, "reason": "Moins de 20 photos validées par classe sur au moins 6 classes"},
        "crop_yield": {"evaluable": yield_ready, "reason": "Moins de 30 relevés parcelliers validés"},
        "note": "Métriques calculées exclusivement sur des données réelles validées par un agronome.",
    }
    if leaf_ready:
        import joblib
        import numpy as np
        from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
        from app.services.leaf_scanner import MODEL_PATH
        model = joblib.load(MODEL_PATH)
        with data_store.connection() as conn:
            rows = [dict(r) for r in conn.execute("SELECT label,file_path FROM field_photos WHERE status='validated'")]
        X, y = [], []
        for r in rows:
            path = DATA_DIR / r["file_path"]
            if path.exists():
                X.append(extract_features(path.read_bytes())["vector"])
                y.append(r["label"])
        if X:
            pred = model.predict(np.asarray(X, dtype=np.float32))
            correct = int(sum(p == t for p, t in zip(pred, y)))
            labels = list(model.classes_)
            report["leaf_scan"] = {
                "evaluable": True,
                "samples": len(y),
                "accuracy": round(float(accuracy_score(y, pred)), 4),
                "accuracy_ci95_wilson": _wilson_ci(correct, len(y)),
                "macro_f1": round(float(f1_score(y, pred, average="macro", labels=labels, zero_division=0)), 4),
                "classes": labels,
                "confusion_matrix": confusion_matrix(y, pred, labels=labels).tolist(),
                "basis": "Photos réelles de terrain validées par un agronome",
            }
    if yield_ready:
        from sklearn.metrics import mean_absolute_error, r2_score
        with data_store.connection() as conn:
            rows = [dict(r) for r in conn.execute("SELECT * FROM field_yields WHERE status='validated'")]
        # Les relevés sont comparés au rendement de référence FAOSTAT/culture (moyenne nationale),
        # pas à une prédiction parcellière qui utiliserait le vrai rendement mesuré en entrée.
        faostat = {c["name"]: c.get("faostat_yield_kg_ha_2024") for c in data_store.crops()}
        y_true, y_ref, y_pred = [], [], []
        for r in rows:
            true_t = r["measured_yield_kg_ha"] / 1000.0
            ref_t = (faostat.get(r["crop"]) or 0) / 1000.0
            if ref_t <= 0:
                continue
            y_true.append(true_t)
            y_ref.append(ref_t)
        if y_true:
            report["crop_yield"] = {
                "evaluable": True,
                "samples": len(y_true),
                "baseline": "Rendement national FAOSTAT 2024 par culture (référence, non calibrée parcelle)",
                "baseline_mae_t_ha": round(float(mean_absolute_error(y_true, y_ref)), 4),
                "baseline_r2": round(float(r2_score(y_true, y_ref)), 4),
                "note": "Comparaison honnête du relevé parcellier à la moyenne nationale FAOSTAT ; "
                        "un modèle parcellier ré-entraîné sur ces relevés sera évalué en jeu de test distinct.",
                "basis": "Relevés parcelliers réels validés par un agronome",
            }
    if report["evaluable"]:
        EVAL_PATH.parent.mkdir(parents=True, exist_ok=True)
        EVAL_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report
