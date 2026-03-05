import pandas as pd, math
from supabase import create_client

supabase = create_client("https://wgfugswcfgvyqrvtwxlt.supabase.co", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6IndnZnVnc3djZmd2eXFydnR3eGx0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzI2NzQ3OTIsImV4cCI6MjA4ODI1MDc5Mn0.DrJaXrghkS0PfXeogy9O6lOES7993OFci9JWkKE96wU")
df = pd.read_excel("airbnb_data_limpio.xlsx")

# Booleanos
for col in ["cleaning_fee","host_has_profile_pic","host_identity_verified","instant_bookable",
            "has_profile_pic","is_verified","instant_bookable_flag","has_cleaning_fee"]:
    if col in df.columns:
        df[col] = df[col].map({"VERDADERO": True, "FALSO": False}).fillna(False).astype(bool)

# Tipos
for col in ["id","accommodates","number_of_reviews","bedrooms","beds","amenities_count"]:
    if col in df.columns: df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
for col in ["bathrooms","review_scores_rating","latitude","longitude","price_per_person"]:
    if col in df.columns: df[col] = pd.to_numeric(df[col].astype(str).str.replace(",","."), errors="coerce").fillna(0)
for col in ["first_review","last_review","host_since"]:
    if col in df.columns: df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")

# NaN/inf → None
clean = lambda v: None if isinstance(v, float) and not math.isfinite(v) else v
datos = [{k: clean(v) for k, v in r.items()} for r in df.to_dict(orient="records")]

for i in range(0, len(datos), 100):
    supabase.table("heaters").insert(datos[i:i+100]).execute()
    print(f"→ {min(i+100, len(datos))}/{len(datos)}", end="\r")

print(f"\n✅ {len(datos)} filas subidas.")