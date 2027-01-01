#!/usr/bin/env python3
"""Import par lot de VRAIES données terrain maliennes dans SENEKELA IA.

Aucune donnée n'est générée : le script lit uniquement des fichiers réels
(photos + CSV de métadonnées) et les envoie à l'API /api/field.

Circuit respecté :
  1. Dépôt -> toujours 'pending' (consentement explicite requis).
  2. Revue agronome optionnelle (--review + AGRONOMIST_REVIEW_TOKEN) -> 'validated'.
  3. Sauvegarde ZIP optionnelle (--backup) avant un redéploiement Render Free.

Usage :
  python3 backend/scripts/import_terrain_lot.py --init-templates ./lot_terrain
  # remplir ./lot_terrain/photos.csv, ./lot_terrain/yields.csv et copier les JPG dans ./lot_terrain/photos/
  python3 backend/scripts/import_terrain_lot.py --dir ./lot_terrain --consent-declared --dry-run
  python3 backend/scripts/import_terrain_lot.py --dir ./lot_terrain --consent-declared \
      --review --reviewer "Dr Nom" --backup ./sauvegarde_terrain.zip
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CLASSES = {
    "chenille_legionnaire", "mildiou", "rouille", "virose_riz",
    "anthracnose", "alternariose", "fusariose", "plante_saine",
}
REGIONS = {
    "Bamako", "Bandiagara", "Bougouni", "Dioïla", "Douentza", "Gao",
    "Kayes", "Kidal", "Kita", "Koulikoro", "Koutiala", "Mopti",
    "Ménaka", "Nara", "Nioro du Sahel", "San", "Sikasso", "Ségou",
    "Taoudénit", "Tombouctou",
}
CROPS = {
    "Anacarde", "Arachide", "Chou", "Coton", "Fonio", "Gombo",
    "Haricot vert", "Igname", "Mangue", "Maïs", "Milet", "Niébé",
    "Oignon", "Pastèque", "Patate douce", "Pomme de terre", "Riz",
    "Sorgho", "Sésame", "Tomate",
}
PHOTO_HEADER = ["filename", "region", "crop", "label", "observed_date", "observer", "organization", "consent"]
YIELD_HEADER = [
    "region", "crop", "season", "year", "area_ha", "measured_yield_kg_ha",
    "measurement_method", "observed_date", "observer", "organization", "consent",
]
MAX_IMAGE_BYTES = 8 * 1024 * 1024
TRUE_VALUES = {"1", "oui", "yes", "true", "vrai"}


class ApiError(Exception):
    pass


def _opener() -> urllib.request.OpenerDirector:
    """Essaye TLS vérifié, puis repli non vérifié si le poste n'a pas les CA."""
    try:
        ctx = ssl.create_default_context()
        return urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))
    except Exception:
        return urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))


def api_request(base: str, path: str, *, data: bytes | None = None,
                content_type: str | None = None) -> bytes:
    url = base.rstrip("/") + path
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET")
    req.add_header("User-Agent", "SENEKELA-IA-import-lot/1.0")
    if content_type:
        req.add_header("Content-Type", content_type)
    opener = _opener()
    try:
        with opener.open(req, timeout=60) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:400]
        raise ApiError(f"HTTP {exc.code} sur {path} : {body}") from exc
    except urllib.error.URLError as exc:
        if isinstance(getattr(exc, "reason", None), ssl.SSLError):
            print("Attention : certificat TLS non vérifiable depuis ce poste, repli sans vérification.", file=sys.stderr)
            insecure = urllib.request.build_opener(
                urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
            with insecure.open(req, timeout=60) as resp:
                return resp.read()
        raise ApiError(f"Réseau indisponible sur {url} : {exc}") from exc


def api_json(base: str, path: str) -> dict:
    return json.loads(api_request(base, path).decode("utf-8"))


def multipart(fields: dict[str, str], file_field: str | None = None,
              filename: str | None = None, file_bytes: bytes | None = None) -> tuple[bytes, str]:
    boundary = "----SenekelaBatch" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    parts: list[bytes] = []
    for key, value in fields.items():
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode("utf-8")
        )
    if file_field and filename and file_bytes is not None:
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{file_field}\"; filename=\"{filename}\"\r\n"
            "Content-Type: image/jpeg\r\n\r\n".encode("utf-8") + file_bytes + b"\r\n"
        )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def read_csv(path: Path, header: list[str]) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None or set(header) - set(reader.fieldnames):
            raise ValueError(f"{path.name} : colonnes attendues {', '.join(header)} ; trouvées {reader.fieldnames}")
        return [dict(row) for row in reader if any((v or "").strip() for v in row.values())]


def consent_ok(row: dict, consent_declared: bool) -> bool:
    raw = (row.get("consent") or "").strip().lower()
    if raw:
        return consent_declared and raw in TRUE_VALUES
    return consent_declared


