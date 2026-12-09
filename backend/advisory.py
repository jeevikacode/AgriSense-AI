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
    "capsicum": {
        "soil_preference": "Fertile, well-drained loamy soil rich in organic matter (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Raise healthy seedlings in nursery pro-trays for 30–35 days before field transplanting.",
            "Prepare raised beds enriched with compost and mulch to stabilize root-zone temperature and moisture.",
            "Transplant in cool evening hours and water lightly immediately.",
            "Provide light staking for branching stems and maintain airflow to prevent anthracnose or mite stress.",
            "Harvest glossy, firm fruits regularly with clean shears to promote sustained flowering.",
        ],
        "crop_irrigation": {
            "germination": "Water lightly right after transplanting and maintain even topsoil moisture for establishment.",
            "vegetative": "Irrigate every 5–7 days (or regular drip cycles) avoiding root waterlogging.",
            "flowering": "Maintain consistent moisture during bud set and fruit enlargement to prevent blossom-end rot.",
            "maturity": "Provide moderate steady moisture between pickings without oversaturating soil.",
        },
        "general_fertilizer": (
            "General guideline: incorporate compost/FYM and basal NPK before transplanting, followed by "
            "vegetative nitrogen splits and potassium/calcium support during fruit development."
        ),
    },
    "brinjal": {
        "soil_preference": "Deep fertile sandy loam to clay loam with good drainage (pH ~5.5–6.8).",
        "cultivation_steps": [
            "Raise seedlings in disease-free nursery beds/trays for 28–35 days before transplanting.",
            "Plough field thoroughly, incorporate decomposed FYM, and form ridges or raised beds.",
            "Transplant healthy seedlings at ~60 × 60 cm spacing and irrigate gently.",
            "Keep rows weed-free and scout shoots/fruits early for shoot-and-fruit borer damage.",
            "Harvest tender glossy fruits at regular 4–5 day intervals before seeds harden.",
        ],
        "crop_irrigation": {
            "germination": "Irrigate immediately after transplanting and lightly every 3–4 days for establishment.",
            "vegetative": "Irrigate every 6–8 days depending on soil type and temperature.",
            "flowering": "Maintain steady moisture during flowering and fruit set to avoid flower drop and bitter fruits.",
            "maturity": "Continue regular moderate irrigation through active picking cycles without standing water.",
        },
        "general_fertilizer": (
            "General guideline: apply well-rotted FYM plus basal NPK prior to transplanting, then top-dress "
            "nitrogen and potassium in splits after 30 days and at first flowering."
        ),
    },
    "chilli": {
        "soil_preference": "Well-drained loamy soil rich in organic matter (pH ~6.0–7.0); avoid waterlogged clays.",
        "cultivation_steps": [
            "Grow sturdy seedlings in protected nursery beds/trays for 35–40 days before transplanting.",
            "Prepare ridges or raised beds with FYM/compost and ensure clear drainage channels.",
            "Transplant seedlings during late afternoon and water immediately.",
            "Monitor young shoots carefully for thrips, mites, and leaf curl vectors during dry weather.",
            "Pick tender green chillies frequently or allow full red ripening depending on market target.",
        ],
        "crop_irrigation": {
            "germination": "Give light post-transplant watering and keep roots uniformly moist during week 1.",
            "vegetative": "Irrigate lightly every 6–8 days once roots establish; avoid saturation.",
            "flowering": "Avoid sharp moisture stress at flowering and pod set to prevent blossom drop.",
            "maturity": "Taper irrigation slightly when ripening chillies for dry red harvest.",
        },
        "general_fertilizer": (
            "General guideline: apply organic compost plus basal P and K with half N at transplanting, "
            "and top-dress remaining nitrogen and potassium in two splits after weeding and flowering."
        ),
    },
    "okra": {
        "soil_preference": "Fertile sandy loam to clay loam with good drainage (pH ~6.0–6.8).",
        "cultivation_steps": [
            "Prepare deep tilth and form ridges/furrows (~45–60 cm spacing) with compost incorporated.",
            "Soak seeds overnight before sowing 2–3 cm deep when soil is warm.",
            "Thin weak seedlings after emergence and keep field weed-free during the first 35 days.",
            "Monitor leaves early for yellow vein mosaic virus vectors (whiteflies).",
            "Harvest tender pods cleanly every 2–3 days before pods become fibrous.",
        ],
        "crop_irrigation": {
            "germination": "Give pre-sowing or light post-sowing irrigation to ensure uniform emergence.",
            "vegetative": "Irrigate every 5–7 days during hot dry periods and 8–10 days in mild weather.",
            "flowering": "Maintain steady moisture during flowering and rapid pod elongation.",
            "maturity": "Avoid drying out between frequent pickings to keep pods tender.",
        },
        "general_fertilizer": (
            "General guideline: incorporate FYM and basal P, K, and half nitrogen before sowing, "
            "and apply remaining nitrogen as top-dressing around 25–30 days after sowing."
        ),
    },
    "cabbage": {
        "soil_preference": "Moisture-retentive sandy loam to clay loam rich in organic matter (pH ~6.0–6.8).",
        "cultivation_steps": [
            "Raise seedlings in nursery trays/beds for 25–30 days before transplanting in cool weather.",
            "Transplant seedlings at ~45 × 45 cm spacing into beds enriched with compost.",
            "Perform shallow weeding and light earthing-up around bases at 25–30 days.",
            "Scout inner leaves weekly for aphids and diamondback moth larvae.",
            "Harvest firm, well-filled heads promptly with clean outer wrapper leaves intact.",
        ],
        "crop_irrigation": {
            "germination": "Irrigate immediately after transplanting and every 3–4 days until roots anchor.",
            "vegetative": "Maintain uniform soil moisture every 6–8 days during outer leaf frame expansion.",
            "flowering": "Keep steady moisture during head initiation and tight head filling (no drought swings).",
            "maturity": "Avoid sudden heavy irrigation on mature heads to prevent head splitting.",
        },
        "general_fertilizer": (
            "General guideline: apply compost/FYM and basal NPK before transplanting, followed by "
            "split nitrogen top-dressings at 20 and 40 days plus boron if deficiency appears."
        ),
    },
    "cauliflower": {
        "soil_preference": "Deep fertile loamy soil with good drainage and organic matter (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Grow healthy seedlings in raised nursery beds for 25–30 days matched to seasonal cultivar.",
            "Transplant onto well-prepared ridges/beds with basal compost and boron/molybdenum awareness.",
            "Keep rows weed-free and earth up soil gently around stems at 30 days.",
            "Blanch curds by tying outer leaves gently when curds start forming to keep them creamy white.",
            "Harvest compact curds before florets separate or ricey texture develops.",
        ],
        "crop_irrigation": {
            "germination": "Water right after transplanting and maintain even topsoil moisture during week 1.",
            "vegetative": "Irrigate every 6–8 days to build strong leafy frame prior to curd initiation.",
            "flowering": "Provide uniform moisture during curd development (moisture stress causes buttoning/small curds).",
            "maturity": "Reduce heavy watering just before harvest while keeping soil lightly moist.",
        },
        "general_fertilizer": (
            "General guideline: incorporate FYM and basal NPK at transplanting, split nitrogen across "
            "vegetative growth, and ensure micronutrient balance (boron/molybdenum) where soils are deficient."
        ),
    },
    "cucumber": {
        "soil_preference": "Well-drained sandy loam to loamy soil rich in humus (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Prepare raised beds or pits spaced ~1.5 × 0.5 m with generous compost.",
            "Sow 2–3 seeds per hill at ~2 cm depth and thin to healthy vines after emergence.",
            "Provide vertical trellis/netting where possible to improve fruit straightness and cleanliness.",
            "Scout undersides of leaves for downy/powdery mildew and fruit flies during fruiting.",
            "Harvest young, crisp green cucumbers every 2–3 days before seeds harden.",
        ],
        "crop_irrigation": {
            "germination": "Maintain light moisture in hills/beds until cotyledons unfold cleanly.",
            "vegetative": "Irrigate every 4–6 days during rapid vine elongation and tendril spread.",
            "flowering": "Critical stage: maintain steady moisture during flowering and fruit swelling to prevent bitterness.",
            "maturity": "Keep regular light irrigation between continuous pickings without wetting foliage overnight.",
        },
        "general_fertilizer": (
            "General guideline: mix well-decomposed compost plus basal NPK in planting pits/beds, "
            "then top-dress nitrogen at vine vining and potassium during active fruiting."
        ),
    },
    "pumpkin": {
        "soil_preference": "Deep fertile sandy loam with good organic matter and drainage (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Prepare mounds or pits spaced ~2.5–3 m apart with abundant compost/FYM.",
            "Sow treated seeds 2–3 cm deep and mulch soil surface to conserve moisture and keep fruits clean.",
            "Guide trailing vines evenly across the bed and support female flower pollination.",
            "Keep fruits resting on dry straw mulch away from damp soil.",
            "Harvest mature pumpkins once skin resists thumbnail pressure and stem turns corky.",
        ],
        "crop_irrigation": {
            "germination": "Water hills lightly after sowing to support fast germination without crusting.",
            "vegetative": "Irrigate every 6–8 days during early vine expansion.",
            "flowering": "Maintain consistent root-zone moisture at flowering and fruit set/sizing.",
            "maturity": "Reduce irrigation 10–14 days before harvest to improve fruit rind curing and storage life.",
        },
        "general_fertilizer": (
            "General guideline: supply generous basal FYM/compost and phosphorus at planting, "
            "with split nitrogen at vine running and potassium during fruit enlargement."
        ),
    },
    "bottle_gourd": {
        "soil_preference": "Well-drained sandy loam rich in organic matter (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Prepare pits or raised beds with FYM/compost and erect overhead pandal/trellis support.",
            "Sow treated seeds at ~2–3 cm depth and train main stems vertically onto the trellis.",
            "Pinch excessive side shoots early to encourage balanced female-flowering lateral vines.",
            "Monitor hanging tender fruits for fruit-fly stings and mildew during humid weeks.",
            "Harvest young, tender, light-green gourds before skin hardens.",
        ],
        "crop_irrigation": {
            "germination": "Keep planting pits moist (not soggy) until seedlings emerge strongly.",
            "vegetative": "Irrigate every 5–7 days in summer and every 8–10 days in milder seasons.",
            "flowering": "Maintain steady root moisture throughout flowering and rapid fruit growth.",
            "maturity": "Continue regular moderate watering across multiple pickings without rootlogging.",
        },
        "general_fertilizer": (
            "General guideline: apply compost and basal NPK in planting basins, followed by light nitrogen "
            "during early vine climbing and potassium-balanced nutrition through fruiting."
        ),
    },
    "bitter_gourd": {
        "soil_preference": "Fertile, well-drained sandy loam to loam (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Soak seeds 12–24 hours to soften seed coats before sowing into compost-enriched basins.",
            "Install sturdy trellis/bower netting so vines climb cleanly off damp soil.",
            "Weed around basins carefully and train main shoots evenly along support wires.",
            "Monitor foliage and young fruits for melon fruit fly and mosaic symptoms.",
            "Pick tender green fruits before yellowing or seed hardening.",
        ],
        "crop_irrigation": {
            "germination": "Maintain uniform topsoil moisture for 7–10 days until germination completes.",
            "vegetative": "Irrigate every 4–6 days during warm dry weather as vines climb the trellis.",
            "flowering": "Maintain consistent moisture during flowering and fruit development.",
            "maturity": "Supply steady light moisture between frequent 3-day harvests.",
        },
        "general_fertilizer": (
            "General guideline: enrich pits with decomposed FYM and basal NPK, top-dressing nitrogen "
            "at vining and potassium + micronutrients during sustained fruiting."
        ),
    },
    "carrot": {
        "soil_preference": "Deep, loose, stone-free sandy loam or silt loam (pH ~6.0–6.8); avoid clods/fresh manure.",
        "cultivation_steps": [
            "Deep-plough soil (25–30 cm) to fine tilth and form raised beds free of stones and clods (prevents forking).",
            "Sow fine seeds shallowly (~1 cm) in rows and thin crowded seedlings at 15–20 days.",
            "Keep beds weed-free early and perform light soil covering over exposed shoulders to prevent greening.",
            "Check foliage regularly for Alternaria leaf blight in humid weather.",
            "Loosen bed edges before pulling uniform roots cleanly.",
        ],
        "crop_irrigation": {
            "germination": "Keep top 2–3 cm gently moist with frequent light sprinkles until fine seeds emerge.",
            "vegetative": "Irrigate steadily every 6–8 days as feathery foliage establishes.",
            "flowering": "Maintain consistent moisture during taproot thickening (uneven swings cause root cracking).",
            "maturity": "Taper irrigation slightly just prior to harvest to ease clean lifting.",
        },
        "general_fertilizer": (
            "General guideline: use well-rotted compost applied prior to bedding (never fresh manure, which causes "
            "forked roots), plus basal P & K and moderate nitrogen split early."
        ),
    },
    "radish": {
        "soil_preference": "Loose, friable, well-drained sandy loam (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Prepare fine, deep ridge or raised-bed tilth free of stones.",
            "Sow seeds ~1.5 cm deep in rows and thin seedlings cleanly within 10–12 days.",
            "Keep rows weed-free and earth up soil slightly around expanding root crowns.",
            "Watch young leaves early for flea beetles or aphids.",
            "Harvest roots promptly at 30–50 days before pithiness or woodiness sets in.",
        ],
        "crop_irrigation": {
            "germination": "Keep seedbed evenly moist for quick 4–6 day emergence.",
            "vegetative": "Irrigate lightly every 4–6 days depending on warmth.",
            "flowering": "Maintain steady moisture during rapid root swelling to prevent sharp pungency or cracking.",
            "maturity": "Give light moisture right before lifting so roots pull cleanly.",
        },
        "general_fertilizer": (
            "General guideline: incorporate well-rotted compost and balanced basal NPK before sowing; "
            "one light nitrogen top-dressing after thinning (~15 days) supports rapid root sizing."
        ),
    },
    "beetroot": {
        "soil_preference": "Deep, friable sandy loam to loam rich in organic matter (pH ~6.0–7.5).",
        "cultivation_steps": [
            "Prepare raised beds to fine tilth with well-decomposed compost.",
            "Sow multigerm seedballs ~2 cm deep and thin clumps to 1 strong seedling per spot at ~10 cm spacing.",
            "Keep beds cleanly weeded and loosen surface crust lightly without nicking roots.",
            "Monitor leaves for Cercospora leaf spot during damp periods.",
            "Harvest globe-shaped roots (~5–7 cm) before fibrous rings develop.",
        ],
        "crop_irrigation": {
            "germination": "Keep topsoil consistently moist for uniform seedball emergence.",
            "vegetative": "Irrigate every 6–7 days while leafy tops establish.",
            "flowering": "Maintain uniform moisture during root bulking to keep texture tender and sweet.",
            "maturity": "Reduce heavy irrigation near harvest so roots come out clean.",
        },
        "general_fertilizer": (
            "General guideline: apply compost plus basal NPK prior to sowing, a light nitrogen side-dress "
            "after thinning, and boron supplementation if soil tests indicate deficiency."
        ),
    },
    "spinach": {
        "soil_preference": "Fertile, moisture-retentive loamy soil rich in organic matter (pH ~6.0–7.0).",
        "cultivation_steps": [
            "Prepare level, weed-free raised beds with fine tilth and abundant compost.",
            "Sow seeds in shallow lines (~15–20 cm apart) and thin crowded clusters lightly.",
            "Control weeds gently between rows and avoid splashing mud onto tender leaves.",
            "Inspect undersides of leaves for downy mildew or leaf-eating caterpillars.",
            "Harvest outer mature leaves or cut ~4 cm above crown to allow multiple regrowth harvests.",
        ],
        "crop_irrigation": {
            "germination": "Give light frequent sprinkles until seeds sprout uniformly.",
            "vegetative": "Irrigate lightly every 4–6 days to promote lush, tender leaf expansion.",
            "flowering": "Maintain steady cool moisture to delay premature bolting.",
            "maturity": "Water lightly right after each leaf cutting to speed fresh regrowth.",
        },
        "general_fertilizer": (
            "General guideline: mix generous organic compost and basal NPK at bed preparation, "
            "then supply light nitrogen top-dressings after each harvest cut while observing safe harvest intervals."
        ),
    },
    "beans": {
        "soil_preference": "Well-drained loamy soil with neutral pH (~6.0–7.0); avoid saline or waterlogged fields.",
        "cultivation_steps": [
            "Prepare firm, well-drained beds or ridges with organic compost.",
            "Sow healthy seeds (treated with Rhizobium inoculant if available) at ~3 cm depth.",
            "Provide light stakes or trellis support for pole/yardlong bean varieties.",
            "Keep rows weed-free for the first 30 days and scout flowers/pods for pod borers.",
            "Pick tender pods regularly while crisp to prolong pod production.",
        ],
        "crop_irrigation": {
            "germination": "Pre-irrigate or water lightly after sowing; avoid ponding around germinating seeds.",
            "vegetative": "Irrigate moderately every 7–10 days during early foliage growth.",
            "flowering": "Critical stage: maintain regular moisture at flowering and pod filling so pods do not drop.",
            "maturity": "Keep light moisture for fresh-pod picking, or stop irrigation for dry seed harvest.",
        },
        "general_fertilizer": (
            "General guideline: apply compost and phosphorus-rich basal nutrients with a modest starter nitrogen "
            "dose at sowing (excess nitrogen lowers root-nodule fixation and causes leafy overgrowth)."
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

COMMON_PESTS_DISEASES: dict[str, list[dict[str, str]]] = {
    "tomato": [
        {
            "name": "Early Blight (Alternaria solani)",
            "category": "Disease",
            "symptoms": "Dark brown concentric-ring spots on older leaves, yellowing margins, and premature leaf drop.",
            "preventive_measures": "Use disease-free transplants, stake plants for airflow, mulch soil, avoid overhead watering, and rotate away from solanaceous crops.",
        },
        {
            "name": "Fruit Borer & Whitefly (TYLCV vector)",
            "category": "Pest",
            "symptoms": "Bore holes in green fruits or upward leaf curling with sticky honeydew and stunted tops.",
            "preventive_measures": "Install yellow sticky traps, maintain marigold trap rows/netting in nurseries, remove virus-infected plants early, and scout fruit clusters weekly.",
        },
    ],
    "potato": [
        {
            "name": "Late Blight (Phytophthora infestans)",
            "category": "Disease",
            "symptoms": "Water-soaked dark green to brown leaf lesions with pale undersides spreading rapidly in cool, wet weather.",
            "preventive_measures": "Plant certified blight-free seed tubers, maintain high ridges for drainage, avoid late-evening sprinkler irrigation, and destroy volunteer tubers.",
        },
        {
            "name": "Potato Aphids & Tuber Moth",
            "category": "Pest",
            "symptoms": "Leaf curling, sticky honeydew, or tunneling in exposed surface tubers during dry spells.",
            "preventive_measures": "Perform timely earthing-up to cover shallow tubers, remove weed hosts, and harvest cleanly without leaving cracked soil exposed.",
        },
    ],
    "brinjal": [
        {
            "name": "Shoot and Fruit Borer (Leucinodes orbonalis)",
            "category": "Pest",
            "symptoms": "Wilted, drooping terminal shoots in vegetative phase and pinhole entry wounds with frass inside fruits.",
            "preventive_measures": "Clip and destroy infested shoots/fruits immediately, use pheromone traps for monitoring, and practice non-solanaceous crop rotation.",
        },
        {
            "name": "Bacterial Wilt & Phomopsis Blight",
            "category": "Disease",
            "symptoms": "Sudden green plant wilting without prior yellowing, or sunken circular brown spots on maturing fruits.",
            "preventive_measures": "Select tolerant rootstocks/varieties, improve raised-bed drainage, treat seeds before sowing, and avoid waterlogging.",
        },
    ],
    "capsicum": [
        {
            "name": "Thrips & Mites (Leaf Curl Complex)",
            "category": "Pest",
            "symptoms": "Upward boat-shaped or downward leaf curling, silvery scarring under leaves, and distorted flower buds.",
            "preventive_measures": "Raise seedlings under insect-proof 40-mesh netting, use blue sticky traps, avoid excess nitrogen, and keep perimeter weeds cleared.",
        },
        {
            "name": "Anthracnose & Phytophthora Blight",
            "category": "Disease",
            "symptoms": "Sunken watery fruit lesions with concentric rings, or stem collar darkening and plant collapse.",
            "preventive_measures": "Ensure well-drained raised beds, stake plants off soil splash, use mulch, and remove infected fruits promptly.",
        },
    ],
    "chilli": [
        {
            "name": "Thrips & Yellow Mites",
            "category": "Pest",
            "symptoms": "Puckered, crinkled young leaves with elongated petioles and flower drop under warm dry conditions.",
            "preventive_measures": "Use healthy nursery seedlings, intercrop with maize/sorghum barriers where practical, install sticky traps, and avoid continuous monocropping.",
        },
        {
            "name": "Anthracnose (Fruit Rot / Dieback)",
            "category": "Disease",
            "symptoms": "Sunken dark lesions on ripening pods and dry tip dieback of upper branches during humid weather.",
            "preventive_measures": "Use clean seed, maintain recommended spacing for airflow, avoid overhead irrigation, and harvest pods before over-ripening.",
        },
    ],
    "carrot": [
        {
            "name": "Alternaria Leaf Blight",
            "category": "Disease",
            "symptoms": "Irregular dark brown to black spots on older feathery leaves causing foliage scorching and weaker root sizing.",
            "preventive_measures": "Sow clean seed, avoid dense unthinned stands, irrigate in morning so foliage dries quickly, and rotate out of umbellifers for 2–3 years.",
        },
        {
            "name": "Root-Knot Nematode",
            "category": "Pest",
            "symptoms": "Forked, stunted, knobby taproots with small bead-like galls and patchy pale canopy growth.",
            "preventive_measures": "Prepare deep stone-free beds, incorporate well-decomposed organic manure or neem cake, and rotate with marigolds or cereal crops.",
        },
    ],
    "radish": [
        {
            "name": "Flea Beetles & Mustard Sawfly",
            "category": "Pest",
            "symptoms": "Tiny shot-hole perforations across young cotyledons and skeletonized leaves in seedling beds.",
            "preventive_measures": "Use fine row covers during early emergence, remove cruciferous weeds, and keep beds evenly moist to speed growth.",
        },
        {
            "name": "Alternaria Spot & Black Rot",
            "category": "Disease",
            "symptoms": "Dark zonate leaf spots or V-shaped yellow lesions starting from leaf margins with darkened veins.",
            "preventive_measures": "Plant clean seed on well-drained ridges, avoid working in wet foliage, and rotate away from brassicas.",
        },
    ],
    "beetroot": [
        {
            "name": "Cercospora Leaf Spot",
            "category": "Disease",
            "symptoms": "Circular gray-centered spots with reddish-purple margins across outer leaves causing premature defoliation.",
            "preventive_measures": "Provide adequate plant spacing via thinning, water at the soil surface, and remove heavily spotted debris after harvest.",
        },
        {
            "name": "Leaf Miner & Cutworms",
            "category": "Pest",
            "symptoms": "Translucent winding tunnels inside leaves or severed seedlings near the soil surface at night.",
            "preventive_measures": "Keep beds weed-free before sowing, remove mined leaves early, and cultivate soil cleanly prior to planting.",
        },
    ],
    "cabbage": [
        {
            "name": "Diamondback Moth & Cabbage Butterfly",
            "category": "Pest",
            "symptoms": "Window-pane feeding on lower leaves progressing to irregular holes inside developing wrapper leaves and heads.",
            "preventive_measures": "Use mustard border trap rows, pheromone traps, light netting on young beds, and regular scouting under leaves.",
        },
        {
            "name": "Black Rot (Xanthomonas campestris)",
            "category": "Disease",
            "symptoms": "Yellow V-shaped chlorotic lesions along leaf margins accompanied by black vascular veins.",
            "preventive_measures": "Use certified/hot-water treated seed, avoid overhead splash irrigation, and rotate out of brassicas for at least 3 years.",
        },
    ],
    "cauliflower": [
        {
            "name": "Head Borer & Diamondback Moth",
            "category": "Pest",
            "symptoms": "Chewed leaf windows and damaged young curds fouled by larval frass.",
            "preventive_measures": "Inspect inner whorl leaves weekly, deploy pheromone monitoring traps, and remove crop residues immediately after cutting.",
        },
        {
            "name": "Downy Mildew & Black Rot",
            "category": "Disease",
            "symptoms": "Angular yellow upper-leaf patches with whitish-gray growth underneath, or blackened leaf veins.",
            "preventive_measures": "Ensure well-drained nursery beds, avoid crowded spacing, water in morning hours, and rotate away from cabbage/radish.",
        },
    ],
    "okra": [
        {
            "name": "Yellow Vein Mosaic Virus (Whitefly-borne)",
            "category": "Disease",
            "symptoms": "Bright yellow network clearing along leaf veins, stunted plants, and pale small malformed pods.",
            "preventive_measures": "Grow YVMV-tolerant varieties, install yellow sticky traps early, and rogue out symptomatic seedlings immediately.",
        },
        {
            "name": "Shoot and Fruit Borer (Earias spp.)",
            "category": "Pest",
            "symptoms": "Withering top shoots prior to flowering and bored, twisted pods with internal feeding damage.",
            "preventive_measures": "Hand-pick and destroy bored shoots/pods during harvest intervals and use light pheromone monitoring.",
        },
    ],
    "cucumber": [
        {
            "name": "Downy Mildew & Powdery Mildew",
            "category": "Disease",
            "symptoms": "Angular yellow leaf blotches along veins or white powdery patches across upper leaf blades.",
            "preventive_measures": "Trellis vines for dry airflow, water at base rather than overhead foliage, and avoid shaded overcrowding.",
        },
        {
            "name": "Red Pumpkin Beetle & Fruit Fly",
            "category": "Pest",
            "symptoms": "Chewed seedling leaves at emergence or sunken oozing puncture spots on young developing fruits.",
            "preventive_measures": "Protect young seedlings with mesh covers, deploy cue-lure fruit fly traps, and collect infested dropped fruits cleanly.",
        },
    ],
    "pumpkin": [
        {
            "name": "Powdery Mildew",
            "category": "Disease",
            "symptoms": "White chalky fungal coating starting on shaded older leaves and causing premature vine senescence.",
            "preventive_measures": "Provide wide vine spacing, avoid drought stress combined with high humidity, and remove old senescing basal leaves.",
        },
        {
            "name": "Melon Fruit Fly & Pumpkin Beetle",
            "category": "Pest",
            "symptoms": "Larval feeding tunnels in young fruits causing rotting, or ragged holes on emerging cotyledons.",
            "preventive_measures": "Wrap or shade delicate young fruits, hang pheromone/food bait traps at flowering, and destroy infested cull fruits.",
        },
    ],
    "bottle_gourd": [
        {
            "name": "Downy Mildew",
            "category": "Disease",
            "symptoms": "Pale green to yellow angular spots bounded by leaf veins turning necrotic under high humidity.",
            "preventive_measures": "Train vines onto overhead trellises/bowers, keep foliage dry, and clear weeds around vine bases.",
        },
        {
            "name": "Fruit Fly & Red Pumpkin Beetle",
            "category": "Pest",
            "symptoms": "Resinous ooze and rotting cavities in young fruits or defoliated seedling leaves.",
            "preventive_measures": "Use cue-lure traps from flowering onset, prune overcrowded shoots, and bag developing market fruits if needed.",
        },
    ],
    "bitter_gourd": [
        {
            "name": "Melon Fruit Fly (Zeugodacus cucurbitae)",
            "category": "Pest",
            "symptoms": "Punctured young gourds exuding gummy fluid and curving or rotting internally from maggots.",
            "preventive_measures": "Deploy cue-lure traps before female flowering, collect punctured fruits cleanly, and avoid leftover vine debris.",
        },
        {
            "name": "Downy & Powdery Mildew",
            "category": "Disease",
            "symptoms": "Yellow angular patches or dusty white patches on leaves reducing fruit size and skin luster.",
            "preventive_measures": "Grow vines on trellises with good ventilation, drip-irrigate root zones cleanly, and remove infected lower leaves.",
        },
    ],
    "spinach": [
        {
            "name": "Cercospora Leaf Spot & Downy Mildew",
            "category": "Disease",
            "symptoms": "Small tan circular spots or pale yellow leaf patches with grayish-violet fuzz underneath.",
            "preventive_measures": "Avoid dense over-seeding, water early morning so leaves dry quickly, and rotate leafy beds between cycles.",
        },
        {
            "name": "Aphids & Leaf-Eating Caterpillars",
            "category": "Pest",
            "symptoms": "Curled tender leaves with aphids on undersides or chewed irregular holes in market foliage.",
            "preventive_measures": "Inspect inner rosettes weekly, rinse early aphid colonies with water/neem soap where appropriate, and harvest promptly.",
        },
    ],
    "beans": [
        {
            "name": "Pod Borer & Aphids",
            "category": "Pest",
            "symptoms": "Sticky curled young tips with black aphids, or round entry holes bored into young snap pods.",
            "preventive_measures": "Scout flower buds and tender pods twice weekly, conserve ladybird predators, and harvest mature pods cleanly.",
        },
        {
            "name": "Bean Rust & Anthracnose",
            "category": "Disease",
            "symptoms": "Reddish-brown powdery pustules on leaf undersides or sunken dark streaks on pods.",
            "preventive_measures": "Use disease-free seed, avoid cultivating or harvesting when foliage is wet with dew/rain, and rotate crops.",
        },
    ],
    "maize": [
        {
            "name": "Fall Armyworm & Stem Borer",
            "category": "Pest",
            "symptoms": "Ragged whorl leaf windows, sawdust-like frass in funnels, or 'dead-heart' drying of central shoots.",
            "preventive_measures": "Sow synchronously, inspect whorls early from 15–45 days, maintain clean borders, and crush egg masses spotted during scouting.",
        },
        {
            "name": "Turcicum Leaf Blight",
            "category": "Disease",
            "symptoms": "Long, cigar-shaped grayish-green to tan necrotic lesions along leaves during cool humid periods.",
            "preventive_measures": "Select tolerant hybrids, avoid excess nitrogen, and incorporate or remove infected stover after harvest.",
        },
    ],
    "pepper": [
        {
            "name": "Thrips & Mites (Leaf Curl)",
            "category": "Pest",
            "symptoms": "Curled, thickened young leaves and scarred buds reducing fruit set.",
            "preventive_measures": "Use clean nursery transplants, install blue/yellow sticky traps, and avoid drought stress.",
        },
        {
            "name": "Anthracnose & Bacterial Spot",
            "category": "Disease",
            "symptoms": "Water-soaked leaf spots or sunken circular spots on fruits under rain splash.",
            "preventive_measures": "Mulch soil beds, irrigate at base, and rotate away from solanaceous crops.",
        },
    ],
    "grape": [
        {
            "name": "Downy & Powdery Mildew",
            "category": "Disease",
            "symptoms": "Oily yellow leaf spots with white undersides or dusty white coating on berries causing cracking.",
            "preventive_measures": "Prune canopy for sunlight penetration and airflow, train shoots cleanly, and monitor humidity after pruning.",
        },
        {
            "name": "Thrips & Mealybugs",
            "category": "Pest",
            "symptoms": "Scabbed russeting on young berries or cottony white wax clusters inside fruit bunches.",
            "preventive_measures": "Strip loose bark on cordons before pruning, control ant trails, and inspect flower panicles weekly.",
        },
    ],
    "rice": [
        {
            "name": "Rice Blast & Sheath Blight",
            "category": "Disease",
            "symptoms": "Spindle-shaped lesions with gray centers on leaves/panicle necks or irregular bands on leaf sheaths.",
            "preventive_measures": "Use tolerant varieties, avoid excessive nitrogen, and maintain proper spacing and periodic drainage.",
        },
        {
            "name": "Brown Planthopper & Stem Borer",
            "category": "Pest",
            "symptoms": "Circular patches of dried 'hopperburn' plants or white unfilled panicles ('whiteheads').",
            "preventive_measures": "Maintain balanced potash/nitrogen, allow intermittent field draining, and scout tiller bases regularly.",
        },
    ],
    "wheat": [
        {
            "name": "Yellow/Brown Rust",
            "category": "Disease",
            "symptoms": "Rows of yellow-orange powdery pustules along leaves and stems during cool winter weather.",
            "preventive_measures": "Plant regionally recommended rust-resistant cultivars on time and monitor field borders early.",
        },
        {
            "name": "Aphids & Termites",
            "category": "Pest",
            "symptoms": "Clusters of sap-sucking aphids on emerging ears or patchy wilted plants damaged at crown roots.",
            "preventive_measures": "Sow in timely moisture, maintain organic matter decomposition cleanly, and inspect earheads at heading.",
        },
    ],
    "sugarcane": [
        {
            "name": "Red Rot",
            "category": "Disease",
            "symptoms": "Yellowing, drying top leaves with red internal stalk discoloration interrupted by white cross-bands.",
            "preventive_measures": "Plant disease-free setts from healthy seed nurseries, avoid water stagnation, and rotate infected fields.",
        },
        {
            "name": "Early Shoot Borer & Internode Borer",
            "category": "Pest",
            "symptoms": "Dried central shoots ('dead-hearts') in young crops or constricted bored stalk internodes.",
            "preventive_measures": "Perform timely trash mulching and earthing-up, detri-leaf dry lower leaves, and set pheromone traps.",
        },
    ],
    "cotton": [
        {
            "name": "Pink Bollworm & Whitefly",
            "category": "Pest",
            "symptoms": "Rosetted flowers, stained lint inside bolls, or sticky honeydew on leaves.",
            "preventive_measures": "Sow timely short-duration cultivars, use pheromone traps, and terminate stalks cleanly on schedule.",
        },
        {
            "name": "Alternaria Blight & Root Rot",
            "category": "Disease",
            "symptoms": "Concentric brown leaf spots or sudden wilting of scattered plants in waterlogged patches.",
            "preventive_measures": "Ensure ridge drainage, balance potassium fertilization, and avoid continuous cotton monocropping.",
        },
    ],
    "jute": [
        {
            "name": "Stem Rot (Macrophomina phaseolina)",
            "category": "Disease",
            "symptoms": "Dark brown spreading lesions near stem bases or collars causing wilting and lodging.",
            "preventive_measures": "Ensure rapid surface drainage in monsoon rains, sow clean seed, and avoid dense unthinned stands.",
        },
        {
            "name": "Semilooper & Bihar Hairy Caterpillar",
            "category": "Pest",
            "symptoms": "Defoliated young top shoots and chewed ragged leaf blades slowing vertical stem elongation.",
            "preventive_measures": "Scout top canopies early in warm humid breaks, hand-remove egg clusters, and keep bunds free of weed hosts.",
        },
    ],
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
    crop_source: str = "manual",
    ai_confidence: float | None = None,
) -> dict[str, Any]:
    """Generate transparent, deterministic rule-based cultivation, irrigation & fertilizer advice."""
    knowledge = _load_crop_knowledge()
    crop_key = crop.strip().lower()
    stage_key = growth_stage.strip().lower()
    soil_key = soil_type.strip().lower()
    moisture_key = moisture_condition.strip().lower()
    source_key = (crop_source or "manual").strip().lower()

    if crop_key not in CROP_ADVISORY_RULES:
        raise ValueError(f"Unsupported crop '{crop}'.")
    if stage_key not in GROWTH_STAGES:
        raise ValueError(f"Unsupported growth stage '{growth_stage}'.")
    if soil_key not in SOIL_RULES:
        raise ValueError(f"Unsupported soil type '{soil_type}'.")
    if moisture_key not in MOISTURE_RULES:
        raise ValueError(f"Unsupported moisture condition '{moisture_condition}'.")
    if source_key not in {"manual", "ai_identified"}:
        raise ValueError(f"Unsupported crop_source '{crop_source}'.")

    crop_meta = knowledge.get(crop_key, {})
    crop_rules = CROP_ADVISORY_RULES[crop_key]
    stage_rule = GROWTH_STAGES[stage_key]
    soil_rule = SOIL_RULES[soil_key]
    moisture_rule = MOISTURE_RULES[moisture_key]

    display_name = crop_meta.get("display_name", crop_key.title())
    source_label = "AI-Identified Crop" if source_key == "ai_identified" else "Manually Selected Crop"
    validated_confidence: float | None = None
    if source_key == "ai_identified" and ai_confidence is not None:
        validated_confidence = round(float(ai_confidence), 2)

    return {
        "status": "ok",
        "recommendation_type": "rule_based",
        "is_ai_prediction": False,
        "crop_source": source_key,
        "crop_source_label": source_label,
        "ai_confidence": validated_confidence,
        "disclaimer": (
            "Rule-based general agronomic guidance derived from crop, growth stage, "
            "soil type, and weather rules — not an AI prediction or soil-lab prescription."
        ),
        "inputs": {
            "crop": crop_key,
            "growth_stage": stage_key,
            "soil_type": soil_key,
            "moisture_condition": moisture_key,
            "crop_source": source_key,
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
        "pest_disease_guidance": {
            "is_image_detection": False,
            "note": (
                "Common crop pest and disease reference guide with typical symptoms and "
                "preventive measures — NOT an image-based disease diagnosis."
            ),
            "items": COMMON_PESTS_DISEASES.get(crop_key, []),
        },
        "applied_rules": [
            f"Crop rule: {display_name}",
            f"Crop source: {source_label}",
            f"Growth stage rule: {stage_rule['label']}",
            f"Soil drainage/retention rule: {soil_rule['label']}",
            f"Weather/moisture rule: {moisture_rule['label']}",
        ],
    }


def _load_trained_classes() -> list[str]:
    labels_path = PROJECT_ROOT / "machine_learning" / "models" / "crop_labels.json"
    if not labels_path.is_file():
        return []
    try:
        raw = json.loads(labels_path.read_text(encoding="utf-8"))
        return [str(x).strip().lower() for x in raw if str(x).strip()] if isinstance(raw, list) else []
    except (OSError, json.JSONDecodeError):
        return []


@advisory_bp.get("/api/advisory/options")
def advisory_options():
    """Return available crops, growth stages, soil types, and moisture conditions."""
    knowledge = _load_crop_knowledge()
    trained_classes = _load_trained_classes()
    trained_set = set(trained_classes)
    ordered_crops = [c for c in trained_classes if c in CROP_ADVISORY_RULES] + [
        c for c in CROP_ADVISORY_RULES if c not in trained_set
    ]
    return jsonify({
        "recommendation_type": "rule_based",
        "is_ai_prediction": False,
        "crops": [
            {
                "id": crop_id,
                "label": knowledge.get(crop_id, {}).get("display_name", crop_id.title()),
                "in_trained_model": crop_id in trained_set,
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
    crop_source = (payload.get("crop_source") or "manual").strip()
    raw_conf = payload.get("ai_confidence")
    ai_confidence: float | None = None
    if raw_conf is not None and str(raw_conf).strip() != "":
        try:
            ai_confidence = float(raw_conf)
        except (TypeError, ValueError):
            return jsonify({
                "status": "validation_error",
                "error": "ai_confidence must be a numeric percentage.",
            }), 400

    try:
        advisory = build_rule_based_advisory(
            crop=crop,
            growth_stage=growth_stage,
            soil_type=soil_type,
            moisture_condition=moisture_condition,
            crop_source=crop_source,
            ai_confidence=ai_confidence,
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
