"""Diagnostic phytosanitaire SENEKELA IA.

- Symptômes : correspondance pondérée déterministe (référentiel).
- Photo de feuille : analyse OpenCV (couleur/texture/lésions) + modèle ML entraîné.
- Combiné : fusion des indices (photo + symptômes + culture) => résultat explicable.

Aucune prédiction aléatoire. Résultat indicatif (pas un avis de laboratoire).
"""
from __future__ import annotations

from app.services import data_store
from app.services.leaf_scanner import leaf_scanner

MAX_IMAGE_BYTES = 8 * 1024 * 1024


class DiseaseDetectorService:
    def __init__(self):
        self._diseases = None
        self._tags = None

    def _load(self):
        if self._diseases is None:
            self._diseases = data_store.diseases()
            self._tags = {t["id"]: t["label"] for t in data_store.reference()["symptom_tags"]}
        return self._diseases, self._tags

    def _symptom_scores(self, selected, crop, diseases):
        scored = []
        for disease in diseases:
            weights = disease["symptom_weights"]
            score = sum(weights[t] for t in selected if t in weights)
            crop_bonus = 1.5 if (crop and (crop in disease["crops"] or "Toutes cultures" in disease["crops"])) else 0
            if score <= 0 and not (crop and crop_bonus and selected):
                # keep zero; but crop alone shouldn't decide
                pass
            max_possible = sum(weights.values()) + 1.5
            total = score + (crop_bonus if score > 0 else 0)
            ratio = total / max_possible if max_possible else 0
            conf = round(min(96.0, 45.0 + 55.0 * ratio), 1) if score > 0 else 0.0
            scored.append((disease, conf, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored

    def analyze_image(self, image_bytes: bytes = None, sample_id: str = None,
                      crop: str = None, symptoms: list[str] = None) -> dict:
        diseases, tags = self._load()

        if sample_id:
            match = next((d for d in diseases if d["id"] == sample_id), None)
            if match is None:
                raise ValueError(f"Échantillon inconnu : {sample_id}")
            return {
                "status": "success",
                "method": "Fiche de référence (cas pré-sélectionné)",
                "image": None,
                "scan": None,
                "diagnosis": self._format_diagnosis(match, None, [], [], method="Fiche de référence"),
                "symptom_tags": tags,
            }

        selected = symptoms or []
        if isinstance(selected, str):
            selected = [s.strip() for s in selected.split(",") if s.strip()]
        selected = [s for s in selected if s]
        unknown = [s for s in selected if s not in tags]
        if unknown:
            raise ValueError(f"Symptôme inconnu : {', '.join(unknown)}")

        scan = None
        scan_probs = {}
        if image_bytes:
            scan = leaf_scanner.predict(image_bytes)
            scan_probs = {k: v / 100.0 for k, v in scan["probabilities"].items()}

        if not selected and not scan:
            raise ValueError("Ajoutez une photo de feuille ou sélectionnez au moins un symptôme")

        # scores symptômes
        sym_scored = self._symptom_scores(selected, crop, diseases)
        sym_map = {d["id"]: conf for d, conf, _ in sym_scored}
        sym_has = any(conf > 0 for conf in sym_map.values())

        combined = []
        for disease in diseases:
            did = disease["id"]
            sym = (sym_map.get(did, 0.0) / 100.0)  # 0..1
            img = scan_probs.get(did, 0.0)          # 0..1
            crop_ok = bool(crop and (crop in disease["crops"] or "Toutes cultures" in disease["crops"]))

            if scan and selected:
                # fusion: image 55% + symptômes 35% + culture 10%
                base = 0.55 * img + 0.35 * sym + (0.10 if crop_ok else 0.0)
                conf = 35 + 60 * base
                reason = "Analyse photo (OpenCV) + symptômes"
            elif scan:
                base = 0.85 * img + (0.10 if crop_ok else 0.0)
                conf = 30 + 65 * base
                reason = "Analyse photo de la feuille (OpenCV + modèle entraîné)"
            else:
                base = sym + (0.05 if crop_ok and sym > 0 else 0.0)
                conf = 45 + 50 * min(base, 1.0)
                reason = "Correspondance des symptômes"

            # pénalité forte si culture donnée ne correspond pas du tout (sauf plante saine)
            if crop and not crop_ok and disease["id"] != "plante_saine":
                conf *= 0.75

            combined.append((disease, round(min(97.0, max(0.0, conf)), 1), reason))

        combined.sort(key=lambda x: x[1], reverse=True)
        top, confidence, method = combined[0]
        if scan and scan["quality"]["level"] == "Faible":
            confidence = round(confidence * 0.8, 1)
            method += " (photo de qualité faible : confiance réduite)"

        # si photo seule donne plante_saine mais très faible confiance visuelle, rester prudent
        if scan and not selected and top["id"] == "plante_saine" and scan["features"]["lesion_ratio"] > 15:
            # prendre la meilleure maladie non saine si proche
            for d, c, m in combined:
                if d["id"] != "plante_saine":
                    top, confidence, method = d, round(max(c, 45.0), 1), "Analyse photo (lésions détectées)"
                    break

        differentials = [
            {"id": d["id"], "name": d["name"], "score": conf}
            for d, conf, _ in combined[1:3]
        ]

        return {
            "status": "success",
            "method": method,
            "image": (scan["image"] if scan else None),
            "scan": ({
                "top": scan["top_id"],
                "top_confidence": scan["top_confidence"],
                "probabilities": scan["probabilities"],
                "features": scan["features"],
                "quality": scan["quality"],
                "model": scan["model"],
            } if scan else None),
            "diagnosis": self._format_diagnosis(
                top, confidence, selected, differentials,
                source={
                    "reference": "Référentiel phytosanitaire SENEKELA IA (table diseases)",
                    "image_model": ("OpenCV (features couleur/lésions) + modèle ML entraîné sur 320 000 échantillons synthétiques calibrés (v6.1, CV 3 plis). Non validé sur photos terrain réelles."
                                    if scan else "Aucune photo : symptômes déclarés uniquement"),
                    "document": "doc_maladies / doc_pesticides",
                    "updated": "2026-12-28",
                },
                method=method,
            ),
            "symptom_tags": tags,
        }

    def _format_diagnosis(self, disease: dict, confidence, selected: list, differentials: list, source=None, method="") -> dict:
        c = confidence if confidence is not None else 100.0
        level = "Élevée" if c >= 75 else ("Moyenne" if c >= 55 else "Faible")
        referral = c < 70 or disease["severity"] in ("Élevé", "Critique") or "Aucune cure" in disease["chemical_treatment"]
        return {
            "id": disease["id"],
            "disease_name": disease["name"],
            "scientific_name": disease["scientific_name"],
            "crop": ", ".join(disease["crops"]),
            "severity": disease["severity"],
            "confidence_score": confidence,
            "confidence": {
                "level": level,
                "score": c,
                "label": "Indice de correspondance / modèle (indicatif, pas un diagnostic de laboratoire). Modèle entraîné sur données synthétiques calibrées, non validé sur photos terrain.",
                "basis": method or "Référentiel phytosanitaire",
            },
            "confidence_label": "Indice de confiance (indicatif)" if confidence is not None else "Cas de référence",
            "source": source or {
                "reference": "Référentiel phytosanitaire SENEKELA IA (table diseases)",
                "document": "doc_maladies",
                "updated": "2026-12-28",
            },
            "agent_referral": {
                "required": bool(referral),
                "pesticide_warning": True,
                "message": "⚠️ Avant tout pesticide : consulter un agent agricole ou le service phytosanitaire local pour confirmer le diagnostic, la molécule homologuée au Mali, la dose et le délai avant récolte. En cas de doute, ne pas traiter à l'aveugle.",
            },
            "symptoms": disease["symptoms"],
            "selected_symptoms": [self._tags[s] for s in selected if s in self._tags],
            "organic_treatment": disease["organic_treatment"],
            "chemical_treatment": disease["chemical_treatment"],
            "prevention": disease["prevention"],
            "differentials": differentials,
        }


disease_detector = DiseaseDetectorService()