def check_refs(row: dict) -> list[str]:
    errors = []
    if (row.get("region") or "").strip() not in REGIONS:
        errors.append("région inconnue")
    if (row.get("crop") or "").strip() not in CROPS:
        errors.append("culture inconnue")
    return errors


def validate_photo_row(row: dict, photos_dir: Path, consent_declared: bool) -> tuple[Path | None, list[str]]:
    errors = check_refs(row)
    label = (row.get("label") or "").strip()
    if label not in CLASSES:
        errors.append(f"étiquette invalide ({label})")
    date = (row.get("observed_date") or "").strip()
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        errors.append("observed_date doit être AAAA-MM-JJ")
    if not (row.get("observer") or "").strip():
        errors.append("observateur obligatoire")
    if not consent_ok(row, consent_declared):
        errors.append("consentement explicite requis (--consent-declared + colonne consent)")
    filename = (row.get("filename") or "").strip()
    path = (photos_dir / filename).resolve() if filename else None
    if not filename or not path or photos_dir.resolve() not in path.parents:
        errors.append("filename absent ou hors dossier photos/")
    elif not path.is_file():
        errors.append(f"fichier introuvable : {filename}")
    elif path.stat().st_size > MAX_IMAGE_BYTES:
        errors.append(f"image > 8 Mo : {filename}")
    return path, errors


