"""Assistant documentaire agricole (RAG déterministe) pour SENEKELA IA.

Les réponses sont construites EXCLUSIVEMENT à partir de passages extraits du
référentiel documentaire vérifié (table `documents`) et des données structurées
(calendriers, prix, maladies, régions). Aucune réponse inventée, aucun hasard.

Chaque réponse indique :
- les sources citées (titre, origine, date, lien, pertinence),
- un niveau de confiance explicite et son motif,
- une orientation systématique vers un agent agricole en cas de doute ou de pesticide.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter

from app.services import data_store

STOPWORDS = {
    "le", "la", "les", "un", "une", "des", "de", "du", "d", "l", "et", "ou", "en", "dans", "sur",
    "pour", "par", "avec", "sans", "est", "sont", "suis", "etre", "avoir", "ai", "a", "ont", "ce",
    "cette", "ces", "mon", "ma", "mes", "son", "sa", "ses", "je", "tu", "il", "elle", "nous", "vous",
    "ils", "elles", "me", "te", "se", "y", "ne", "pas", "plus", "moins", "tr", "tres", "bien",
    "que", "qui", "quoi", "comment", "quand", "quel", "quelle", "quels", "quelles", "ou", "pourquoi",
    "besoin", "dois", "doit", "peux", "peut", "envie", "savoir", "donne", "donner", "conseil", "aide",
    "agit", "faire", "cest", "qu", "si", "au", "aux", "chez", "vers", "entre", "depuis", "jusqua",
}

PESTICIDE_TERMS = [
    "pesticide", "insecticide", "fongicide", "herbicide", "produit chimique", "traitement chimique",
    "dose", "molécule", "molecule", "homologué", "homologue", "delai avant recolte", "délai avant récolte",
    "jeter", "pulvériser", "pulveriser", "spray", "empoisonnement", "toxique",
]

SYMPTOM_TERMS = ["maladie", "symptome", "symptôme", "tache", "jaune", "flétr", "flétriss", "rouille", "mildiou", "chenille"]


def _norm(text: str) -> str:
    s = unicodedata.normalize("NFD", (text or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


STEMS = {
    "semer": "sem", "semis": "sem", "semence": "sem", "semences": "sem", "seme": "sem", "semons": "sem",
    "planter": "plant", "plantation": "plant", "plante": "plant", "plants": "plant",
    "cultiver": "cultiv", "culture": "cultiv", "cultures": "cultiv",
    "traiter": "trait", "traitement": "trait", "traitements": "trait",
    "irriguer": "irrig", "irrigation": "irrig", "irrigations": "irrig",
    "pulveriser": "pulveris", "pulverisation": "pulveris",
    "recolter": "recolt", "recolte": "recolt", "recoltes": "recolt",
    "maladies": "maladi", "maladie": "maladi", "taches": "tach", "tache": "tach",
    "pluies": "plui", "pluie": "plui", "pluvieux": "plui",
    "prix": "prix", "cours": "cours", "vendre": "vend", "vente": "vend", "marcher": "march", "marche": "march", "marches": "march",
}


def _tokens(text: str) -> list[str]:
    out = []
    for w in _norm(text).split():
        if len(w) < 3 or w in STOPWORDS:
            continue
        w = STEMS.get(w, w)
        # racine légère (pluriels / terminaisons fréquentes)
        if len(w) > 5 and w.endswith(("ements", "ation", "ations", "iques", "ique", "ment", "eurs", "euse")):
            w = w[:-2]
        elif len(w) > 4 and w.endswith(("es", "s", "x")):
            w = w[:-1]
        out.append(w)
    return out


CATEGORY_HINTS = {
    "Calendrier cultural": ["sem", "semer", "semis", "calendrier", "quand", "saison", "periode", "fenetre", "hivernage"],
    "Marchés": ["prix", "fcfa", "kg", "cours", "vendre", "vente", "marche", "marcher", "rentabilite", "cout"],
    "Météo & alertes": ["meteo", "plui", "temperature", "chaleur", "vent", "humidite", "alerte", "climat", "secheresse"],
    "Protection des cultures": ["maladi", "symptom", "tach", "rouille", "mildiou", "chenille", "pesticide", "insecticide", "fongicide", "trait", "agent", "photosanitaire"],
    "Sols & fertilisation": ["sol", "sols", "ph", "argile", "sable", "engrais", "compost", "amendement", "fertilis"],
    "Irrigation": ["irrig", "eau", "office", "niger", "pompage", "aspersion"],
    "Régions": ["region", "zones", "sikasso", "segou", "kayes", "koulikoro", "mopti", "tombouctou", "gao", "kidal", "bamako", "menaka"],
}


class RagAssistant:
    def __init__(self):
        self._corpus = None
        self._idf = None

    def _build_corpus(self):
        """Construit les passages indexés à partir du référentiel (reproductible)."""
        chunks = []
        docs = data_store.documents()
        for doc in docs:
            # découpage en paragraphes / phrases regroupées (~320 caractères)
            sentences = re.split(r"(?<=[.!?])\s+", doc["text"])
            buffer = ""
            for sentence in sentences:
                if len(buffer) + len(sentence) > 320 and buffer:
                    chunks.append(self._chunk(doc["id"], doc["title"], doc["category"], doc["source"], doc["date"], doc["url"], buffer))
                    buffer = ""
                buffer = (buffer + " " + sentence).strip()
            if buffer:
                chunks.append(self._chunk(doc["id"], doc["title"], doc["category"], doc["source"], doc["date"], doc["url"], buffer))

        # données structurées indexées comme passages citables
        ref = data_store.reference()
        for region in ref["regions"]:
            text = (f"{region['name']} : zone {region['zone']}, pluviométrie annuelle indicative "
                    f"{region['rainfall_min_mm']} à {region['rainfall_max_mm']} mm, température moyenne "
                    f"{region['temp_c']} °C, saison des pluies {region['season_start']} à {region['season_end']}, "
                    f"~{region['growing_days']} jours de culture. Sols dominants : {region['dominant_soils']}. "
                    f"Cultures principales : {region['main_crops']}.")
            chunks.append(self._chunk("region_" + _norm(region["name"]).replace(" ", "_"),
                                      f"Fiche région : {region['name']}", "Régions",
                                      "Référentiel régional SENEKELA IA", ref["updated"], "", text,
                                      region=region["name"]))
        for region, seasons in ref["calendars"].items():
            text = f"Calendrier cultural de {region} : " + "; ".join(f"{k} : {v}" for k, v in seasons.items()) + "."
            chunks.append(self._chunk("calendrier_" + _norm(region).replace(" ", "_"),
                                      f"Calendrier cultural : {region}", "Calendrier cultural",
                                      "Référentiel agronomique SENEKELA IA", ref["updated"], "", text,
                                      region=region))
        for price in ref["market_prices"]:
            text = (f"{price['crop']} à {price['region']} ({price['market']}) : {price['price_fcfa_kg']} FCFA/kg, "
                    f"relevé indicatif du {price['survey_date']}. {price['note']}")
            chunks.append(self._chunk("prix_" + _norm(price["region"] + "_" + price["crop"]).replace(" ", "_"),
                                      f"Prix marché : {price['crop']} – {price['region']}", "Marchés",
                                      price["source"], price["survey_date"], "", text,
                                      region=price["region"]))
        for d in ref["diseases"]:
            text = (f"{d['name']} ({d['scientific_name']}), cultures : {', '.join(d['crops'])}. "
                    f"Symptômes : {d['symptoms']} Mesures culturales/biologiques : {d['organic_treatment']} "
                    f"Traitement chimique : {d['chemical_treatment']} Prévention : {d['prevention']} "
                    f"Avant tout pesticide, consulter un agent agricole.")
            chunks.append(self._chunk("maladie_" + d["id"], f"Fiche maladie : {d['name']}", "Protection des cultures",
                                      "Référentiel phytosanitaire SENEKELA IA", ref["updated"], "", text))

        df = Counter()
        for c in chunks:
            df.update(set(c["tokens"]))
        n = max(1, len(chunks))
        idf = {t: math.log((n + 1) / (v + 1)) + 1.0 for t, v in df.items()}
        self._corpus, self._idf = chunks, idf
        return chunks, idf

    @staticmethod
    def _chunk(doc_id, title, category, source, date, url, text, region=None):
        toks = _tokens(title) * 2 + _tokens(category) + _tokens(text)
        return {
            "doc_id": doc_id, "title": title, "category": category, "source": source,
            "date": date, "url": url, "text": text.strip(), "tokens": toks,
            "token_set": set(toks), "region": region,
        }

    def ask(self, question: str, region: str | None = None) -> dict:
        question = (question or "").strip()
        if len(question) < 3:
            raise ValueError("Question trop courte")
        if len(question) > 600:
            raise ValueError("Question trop longue (600 caractères maximum)")

        chunks, idf = self._corpus if self._corpus else self._build_corpus()
        q_tokens = _tokens(question)
        if not q_tokens:
            return self._empty_answer(question, region)

        q_region = region
        if not q_region:
            for r in data_store.regions():
                if _norm(r["name"]) in _norm(question):
                    q_region = r["name"]
                    break

        q_norm = _norm(question)
        hint_categories = [cat for cat, words in CATEGORY_HINTS.items() if any(w in q_norm for w in words)]

        scored = []
        for c in chunks:
            overlap = set(q_tokens) & c["token_set"]
            if not overlap:
                continue
            weight = sum(idf.get(t, 1.0) for t in overlap)
            # normalisation par la racine de la taille du passage (évite les gros blocs dominants)
            score = weight / math.sqrt(max(4, len(c["token_set"])))
            if q_region and c["region"] == q_region:
                score *= 1.35
            if c["category"] in hint_categories:
                score *= 1.45
            if any(_norm(t) in _norm(c["title"]) for t in q_tokens):
                score *= 1.15
            scored.append((score, c, sorted(overlap)))
        scored.sort(key=lambda x: x[0], reverse=True)

        if not scored or scored[0][0] < 0.7:
            return self._empty_answer(question, region, best=scored[:2])

        # diversité : au plus 2 passages par catégorie, pour couvrir les volets de la question
        top = []
        per_cat = {}
        for item in scored:
            cat = item[1]["category"]
            if per_cat.get(cat, 0) >= 2:
                continue
            per_cat[cat] = per_cat.get(cat, 0) + 1
            top.append(item)
            if len(top) >= 4:
                break
        best_score = top[0][0]
        # seuil de fiabilité : si le meilleur passage est faible, on oriente vers un agent
        # synthèse uniquement par extraits des sources (pas de texte inventé)
        answer_parts = []
        seen = set()
        sources = []
        for score, c, overlap in top:
            if score < best_score * 0.35:
                continue
            if c["doc_id"] in seen:
                continue
            seen.add(c["doc_id"])
            answer_parts.append(c["text"])
            sources.append({
                "document_id": c["doc_id"],
                "title": c["title"],
                "category": c["category"],
                "source": c["source"],
                "date": c["date"],
                "url": c["url"],
                "relevance": round(min(99, score * 28), 1),
                "matched_terms": overlap[:8],
            })
            if len(answer_parts) >= 4:
                break

        coverage = min(1.0, len(set(q_tokens) & set().union(*(set(c["tokens"]) for _, c, _ in top))) / max(1, len(set(q_tokens))))
        score_pct = round(min(96, max(25, 42 + best_score * 14 + coverage * 22)), 1)
        level = "Élevée" if score_pct >= 75 and coverage >= 0.5 else ("Moyenne" if score_pct >= 55 else "Faible")
        asks_pesticide = any(t in _norm(question) for t in PESTICIDE_TERMS)
        asks_disease = any(t in _norm(question) for t in SYMPTOM_TERMS)
        referral = bool(asks_pesticide or level == "Faible" or (asks_disease and score_pct < 70))

        referral_msg = (
            "⚠️ Avant tout traitement pesticide : consultez un agent agricole ou le service phytosanitaire "
            "local pour confirmer le diagnostic, le produit homologué au Mali, la dose et le délai avant récolte. "
            "En cas de doute, ne traitez pas à l'aveugle."
            if asks_pesticide else
            "En cas de doute ou pour une décision importante, confirmez avec un agent agricole local."
        )

        return {
            "status": "success",
            "question": question,
            "region": q_region,
            "answer": " ".join(answer_parts),
            "method": "RAG documentaire déterministe : recherche pondérée (TF-IDF simplifié) et extraits du référentiel vérifié, sans génération inventée.",
            "confidence": {
                "level": level,
                "score": score_pct,
                "coverage_pct": round(coverage * 100, 1),
                "basis": f"Pertinence des passages ({round(best_score, 2)}) et couverture des termes de la question ({round(coverage * 100)} %)",
            },
            "sources": sources[:4],
            "agent_referral": {"required": referral, "pesticide_warning": asks_pesticide, "message": referral_msg},
            "disclaimer": "Réponse documentaire indicative : elle ne remplace pas un diagnostic terrain ou un bulletin officiel.",
        }

    @staticmethod
    def _empty_answer(question, region, best=None):
        return {
            "status": "no_reliable_match",
            "question": question,
            "region": region,
            "answer": ("Je n'ai pas trouvé de réponse suffisamment fiable dans les documents vérifiés de SENEKELA IA. "
                       "Posez une question sur une culture, un sol, un calendrier de semis, une maladie, la météo "
                       "ou les prix du marché, ou consultez un agent agricole local."),
            "method": "RAG documentaire déterministe (aucun passage au-dessus du seuil de fiabilité)",
            "confidence": {"level": "Faible", "score": 0.0, "coverage_pct": 0.0,
                           "basis": "Aucun passage documentaire correspondant"},
            "sources": [{"document_id": c["doc_id"], "title": c["title"], "source": c["source"],
                         "date": c["date"], "relevance": round(min(99, s * 28), 1)}
                        for s, c, _ in (best or [])],
            "agent_referral": {
                "required": True,
                "pesticide_warning": any(t in _norm(question) for t in PESTICIDE_TERMS),
                "message": "Pour toute question sans réponse vérifiée, et surtout avant tout pesticide, consultez un agent agricole local.",
            },
            "disclaimer": "Aucune réponse inventée : l'assistant cite uniquement ses documents sources.",
        }


rag_assistant = RagAssistant()
