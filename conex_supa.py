# 📦 pip install pandas openpyxl supabase
import pandas as pd
from supabase import create_client
import math

# 🔑 Credenciales
SUPABASE_URL = "https://wgfugswcfgvyqrvtwxlt.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6IndnZnVnc3djZmd2eXFydnR3eGx0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzI2NzQ3OTIsImV4cCI6MjA4ODI1MDc5Mn0.DrJaXrghkS0PfXeogy9O6lOES7993OFci9JWkKE96wU"

TABLE_NAME   = "heaters"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
df = pd.read_excel("airbnb_data_limpio.xlsx")

# Booleanos
for col in ["cleaning_fee","host_has_profile_pic","host_identity_verified",
            "instant_bookable","has_profile_pic","is_verified",
            "instant_bookable_flag","has_cleaning_fee"]:
    if col in df.columns:
        df[col] = df[col].map({"VERDADERO": True, "FALSO": False}).fillna(False).astype(bool)

# Enteros
for col in ["id","accommodates","number_of_reviews","bedrooms","beds","amenities_count"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

# Decimales
for col in ["bathrooms","review_scores_rating","latitude","longitude","price_per_person"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col].astype(str).str.replace(",","."), errors="coerce").fillna(0)

# Fechas
for col in ["first_review","last_review","host_since"]:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")

# Texto
for col in ["property_type","room_type","amenities","bed_type","cancellation_policy",
            "city","description","host_response_rate","name","neighbourhood",
            "thumbnail_url","zipcode"]:
    if col in df.columns:
        df[col] = df[col].fillna("").astype(str).str.strip()

# FIX: eliminar cualquier nan/inf flotante residual
def clean(v):
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v

datos = [{k: clean(v) for k, v in r.items()} for r in df.to_dict(orient="records")]

for i in range(0, len(datos), 100):
    supabase.table(TABLE_NAME).insert(datos[i:i+100]).execute()
    print(f"  → {min(i+100, len(datos))}/{len(datos)} filas", end="\r")

print(f"\n✅ {len(datos)} filas subidas a '{TABLE_NAME}'.")
