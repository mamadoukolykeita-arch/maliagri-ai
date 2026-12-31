"""Moteur de recommandation agronomique déterministe (référentiel SQLite)."""
from app.services import data_store

def _clamp(v, lo, hi): return max(lo, min(hi, v))
def _fcfa(a): return f"{int(round(a)):,}".replace(",", " ") + " FCFA"

class RecommendationEngine:
    def __init__(self): self._cache=None
    def _load(self):
        if self._cache is None:
            self._cache={"regions":{r["name"]:r for r in data_store.regions()},"soils":{s["name"]:s for s in data_store.soils()},"crops":data_store.crops(),"suitability":data_store.suitability(),"calendars":data_store.calendars(),"seasons":data_store.reference()["seasons"],"irrigation_seasons":set(data_store.reference()["irrigation_seasons"]),"meta":data_store.meta()}
        return self._cache
    def predict(self, region, soil, area_ha, budget_fcfa, season):
        db=self._load()
        if region not in db["regions"]: raise ValueError(f"Région inconnue : {region}")
        if soil not in db["soils"]: raise ValueError(f"Type de sol inconnu : {soil}")
        if season not in db["seasons"]: raise ValueError(f"Saison inconnue : {season}")
        area_ha=float(area_ha); budget_fcfa=float(budget_fcfa)
        if not (0.1 <= area_ha <= 1000): raise ValueError("La superficie doit être comprise entre 0,1 et 1 000 ha")
        if not (0 <= budget_fcfa <= 1_000_000_000): raise ValueError("Le budget doit être compris entre 0 et 1 000 000 000 FCFA")
        reg=db["regions"][region]; rainfall=(reg["rainfall_min_mm"]+reg["rainfall_max_mm"])/2; temperature=reg["temp_c"]; is_dry=season in db["irrigation_seasons"]; ranked=[]
        for crop in db["crops"]:
            name=crop["name"]; base=db["suitability"][region][name]; reasons=[]; warnings=[]
            soil_adj = 5 if soil in crop["preferred_soils"] else -8
            (reasons if soil_adj>0 else warnings).append(f"Sol {soil} adapté" if soil_adj>0 else f"Sol {soil} peu favorable")
            rain_min,rain_max=crop["optimal_rain_min_mm"],crop["optimal_rain_max_mm"]
            if rain_min<=rainfall<=rain_max: rain_adj=3
            elif rainfall<rain_min: rain_adj=-min(14.0,(rain_min-rainfall)/60.0); warnings.append(f"Pluviométrie sous l'optimum ({rain_min} mm/an)")
            else: rain_adj=-min(10.0,(rainfall-rain_max)/100.0); warnings.append("Pluviométrie excédentaire")
            t_min,t_max=crop["optimal_temp_min_c"],crop["optimal_temp_max_c"]
            if t_min<=temperature<=t_max: temp_adj=2
            else: gap=t_min-temperature if temperature<t_min else temperature-t_max; temp_adj=-min(10.0,gap/2.0); warnings.append("Température hors plage optimale")
            season_adj = 3 if season in crop["seasons"] else -25
            if season not in crop["seasons"]: warnings.append(f"Saison '{season}' peu adaptée")
            if is_dry and not crop["irrigation_needed_dry"]: season_adj -= 15; warnings.append("Culture pluviale non adaptée en saison sèche sans irrigation")
            irrigation_required = is_dry and crop["irrigation_needed_dry"]
            if irrigation_required: warnings.append("Irrigation indispensable en saison sèche")
            score=int(round(_clamp(base+soil_adj+rain_adj+temp_adj+season_adj,5,99)))
            cost=int(round(crop["cost_fcfa_ha"]*area_ha)); budget_gap=max(0,int(round(cost-budget_fcfa))); affordable=budget_gap==0
            if not affordable: warnings.insert(0, f"Budget insuffisant : manque {_fcfa(budget_gap)}")
            yield_factor=_clamp(score/90.0,0.55,1.12)
            yha=round(_clamp(crop["base_yield_t_ha"]*yield_factor,crop["yield_min_t_ha"]*0.7,crop["yield_max_t_ha"]),2)
            total=round(yha*area_ha,2); revenue=int(round(total*1000*crop["price_fcfa_kg"])); net=revenue-cost; roi=round(net/max(1,cost)*100,1)
            ranked.append({"crop":name,"category":crop["category"],"compatibility_score":score,"agronomic_base_score":base,"reasons":reasons,"warnings":warnings,"budget_covered":affordable,"budget_gap_fcfa":budget_gap,"irrigation_required":irrigation_required,"duration_days":crop["duration_days"],"nitrogen_requirement_kg_ha":crop["nitrogen_requirement_kg_ha"],"drought_tolerance":crop["drought_tolerance"],"yield_per_ha_tons":yha,"total_yield_tons":total,"estimated_revenue_fcfa":revenue,"estimated_cost_fcfa":cost,"estimated_net_profit_fcfa":net,"roi_percentage":roi,"market_price_per_kg_fcfa":crop["price_fcfa_kg"],"description":crop["description"]})
        ranked.sort(key=lambda x:(x["compatibility_score"]-(0 if x["budget_covered"] else 18), x["estimated_net_profit_fcfa"]), reverse=True)
        top=ranked[:5]
        prices = {(p["region"], p["crop"]): p for p in data_store.market_prices()}
        for i,it in enumerate(top):
            it["rank"]=i+1
            score = it["compatibility_score"]
            level = "Élevée" if score >= 80 and it["budget_covered"] else ("Moyenne" if score >= 60 else "Faible")
            it["confidence"] = {
                "level": level,
                "score": min(95, max(35, score)),
                "basis": f"Score d'adéquation {score}/100 (sol, pluviométrie, température, saison, budget) sur référentiel {db['meta']['version']}",
                "agent_referral": score < 65 or not it["budget_covered"] or is_dry,
                "agent_referral_message": "Confirmer le choix, les doses d'intrants et les conditions locales avec un agent agricole avant tout engagement." if (score < 65 or not it["budget_covered"] or is_dry) else None,
            }
            it["source"] = {
                "reference": f"Référentiel agronomique SENEKELA IA v{db['meta']['version']} (table crop_region_suitability + crops + regions)",
                "regional_basis": f"{region} : {reg['rainfall_min_mm']}–{reg['rainfall_max_mm']} mm/an, {reg['temp_c']} °C, zone {reg['zone']}",
                "market_price": prices.get((region, it["crop"])),
                "faostat_yield_2024": (
                    f"{chosen.get('faostat_yield_kg_ha_2024')} kg/ha (moyenne nationale Mali 2024, {chosen.get('faostat_item')})"
                    if (chosen := next((c for c in db["crops"] if c["name"] == it["crop"]), None)) and chosen.get("faostat_yield_kg_ha_2024")
                    else None
                ),
                "updated": db["meta"]["updated"],
                "note": db["meta"]["source_note"],
            }
        sowing=db["calendars"][region].get(season,"Selon les pluies utiles locales")
        caution = []
        if is_dry: caution.append("Saison sèche : privilégier les cultures irriguées.")
        if budget_fcfa < 100000: caution.append("Budget très limité : viser des cultures à faible coût d'intrants.")
        caution.append("Avant tout pesticide ou engrais, demander l'avis d'un agent agricole local et respecter le délai avant récolte.")
        return {"query":{"region":region,"soil":soil,"area_ha":area_ha,"budget_fcfa":int(budget_fcfa),"season":season},"primary_recommendation":top[0],"all_recommendations":top,"sowing_window":sowing,"cautions":caution,"regional_insight":f"{region} ({reg['zone']}) : pluviométrie indicative {reg['rainfall_min_mm']}–{reg['rainfall_max_mm']} mm, température moyenne {reg['temp_c']} °C. Fenêtre : {sowing}.","method":{"name":"Scoring agronomique déterministe (référentiel local)","reference_version":db["meta"]["version"],"updated":db["meta"]["updated"],"source_note":db["meta"]["source_note"],"agent_referral_message":"Tout conseil est indicatif : en cas de doute (sol, eau, intrants, pesticides), consulter un agent agricole local."}}

engine = RecommendationEngine()
