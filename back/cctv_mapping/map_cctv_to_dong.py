"""
map_cctv_to_station.py

전국 CCTV 좌표를 행정동 및 경찰서에 매핑하는 스크립트.
필요 파일:
 - not_mapped.csv (좌표 목록)
 - dong_boundary.geojson (행정동 폴리곤)
 - police_station_multi.csv (경찰서별 관할구역 텍스트)
"""

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point, shape
import fiona
import re
from tqdm import tqdm

# ---------------------------
# 1️⃣ 파일 경로 설정
# ---------------------------
CCTV_PATH = "not_mapped.csv"
DONG_PATH = "dong_boundary.geojson"
POLICE_PATH = "police_station_multi.csv"
OUTPUT_PATH = "cctv_with_dong_and_station.csv"

# ---------------------------
# 2️⃣ CCTV 좌표 데이터 로드
# ---------------------------
print("📍 Loading CCTV coordinates...")
cctv_df = pd.read_csv(CCTV_PATH, header=None)
cctv_df.columns = ["idx", "cctv_id", "location_name", "source", "lon", "lat"]
gdf_cctv = gpd.GeoDataFrame(
    cctv_df,
    geometry=gpd.points_from_xy(cctv_df["lon"], cctv_df["lat"]),
    crs="EPSG:4326"
)

# ---------------------------
# 3️⃣ 행정동 GeoJSON을 스트리밍 방식으로 로드 (대용량 대응)
# ---------------------------
print("🗺️ Loading dong boundary (stream)...")
records = []
with fiona.open(DONG_PATH) as src:
    crs = src.crs
    for feat in tqdm(src, total=len(src)):
        props = feat["properties"]
        geom = shape(feat["geometry"]).simplify(0.0003, preserve_topology=True)  # 약 30m 정밀도
        records.append({
            "ADM_CD": props.get("ADM_CD"),
            "ADM_NM": props.get("ADM_NM"),
            "geometry": geom
        })
dong_gdf = gpd.GeoDataFrame(records, crs=crs)

# ---------------------------
# 4️⃣ CCTV → 행정동 매핑 (Spatial Join)
# ---------------------------
print("📌 Performing spatial join (Point-in-Polygon)...")
joined = gpd.sjoin(gdf_cctv, dong_gdf, how="left", predicate="within")
print(f"✅ {joined['ADM_NM'].notna().sum()} / {len(joined)} CCTV matched with dong polygons")

# ---------------------------
# 5️⃣ 경찰서 관할구역 텍스트 파싱
# ---------------------------
# print("🚓 Parsing police station jurisdiction...")
# police_df = pd.read_csv(POLICE_PATH)

# dong_station_map = {}
# for _, row in police_df.iterrows():
#     station = str(row.get("경찰서명칭") or row.get("police_station") or "").strip()
#     areas_raw = str(row.get("관할구역") or row.get("jurisdiction") or "")
#     # 다양한 구분자 처리
#     areas_raw = areas_raw.replace("·", ",").replace("/", ",").replace(";", ",")
#     areas_raw = areas_raw.replace("(", " ").replace(")", " ")
#     areas = [a.strip() for a in areas_raw.split(",") if a.strip()]
#     for area in areas:
#         clean = area.replace("일부", "").strip()
#         if clean:
#             dong_station_map[clean] = station

# def find_station(dong_name: str):
#     if pd.isna(dong_name):
#         return None
#     name = str(dong_name)
#     if name in dong_station_map:
#         return dong_station_map[name]
#     for key in dong_station_map:
#         if key and key in name:
#             return dong_station_map[key]
#     return None

# joined["station_name"] = joined["ADM_NM"].apply(find_station)

# ---------------------------
# 6️⃣ 결과 저장
# ---------------------------
result = joined[["cctv_id", "location_name", "lon", "lat", "ADM_CD", "ADM_NM"]].copy()
result.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")

print(f"\n🎉 매핑 완료! 결과 저장됨: {OUTPUT_PATH}")
print(result.head())