def validate_yield_row(row: dict, consent_declared: bool) -> list[str]:
    errors = check_refs(row)
    try:
        year = int((row.get("year") or "").strip())
        if not 1990 <= year <= 2100:
            errors.append("année hors plage")
    except ValueError:
        errors.append("année invalide")
    for key in ("area_ha", "measured_yield_kg_ha"):
        try:
            if float((row.get(key) or "").strip()) <= 0:
                errors.append(f"{key} doit être > 0")
        except ValueError:
            errors.append(f"{key} invalide")
    if not (row.get("season") or "").strip():
        errors.append("saison obligatoire (ex. Hivernage, Contre-saison)")
    if len((row.get("measurement_method") or "").strip()) < 3:
        errors.append("méthode de mesure obligatoire")
    try:
        datetime.strptime((row.get("observed_date") or "").strip(), "%Y-%m-%d")
    except ValueError:
        errors.append("observed_date doit être AAAA-MM-JJ")
    if not (row.get("observer") or "").strip():
        errors.append("observateur obligatoire")
    if not consent_ok(row, consent_declared):
        errors.append("consentement explicite requis")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Import par lot de données terrain réelles maliennes dans SENEKELA IA")
    ap.add_argument("--base-url", default="https://senekela-ia.onrender.com")
    ap.add_argument("--dir", type=Path, help="Dossier contenant photos/, photos.csv et/ou yields.csv")
    ap.add_argument("--init-templates", type=Path, help="Créer un dossier avec les CSV vierges et photos/")
    ap.add_argument("--consent-declared", action="store_true",
                    help="Confirmer que les contributeurs ont donné leur consentement explicite de diffusion")
    ap.add_argument("--dry-run", action="store_true", help="Valider localement sans rien envoyer")
    ap.add_argument("--review", action="store_true", help="Soumettre la revue agronome après dépôt")
    ap.add_argument("--reviewer", default="", help="Nom de l'agronome réviseur (obligatoire avec --review)")
    ap.add_argument("--token", default=os.getenv("AGRONOMIST_REVIEW_TOKEN", ""),
                    help="Jeton de revue agronome (défaut : variable AGRONOMIST_REVIEW_TOKEN)")
    ap.add_argument("--backup", type=Path, help="Exporter le jeu terrain en ZIP vers ce chemin après import")
    ap.add_argument("--export-only", type=Path, help="Télécharger uniquement la sauvegarde ZIP vers ce chemin")
    args = ap.parse_args()

    if args.init_templates:
        d = args.init_templates
        (d / "photos").mkdir(parents=True, exist_ok=True)
        for name, header in (("photos.csv", PHOTO_HEADER), ("yields.csv", YIELD_HEADER)):
            p = d / name
            if not p.exists():
                with p.open("w", encoding="utf-8", newline="") as fh:
                    csv.writer(fh).writerow(header)
        print(f"Modèles créés dans {d.resolve()} (aucune donnée pré-remplie).")
        return 0

    if args.export_only:
        data = api_request(args.base_url, "/api/field/export")
        args.export_only.write_bytes(data)
        print(f"Sauvegarde ZIP enregistrée : {args.export_only.resolve()} ({len(data)} o)")
        return 0

    if not args.dir:
        ap.error("--dir est requis (ou --init-templates / --export-only)")

    d = args.dir
    photos_dir = d / "photos"
    photo_rows = read_csv(d / "photos.csv", PHOTO_HEADER)
    yield_rows = read_csv(d / "yields.csv", YIELD_HEADER)
    if not photo_rows and not yield_rows:
        print("Aucune ligne dans photos.csv / yields.csv : rien à importer.")
        return 1
    if not args.consent_declared:
        print("REFUS : --consent-declared est obligatoire (consentement explicite du contributeur).", file=sys.stderr)
        return 1
    if args.review and (not args.reviewer.strip() or not args.token):
        print("REFUS : --review exige --reviewer et AGRONOMIST_REVIEW_TOKEN (ou --token).", file=sys.stderr)
        return 1

    errors: list[str] = []
    valid_photos = []
    for i, row in enumerate(photo_rows, 2):
        path, errs = validate_photo_row(row, photos_dir, args.consent_declared)
        if errs:
            errors.append(f"photos.csv:{i} : {', '.join(errs)}")
        elif path is not None:
            valid_photos.append((row, path))
    valid_yields = []
    for i, row in enumerate(yield_rows, 2):
        errs = validate_yield_row(row, args.consent_declared)
        if errs:
            errors.append(f"yields.csv:{i} : {', '.join(errs)}")
        else:
            valid_yields.append(row)

    for e in errors:
        print("ERREUR", e, file=sys.stderr)
    print(f"Validation locale : {len(valid_photos)} photo(s), {len(valid_yields)} relevé(s), {len(errors)} erreur(s)")
    if args.dry_run or errors or (not valid_photos and not valid_yields):
        return 1 if (errors or (not args.dry_run and not valid_photos and not valid_yields)) else 0

    created_photo_ids, created_yield_ids = [], []
    for row, path in valid_photos:
        fields = {
            "region": row["region"].strip(), "crop": row["crop"].strip(), "label": row["label"].strip(),
            "observed_date": row["observed_date"].strip(), "observer": row["observer"].strip(),
            "organization": (row.get("organization") or "").strip(), "consent": "true",
        }
        body, ctype = multipart(fields, "file", path.name, path.read_bytes())
        try:
            res = json.loads(api_request(args.base_url, "/api/field/photos", data=body, content_type=ctype))
            created_photo_ids.append(int(res["id"]))
            print(f"  photo déposée : {path.name} -> id {res['id']} ({res['status']})")
        except (ApiError, KeyError, ValueError) as exc:
            print(f"  ECHEC photo {path.name} : {exc}", file=sys.stderr)

    for row in valid_yields:
        payload = {
            "region": row["region"].strip(), "crop": row["crop"].strip(),
            "season": row["season"].strip(), "year": int(row["year"]),
            "area_ha": float(row["area_ha"]), "measured_yield_kg_ha": float(row["measured_yield_kg_ha"]),
            "measurement_method": row["measurement_method"].strip(),
            "observed_date": row["observed_date"].strip(), "observer": row["observer"].strip(),
            "organization": (row.get("organization") or "").strip(), "consent": True,
        }
        try:
            res = json.loads(api_request(
                args.base_url, "/api/field/yields",
                data=json.dumps(payload).encode("utf-8"), content_type="application/json"))
            created_yield_ids.append(int(res["id"]))
            print(f"  relevé déposé : {res['id']} ({res['status']})")
        except (ApiError, KeyError, ValueError) as exc:
            print(f"  ECHEC relevé : {exc}", file=sys.stderr)

    if args.review:
        review = {"reviewer": args.reviewer.strip(), "token": args.token, "decision": "validated"}
        body = json.dumps(review).encode("utf-8")
        for pid in created_photo_ids:
            try:
                api_request(args.base_url, f"/api/field/photos/{pid}/review", data=body,
                            content_type="application/json")
            except ApiError as exc:
                print(f"  ECHEC revue photo {pid} : {exc}", file=sys.stderr)
        for rid in created_yield_ids:
            try:
                api_request(args.base_url, f"/api/field/yields/{rid}/review", data=body,
                            content_type="application/json")
            except ApiError as exc:
                print(f"  ECHEC revue relevé {rid} : {exc}", file=sys.stderr)

    if args.backup:
        data = api_request(args.base_url, "/api/field/export")
        args.backup.write_bytes(data)
        print(f"Sauvegarde ZIP enregistrée : {args.backup.resolve()} ({len(data)} o)")

    status = api_json(args.base_url, "/api/field/status")
    print("État terrain :", json.dumps({
        "photos_validées": status["photos"]["validated"],
        "photos_en_attente": status["photos"]["pending"],
        "classes_prêtes": status["photos"]["classes_ready"],
        "relevés_validés": status["yields"]["validated"],
        "modèles": status["model_validation"]["leaf_scan"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ApiError, ValueError, OSError) as exc:
        print(f"ERREUR : {exc}", file=sys.stderr)
        sys.exit(1)
