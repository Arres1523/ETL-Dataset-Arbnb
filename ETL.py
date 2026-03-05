import pandas as pd
import numpy as np
import csv
import io

csv_path = "test.csv"
output_path = "airbnb_data_limpio.xlsx"

HEADER = [
    "id","property_type","room_type","amenities","accommodates","bathrooms",
    "bed_type","cancellation_policy","cleaning_fee","city","description",
    "first_review","host_has_profile_pic","host_identity_verified",
    "host_response_rate","host_since","instant_bookable","last_review",
    "latitude","longitude","name","neighbourhood","number_of_reviews",
    "review_scores_rating","thumbnail_url","zipcode","bedrooms","beds"
]
N_COLS = len(HEADER)  # 28

# =========================
# LEER: separador real es \n
# Limpiar tabs de padding al final de cada línea
# =========================
with open(csv_path, encoding="utf-8", errors="replace") as f:
    raw_lines = f.readlines()

# Quitar header y limpiar tabs/espacios de padding al final
data_lines = []
for line in raw_lines[1:]:              # skip header
    clean = line.rstrip("\n").rstrip("\t").rstrip()
    if clean:
        data_lines.append(clean)

print(f"Líneas de datos: {len(data_lines)}")

# =========================
# PARSEAR cada línea como CSV
# =========================
parsed = []
skipped = 0

for i, line in enumerate(data_lines):
    try:
        rows = list(csv.reader(io.StringIO(line)))
        if not rows:
            skipped += 1
            continue
        row = rows[0]

        if len(row) == N_COLS:
            parsed.append(row)
        elif len(row) > N_COLS:
            # Campos extra: colapsar en description (índice 10)
            extra = len(row) - N_COLS
            fixed = row[:10] + [" ".join(row[10:10 + extra + 1])] + row[10 + extra + 1:]
            parsed.append(fixed[:N_COLS])
        else:
            skipped += 1
            if skipped <= 5:
                print(f"  ⚠️  Línea {i+2}: {len(row)} campos — omitida")
    except Exception as e:
        skipped += 1

print(f"✅ {len(parsed)} filas válidas, {skipped} omitidas")

df = pd.DataFrame(parsed, columns=HEADER)

# =========================
# NORMALIZAR COLUMNAS
# =========================
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# =========================
# NUMÉRICOS
# =========================
num_cols = ["bathrooms","bedrooms","beds","accommodates",
            "number_of_reviews","review_scores_rating","cleaning_fee",
            "latitude","longitude"]
for col in num_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# =========================
# FECHAS
# =========================
for col in ["first_review","last_review","host_since"]:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], format="%Y-%m-%d", errors="coerce")

# =========================
# TEXTO
# =========================
text_cols = ["description","name","city","neighbourhood","zipcode",
             "property_type","room_type","bed_type","cancellation_policy",
             "amenities","host_has_profile_pic","host_identity_verified",
             "instant_bookable","host_response_rate","thumbnail_url"]
for col in text_cols:
    if col in df.columns:
        df[col] = df[col].fillna("").astype(str).str.strip()

# =========================
# AMENITIES
# =========================
def parse_amenities(s):
    if not s or s.lower() in ("nan","none",""):
        return []
    try:
        return [a.strip().strip('"').strip("'")
                for a in s.strip("{}").split(",") if a.strip()]
    except Exception:
        return []

if "amenities" in df.columns:
    df["amenities_list"] = df["amenities"].apply(parse_amenities)
    df["amenities_count"] = df["amenities_list"].apply(len)

# =========================
# COLUMNAS DERIVADAS
# =========================
df["price_per_person"] = np.where(
    df["accommodates"] > 0,
    (df["number_of_reviews"] / df["accommodates"]).round(2), 0)

for flag_col, new_col in [
    ("host_has_profile_pic","has_profile_pic"),
    ("host_identity_verified","is_verified"),
    ("instant_bookable","instant_bookable_flag"),
]:
    if flag_col in df.columns:
        df[new_col] = df[flag_col].str.lower().isin(["t","true"])

if "cleaning_fee" in df.columns:
    df["has_cleaning_fee"] = df["cleaning_fee"] > 0

print("Transformación completada ✅")

# =========================
# EXPORTAR
# =========================
df_export = df.drop(columns=[c for c in ["amenities_list"] if c in df.columns])
df_export.to_excel(output_path, index=False)
print(f"Archivo guardado: {output_path}")
print(f"Shape final: {df_export.shape}")