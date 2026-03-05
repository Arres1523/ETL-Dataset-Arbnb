import pandas as pd
import numpy as np

csv_path = "test.csv"
output_path = "airbnb_data_limpioCorto.xlsx"

# Leer y limpiar tabs de padding
with open(csv_path, encoding="utf-8", errors="replace") as f:
    clean = "\n".join(line.rstrip("\t").rstrip() for line in f)

df = pd.read_csv(
    __import__("io").StringIO(clean),
    on_bad_lines="warn",
    low_memory=False,
)
print(f"✅ {df.shape[0]} filas x {df.shape[1]} columnas")

df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Numéricos
for col in ["bathrooms","bedrooms","beds","accommodates","number_of_reviews",
            "review_scores_rating","cleaning_fee","latitude","longitude"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# Fechas
for col in ["first_review","last_review","host_since"]:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], format="%Y-%m-%d", errors="coerce")

# Texto
for col in ["description","name","city","neighbourhood","zipcode","property_type",
            "room_type","bed_type","cancellation_policy","amenities",
            "host_has_profile_pic","host_identity_verified","instant_bookable",
            "host_response_rate","thumbnail_url"]:
    if col in df.columns:
        df[col] = df[col].fillna("").astype(str).str.strip()

# Amenities
if "amenities" in df.columns:
    df["amenities_count"] = df["amenities"].apply(
        lambda s: len([a for a in s.strip("{}").split(",") if a.strip()])
        if s and s.lower() not in ("nan","none","") else 0
    )

# Derivadas
df["price_per_person"] = np.where(
    df["accommodates"] > 0, (df["number_of_reviews"] / df["accommodates"]).round(2), 0)

for src, dst in [("host_has_profile_pic","has_profile_pic"),
                 ("host_identity_verified","is_verified"),
                 ("instant_bookable","instant_bookable_flag")]:
    if src in df.columns:
        df[dst] = df[src].str.lower().isin(["t","true"])

if "cleaning_fee" in df.columns:
    df["has_cleaning_fee"] = df["cleaning_fee"] > 0

df.to_excel(output_path, index=False)
print(f"Guardado: {output_path} — Shape: {df.shape}")