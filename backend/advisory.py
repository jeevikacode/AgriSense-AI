"""Rule-based cultivation, irrigation, and fertilizer advisory for AgriSense AI.

All recommendations returned by this module are deterministic, rule-based
general agronomic guidelines — never AI predictions or fabricated lab reports.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from flask import Blueprint, jsonify, request

from backend.supabase_client import save_advisory_record

advisory_bp = Blueprint("advisory", __name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_PATH = PROJECT_ROOT / "machine_learning" / "crop_knowledge.json"

GROWTH_STAGES: dict[str, dict[str, str]] = {
    "germination": {
        "label": "Land Prep & Germination",
        "irrigation_rule": (
            "Provide light, uniform moisture immediately after sowing or transplanting "
            "to support emergence and root establishment without waterlogging."
        ),
        "fertilizer_focus": (
            "Basal application: incorporate well-decomposed farmyard manure (FYM) or "
            "compost and phosphorus-rich starter nutrients into the root zone before planting."
        ),
    },
    "vegetative": {
        "label": "Vegetative Growth",
        "irrigation_rule": (
            "Maintain steady root-zone moisture at regular intervals as canopy leaf area "
            "and root mass expand rapidly."
        ),
        "fertilizer_focus": (
            "Top-dressing focus: split nitrogen application alongside balanced potassium "
            "and foliar micronutrients if deficiency symptoms appear."
        ),
    },
    "flowering": {
        "label": "Flowering & Fruit / Grain Set",
        "irrigation_rule": (
            "Critical moisture stage: avoid drought stress during flowering, pollination, "
            "and fruit/pod/grain filling; keep irrigation timely and consistent."
        ),
        "fertilizer_focus": (
            "Support bloom and fruit/grain set with potassium-balanced top-dressing and "
            "secondary nutrients (calcium/magnesium/boron as needed); avoid excess nitrogen."
        ),
    },
    "maturity": {
        "label": "Maturity & Pre-Harvest",
        "irrigation_rule": (
            "Gradually reduce irrigation frequency before harvest to improve crop quality, "
            "prevent lodging/cracking, and ease field harvesting."
        ),
        "fertilizer_focus": (
            "Stop heavy nitrogen fertilizers; focus on crop hygiene, maturity monitoring, "
            "and post-harvest residue planning."
        ),
    },
}

SOIL_RULES: dict[str, dict[str, str]] = {
    "loam": {
        "label": "Loamy Soil",
        "irrigation_adjustment": "Balanced water retention and drainage; follow standard crop irrigation intervals.",
        "fertilizer_adjustment": "Good nutrient holding capacity; split nitrogen into 2–3 doses for efficient uptake.",
    },
    "sandy": {
        "label": "Sandy / Light Soil",
        "irrigation_adjustment": "Low water-holding capacity; irrigate more frequently with smaller volumes (drip or light furrows).",
        "fertilizer_adjustment": "Higher leaching risk; split nitrogen and potassium into smaller, more frequent applications and add organic compost.",
    },
    "clay": {
        "label": "Clay / Heavy Soil",
        "irrigation_adjustment": "High water retention and slower drainage; extend intervals between irrigations and ensure surface drainage channels.",
        "fertilizer_adjustment": "Apply nutrients into moist soil prior to light irrigation and avoid waterlogged root conditions.",
    },
}

MOISTURE_RULES: dict[str, dict[str, str]] = {
    "normal": {
        "label": "Normal Weather",
        "climate_adjustment": "Maintain baseline schedule and check top 5–8 cm soil moisture before irrigating.",
    },
    "dry_hot": {
        "label": "Dry / Hot Weather",
        "climate_adjustment": "Higher evapotranspiration; irrigate early morning or late evening and apply organic mulch to conserve moisture.",
    },
    "humid_rainy": {
        "label": "Humid / Rainy Weather",
        "climate_adjustment": "Skip or delay scheduled irrigation after rainfall and inspect field drainage to reduce fungal root/leaf stress.",
    },
}

CROP_ADVISORY_RULES: dict[str, dict[str, Any]] = {
    "maize": {
        "soil_preference": "Well-drained fertile loamy or silty loam soils (neutral pH ~6.0–7.5).",
        "cultivation_steps": [
            "Plough and harrow field to a fine tilth and prepare ridges/furrows or raised beds for drainage.",
            "Treat healthy certified seeds and sow at ~4–5 cm depth with proper row spacing (60 × 20 cm general range).",
            "Keep the field weed-free during the first 30–40 days via shallow inter-cultivation or mulching.",
            "Monitor knee-high, tasseling, and silking stages carefully for moisture and stem/leaf pests.",
            "Harvest when husks turn dry and kernels reach physiological maturity (black layer at base).",
        ],
        "crop_irrigation": {
            "germination": "Light pre-sowing or post-sowing irrigation; avoid standing water around emerging seedlings.",
            "vegetative": "Irrigate every 8–12 days depending on rainfall, especially during rapid knee-high stem elongation.",
            "flowering": "Prioritize irrigation at tasseling, silking, and cob filling—moisture stress here sharply lowers grain set.",
            "maturity": "Taper off irrigation once kernels dent and glaze; stop 10–14 days before harvest.",
        },
        "general_fertilizer": (
            "General guideline: apply organic compost/FYM plus basal phosphorus and potassium at sowing, "
            "and split nitrogen across sowing, knee-high (~30 days), and pre-tasseling (~45–50 days) stages."
        ),
    },
    "tomato": {
        "soil_preference": "Well-drained sandy loam to rich loam (pH ~6.0–7.0) with good organic matter.",
        "cultivation_steps": [
            "Raise healthy nursery seedlings for 25–30 days on raised, solarized seedbeds.",
            "Prepare main field beds/ridges, incorporate well-rotted compost, and transplant hardy seedlings in the evening.",
            "Provide staking or trellising for indeterminate cultivars to keep foliage and fruit off wet soil.",
            "Perform light weeding, mulching, and regular pruning of lower suckers for airflow.",
            "Harvest fruits at mature-green or breaker/red-ripe stage depending on local market distance.",
        ],
        "crop_irrigation": {
            "germination": "Irrigate immediately after transplanting, then give light water every 3–4 days until seedlings establish.",
            "vegetative": "Maintain even moisture every 5–7 days; drip irrigation helps keep foliage dry.",
            "flowering": "Keep moisture uniform during flowering and fruit sizing to reduce blossom-end rot and flower drop.",
            "maturity": "Avoid sudden heavy watering during ripening to prevent fruit cracking; reduce volume slightly between pickings.",
        },
        "general_fertilizer": (
            "General guideline: apply compost/FYM and basal NPK before transplanting, then top-dress nitrogen "
            "during vegetative growth and emphasize potassium and calcium support during flowering and fruiting."
        ),
    },
    "potato": {
        "soil_preference": "Loose, friable, well-drained sandy loam or loam (pH ~5.5–6.5) free of waterlogging.",
        "cultivation_steps": [
            "Prepare deep, loose soil tilth and form ridges/furrows to allow unrestricted tuber expansion.",
            "Select disease-free, sprouted seed tubers of uniform size and plant at ~5–8 cm depth.",
            "Perform earthing-up (hilling soil around stems) at ~25–30 days to cover developing stolons and prevent tuber greening.",
            "Control weeds early before canopy closure and monitor foliage for blight during cool, humid weather.",
            "De-haulm (cut tops) 7–10 days before digging once skin sets, then harvest in dry weather.",
        ],
        "crop_irrigation": {
            "germination": "Ensure moist soil at planting; give light irrigation if dry so sprouts emerge evenly without rotting seed tubers.",
            "vegetative": "Irrigate lightly every 7–10 days during stolon initiation and early leaf canopy growth.",
            "flowering": "Maintain consistent moisture during tuber initiation and bulking (flowering stage) for uniform tuber size.",
            "maturity": "Stop irrigation 10–15 days prior to harvest so tuber skins firm up and storage quality improves.",
        },
        "general_fertilizer": (
            "General guideline: incorporate well-decomposed organic manure with basal phosphorus and potassium at planting; "
            "split nitrogen between planting and earthing-up (~25–30 days) while avoiding excess late nitrogen."
        ),
    },
    "pepper": {
        "soil_preference": "Fertile, well-drained loamy soil rich in organic matter (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Grow seedlings in protected nursery trays or raised beds for 30–35 days before field transplanting.",
            "Prepare raised beds with organic compost and mulch to stabilize soil moisture and suppress weeds.",
            "Transplant seedlings during cool afternoon hours and give light immediate irrigation.",
            "Support plants with stakes if fruit load is heavy and prune weak lower shoots for air circulation.",
            "Harvest firm, full-sized fruits regularly using clean shears to encourage continuous flowering.",
        ],
        "crop_irrigation": {
            "germination": "Water lightly right after transplanting and keep top root zone moist for the first 10 days.",
            "vegetative": "Irrigate every 5–7 days (or short frequent drip cycles) without saturating roots.",
            "flowering": "Avoid dry spells during bud formation and fruit set, as moisture swings cause flower drop.",
            "maturity": "Provide moderate steady moisture between harvests without waterlogging.",
        },
        "general_fertilizer": (
            "General guideline: apply compost/FYM plus basal NPK prior to transplanting, then supplement with "
            "balanced nitrogen in vegetative growth and potassium/calcium support during flowering and picking cycles."
        ),
    },
    "grape": {
        "soil_preference": "Well-drained deep loamy to sandy-loam soil (pH ~6.5–7.5) with low salinity.",
        "cultivation_steps": [
            "Train vines onto a sturdy trellis/bower system and schedule seasonal foundation (April) and fruit (October) pruning.",
            "Clear pruned canes/debris from the vineyard floor and apply organic manure along vine trenches.",
            "Manage canopy shoots, tendril removal, and cluster thinning to balance sunlight exposure and airflow.",
            "Monitor bunches closely for powdery/downy mildew during humid mornings and dew.",
            "Harvest mature clusters based on berry TSS/sugar sweetness and uniform color.",
        ],
        "crop_irrigation": {
            "germination": "After pruning/budbreak, apply initial irrigation to activate uniform budburst and new root activity.",
            "vegetative": "Irrigate steadily via drip or basin during shoot elongation and pre-bloom canopy growth.",
            "flowering": "Reduce heavy watering briefly during active bloom, then supply regular moisture through berry set and veraison.",
            "maturity": "Withhold or sharply reduce irrigation 10–15 days before harvest to concentrate berry sweetness and prevent splitting.",
        },
        "general_fertilizer": (
            "General guideline: apply compost/FYM and phosphorus after pruning, moderate nitrogen during early shoot growth, "
            "and potassium + magnesium/boron support through berry development while curbing nitrogen before ripening."
        ),
    },
    "rice": {
        "soil_preference": "Clayey loam to alluvial soils with good water-holding capacity (pH ~5.5–7.0).",
        "cultivation_steps": [
            "Prepare nursery beds or main field bunds and level the field carefully for uniform water depth.",
            "Transplant 21–25 day old seedlings (or direct-seed sprouted grain) at recommended hill spacing.",
            "Maintain shallow water depth during tillering and remove weeds in the first 3–4 weeks.",
            "Monitor leaves and panicles during tillering and booting stages for blast, blight, or stem borers.",
            "Harvest when ~80–85% of grains in panicles turn golden straw-colored.",
        ],
        "crop_irrigation": {
            "germination": "Keep nursery/seedbed moist without submerging young seedlings.",
            "vegetative": "Maintain shallow 2–5 cm standing water or alternate wetting-and-drying (AWD) to encourage tillering.",
            "flowering": "Maintain continuous shallow moisture during panicle initiation, booting, and heading.",
            "maturity": "Drain field 10–15 days before harvest for uniform ripening and firm soil for harvesting.",
        },
        "general_fertilizer": (
            "General guideline: incorporate organic matter/green manure and basal P & K at puddling, and apply nitrogen "
            "in 3 splits (basal, active tillering, and panicle initiation)."
        ),
    },
    "wheat": {
        "soil_preference": "Well-drained loamy to clay-loam soils (pH ~6.0–7.5).",
        "cultivation_steps": [
            "Prepare fine seedbed after previous crop harvest and level field for uniform border/furrow irrigation.",
            "Sow certified treated seed in rows (~20–22 cm apart, 4–5 cm depth) during the cool Rabi window.",
            "Check Crown Root Initiation (CRI, ~20–25 days after sowing) and control early broadleaf/grass weeds.",
            "Scout foliage during tillering and heading for rusts or aphids.",
            "Harvest when grain becomes hard and straw turns golden yellow.",
        ],
        "crop_irrigation": {
            "germination": "Ensure pre-sowing moisture for uniform germination; avoid crusting over seedlings.",
            "vegetative": "Crown Root Initiation (~21 days) and late tillering are key irrigation checkpoints.",
            "flowering": "Irrigate at booting/flowering and milk-dough grain filling stages to maximize grain weight.",
            "maturity": "Stop irrigation once grain reaches hard-dough/physiological maturity.",
        },
        "general_fertilizer": (
            "General guideline: apply basal phosphorus, potassium, and half the nitrogen at sowing, "
            "followed by the remaining nitrogen top-dressing after the CRI irrigation."
        ),
    },
    "sugarcane": {
        "soil_preference": "Deep, well-drained loamy soil rich in organic matter (pH ~6.5–7.5).",
        "cultivation_steps": [
            "Deep-plough soil and open ridges/furrows (~75–90 cm spacing) with basal organic compost.",
            "Select healthy 2–3 budded setts, treat buds cleanly, and plant end-to-end in furrows.",
            "Perform weeding, trash mulching, and earthing-up at tillering to support stalk anchorage.",
            "Detrash dry lower leaves and prop tall canes if needed to prevent wind lodging.",
            "Harvest at peak stalk sucrose maturity (~10–18 months depending on variety/season).",
        ],
        "crop_irrigation": {
            "germination": "Provide light frequent irrigation every 5–7 days during the first 30–35 days for sett sprouting.",
            "vegetative": "Irrigate every 7–10 days during active tillering and grand stalk growth phase.",
            "flowering": "Maintain consistent moisture during cane elongation; avoid waterlogging in furrows.",
            "maturity": "Gradually withhold irrigation 25–30 days prior to harvest to improve sugar accumulation.",
        },
        "general_fertilizer": (
            "General guideline: incorporate abundant compost/press-mud and basal phosphorus at planting, "
            "then split nitrogen and potassium across tillering and grand-growth earthing-up operations."
        ),
    },
    "cotton": {
        "soil_preference": "Deep black cotton soil (vertisols) or well-drained alluvial loam (pH ~6.0–8.0).",
        "cultivation_steps": [
            "Deep-plough before monsoon and prepare ridges/furrows with proper drainage outlets.",
            "Sow treated seeds at recommended row spacing and thin weak seedlings after emergence.",
            "Keep rows weed-free for the first 45–60 days and monitor sucking pests early.",
            "Inspect squares and bolls regularly during flowering and boll formation.",
            "Pick dry, fully burst bolls cleanly in multiple rounds without moisture contamination.",
        ],
        "crop_irrigation": {
            "germination": "Ensure adequate soil moisture for emergence without standing water around seedlings.",
            "vegetative": "Irrigate only when soil dries past ~50% moisture depletion to encourage deep taproot growth.",
            "flowering": "Critical stage: maintain regular moisture during square formation, flowering, and boll development.",
            "maturity": "Stop irrigation once bolls begin opening (~1/3 open) to support clean boll bursting.",
        },
        "general_fertilizer": (
            "General guideline: apply FYM/compost and basal NPK at sowing, split nitrogen during square formation "
            "and flowering, and include potassium + magnesium/boron support for boll retention."
        ),
    },
    "jute": {
        "soil_preference": "Fertile alluvial sandy loam to clay loam with warm humid climate (pH ~6.0–7.5).",
        "cultivation_steps": [
            "Prepare fine, weed-free seedbed prior to pre-monsoon showers.",
            "Sow quality seeds in lines (~25–30 cm rows) and thin crowded seedlings at 15–20 days.",
            "Weed thoroughly at 20 and 35 days after sowing for uniform tall stem growth.",
            "Monitor stem and leaves during humid spells for stem rot or caterpillars.",
            "Harvest at small-pod stage (~120–150 days) for optimal fiber yield and softness before retting.",
        ],
        "crop_irrigation": {
            "germination": "Provide light pre-sowing or post-sowing moisture if pre-monsoon rains are delayed.",
            "vegetative": "Irrigate lightly during dry spells in active stem elongation; ensure rainwater drains away quickly.",
            "flowering": "Maintain moderate soil moisture without prolonged water stagnation.",
            "maturity": "No irrigation needed near harvest; ensure clean water access for post-harvest retting.",
        },
        "general_fertilizer": (
            "General guideline: incorporate compost/FYM and basal P & K at sowing, with split nitrogen top-dressing "
            "around 25–35 days after weeding."
        ),
    },
}


def _load_crop_knowledge() -> dict[str, dict[str, str]]:
    if not KNOWLEDGE_PATH.is_file():
        return {}
    try:
        data = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def build_rule_based_advisory(
    crop: str,
    growth_stage: str = "vegetative",
    soil_type: str = "loam",
    moisture_condition: str = "normal",
) -> dict[str, Any]:
    """Generate transparent, deterministic rule-based cultivation, irrigation & fertilizer advice."""
    knowledge = _load_crop_knowledge()
    crop_key = crop.strip().lower()
    stage_key = growth_stage.strip().lower()
    soil_key = soil_type.strip().lower()
    moisture_key = moisture_condition.strip().lower()

    if crop_key not in CROP_ADVISORY_RULES:
        raise ValueError(f"Unsupported crop '{crop}'.")
    if stage_key not in GROWTH_STAGES:
        raise ValueError(f"Unsupported growth stage '{growth_stage}'.")
    if soil_key not in SOIL_RULES:
        raise ValueError(f"Unsupported soil type '{soil_type}'.")
    if moisture_key not in MOISTURE_RULES:
        raise ValueError(f"Unsupported moisture condition '{moisture_condition}'.")

    crop_meta = knowledge.get(crop_key, {})
    crop_rules = CROP_ADVISORY_RULES[crop_key]
    stage_rule = GROWTH_STAGES[stage_key]
    soil_rule = SOIL_RULES[soil_key]
    moisture_rule = MOISTURE_RULES[moisture_key]

    display_name = crop_meta.get("display_name", crop_key.title())

    return {
        "status": "ok",
        "recommendation_type": "rule_based",
        "is_ai_prediction": False,
        "disclaimer": (
            "Rule-based general agronomic guidance derived from crop, growth stage, "
            "soil type, and weather rules — not an AI prediction or soil-lab prescription."
        ),
        "inputs": {
            "crop": crop_key,
            "growth_stage": stage_key,
            "soil_type": soil_key,
            "moisture_condition": moisture_key,
        },
        "crop_overview": {
            "crop_id": crop_key,
            "display_name": display_name,
            "crop_information": crop_meta.get("crop_information", ""),
            "suitable_season": crop_meta.get("cultivation_season", "Regional seasonal window"),
            "growth_duration": crop_meta.get("growth_duration", "Varies by cultivar"),
            "harvesting_period": crop_meta.get("harvesting_period", "At crop maturity"),
            "soil_preference": crop_rules["soil_preference"],
        },
        "cultivation_steps": crop_rules["cultivation_steps"],
        "irrigation_guidance": {
            "stage_label": stage_rule["label"],
            "crop_stage_guidance": crop_rules["crop_irrigation"][stage_key],
            "general_stage_rule": stage_rule["irrigation_rule"],
            "soil_adjustment": soil_rule["irrigation_adjustment"],
            "climate_adjustment": moisture_rule["climate_adjustment"],
        },
        "fertilizer_guidance": {
            "stage_label": stage_rule["label"],
            "stage_focus": stage_rule["fertilizer_focus"],
            "general_crop_guideline": crop_rules["general_fertilizer"],
            "soil_adjustment": soil_rule["fertilizer_adjustment"],
            "precaution": (
                "Always adapt nutrient doses to a local soil-test report or state "
                "agriculture extension recommendation before field application."
            ),
        },
        "applied_rules": [
            f"Crop rule: {display_name}",
            f"Growth stage rule: {stage_rule['label']}",
            f"Soil drainage/retention rule: {soil_rule['label']}",
            f"Weather/moisture rule: {moisture_rule['label']}",
        ],
    }


@advisory_bp.get("/api/advisory/options")
def advisory_options():
    """Return available crops, growth stages, soil types, and moisture conditions."""
    knowledge = _load_crop_knowledge()
    mvp_priority = ["maize", "tomato", "potato", "pepper", "grape"]
    ordered_crops = [c for c in mvp_priority if c in CROP_ADVISORY_RULES] + [
        c for c in CROP_ADVISORY_RULES if c not in mvp_priority
    ]
    return jsonify({
        "recommendation_type": "rule_based",
        "is_ai_prediction": False,
        "crops": [
            {
                "id": crop_id,
                "label": knowledge.get(crop_id, {}).get("display_name", crop_id.title()),
                "in_trained_model": crop_id in mvp_priority,
            }
            for crop_id in ordered_crops
        ],
        "growth_stages": [{"id": k, "label": v["label"]} for k, v in GROWTH_STAGES.items()],
        "soil_types": [{"id": k, "label": v["label"]} for k, v in SOIL_RULES.items()],
        "moisture_conditions": [{"id": k, "label": v["label"]} for k, v in MOISTURE_RULES.items()],
    })


@advisory_bp.route("/api/advisory", methods=["GET", "POST"])
def get_advisory():
    """Return rule-based cultivation, irrigation, and fertilizer guidance."""
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
    else:
        payload = request.args

    crop = (payload.get("crop") or "").strip()
    if not crop:
        return jsonify({
            "status": "validation_error",
            "error": "Please select a crop to generate rule-based advisory.",
        }), 400

    growth_stage = (payload.get("growth_stage") or "vegetative").strip()
    soil_type = (payload.get("soil_type") or "loam").strip()
    moisture_condition = (payload.get("moisture_condition") or "normal").strip()

    try:
        advisory = build_rule_based_advisory(
            crop=crop,
            growth_stage=growth_stage,
            soil_type=soil_type,
            moisture_condition=moisture_condition,
        )
    except ValueError as exc:
        return jsonify({
            "status": "validation_error",
            "error": str(exc),
        }), 400

    db_saved = False
    if request.method == "POST":
        user_id = (payload.get("user_id") or "").strip() or None
        db_saved = save_advisory_record(advisory=advisory, user_id=user_id)

    return jsonify({**advisory, "db_saved": db_saved})
