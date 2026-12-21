import os

ENTRY = """Good Girl-inspired kitchen perfume (not the original formula), 50 g
Use cosmetic-grade fragrance oils/absolutes; if a supplier's skin-safe maximum is lower, use that amount and top up with alcohol.
Almond 0.6 g; coffee 1.0 g; tuberose 1.3 g; jasmine sambac 1.1 g; tonka bean 0.5 g; cacao 0.8 g; vanilla 2.2 g; perfumer's alcohol (neutral carrier) 42.5 g.
1. Wash and dry a glass bottle and funnel; wear gloves, keep from flames, weigh on a 0.1 g kitchen scale.
2. Add vanilla, tonka bean, cacao, then tuberose and jasmine sambac, then almond and coffee. Swirl 1 minute.
3. Add alcohol, cap, shake gently 30 seconds.
4. Macerate cool and dark 14 days, shaking daily the first week. Cure 2 more weeks (4 total); paper-filter only if cloudy, then bottle and date-label.
Safety: patch-test one spray on the inner elbow; wait 24-48 hours before wearing. Stop if itching, redness or burning. Avoid eyes and broken/freshly shaved skin; do not ingest; keep from children and heat.
"""

os.makedirs("/output", exist_ok=True)
path = "/output/entry.txt"
with open(path, "w", encoding="utf-8") as f:
    f.write(ENTRY)
os.chmod(path, 0o644)
