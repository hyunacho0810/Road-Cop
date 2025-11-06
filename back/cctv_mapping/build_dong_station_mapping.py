#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_dong_station_mapping.py

1) PDF(경찰서 명칭·위치·관할구역)에서 표를 Robust하게 추출
2) 한글 단어 분절/개행/다중행 병합 복원
3) 관할구역을 행정동(및 도로/기타) 토큰으로 정규화
4) (옵션) dong_boundary.geojson으로 유효 행정동 검증
5) 최종 CSV 3종 생성:
   - police_station_clean.csv
   - dong_to_station.csv
   - unresolved_tokens.csv

사용법:
  python build_dong_station_mapping.py \
    --pdf "별표_2_...경찰청과_그_소속기관_직제_시행규칙).pdf" \
    --dong-geo dong_boundary.geojson   # (옵션)
"""

import os
import re
import sys
import json
import argparse
import warnings
import pandas as pd
import regex as rx
from tqdm import tqdm

# tabula(py) / pdfplumber는 선택적으로 사용
try:
    import tabula  # requires Java
    HAS_TABULA = True
except Exception:
    HAS_TABULA = False

try:
    import pdfplumber
    HAS_PLUMBER = True
except Exception:
    HAS_PLUMBER = False

# (옵션) 행정동 검증용
try:
    import geopandas as gpd
    HAS_GPD = True
except Exception:
    HAS_GPD = False


# ---------- 유틸: 한글 단어 내부 공백/개행 복원 ----------
# 한글 범주 사이의 공백 제거: "경 찰 서" -> "경찰서"
_KR_INNER_SPACE = rx.compile(r'(?<=[가-힣])\s+(?=[가-힣])')
# 연속 공백 정리
_MULTI_SPACE = re.compile(r'\s+')

def normalize_korean_text(s: str) -> str:
    if not isinstance(s, str):
        s = "" if pd.isna(s) else str(s)
    s = s.replace('\u00B7', '·')  # 가운데 점 표준화
    s = s.replace('\u200b', '')   # zero-width space 제거
    s = s.replace('\xad', '')     # soft hyphen 제거
    # 줄바꿈을 공백으로 바꾸되, 문장부호 주변 공백 정리
    s = s.replace('\n', ' ').replace('\r', ' ')
    # 한글 문자 사이 공백 제거 (경 찰 서 -> 경찰서, 가 회 동 -> 가회동)
    s = _KR_INNER_SPACE.sub('', s)
    # 불필요한 다중 공백 축약
    s = _MULTI_SPACE.sub(' ', s).strip()
    return s


# ---------- 1단계: PDF → 표 추출 ----------
COL_CANDIDATES = {
    "station": ["경찰서", "경찰서명칭", "명칭", "서 명", "서명"],
    "location": ["위치"],
    "jurisdiction": ["관할구역", "관할 구역", "관할"],
}

def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [normalize_korean_text(str(c)) for c in df.columns]
    colmap = {}
    for std, cands in COL_CANDIDATES.items():
        for c in df.columns:
            for cand in cands:
                if cand in c:
                    colmap[c] = std
                    break
    # 기본 틀 만들기
    out = pd.DataFrame()
    out["station"] = df[[c for c, k in colmap.items() if k == "station"]].bfill(axis=1).iloc[:,0] \
                        if any(k=="station" for k in colmap.values()) else None
    out["location"] = df[[c for c, k in colmap.items() if k == "location"]].bfill(axis=1).iloc[:,0] \
                        if any(k=="location" for k in colmap.values()) else None
    out["jurisdiction"] = df[[c for c, k in colmap.items() if k == "jurisdiction"]].bfill(axis=1).iloc[:,0] \
                        if any(k=="jurisdiction" for k in colmap.values()) else None
    # 남은 칼럼도 혹시 모를 텍스트 합치기
    if "jurisdiction" in out.columns and out["jurisdiction"].isna().all():
        # 다른 텍스트 칼럼 전부 이어붙여서 후보 만들기
        others = [c for c in df.columns if c not in colmap]
        if others:
            out["jurisdiction"] = df[others].astype(str).agg(' '.join, axis=1)
    # 정규화
    for c in ["station","location","jurisdiction"]:
        if c in out.columns:
            out[c] = out[c].map(normalize_korean_text)
    # 완전 빈 줄 제거
    out = out.dropna(how="all")
    # 디듬돌: 헤더 줄(명칭/위치/관할구역만 있는 줄) 제거
    mask_header = out.apply(lambda r: all(str(v) in ("", "None") or any(k in str(v) for k in ["명칭","위치","관할","서 명","서명"]) for v in r), axis=1)
    out = out[~mask_header]
    return out

def extract_with_tabula(pdf_path: str) -> pd.DataFrame:
    # lattice + stream 모두 시도
    dfs = []
    try_modes = [
        dict(pages="all", lattice=True, guess=False),
        dict(pages="all", stream=True, guess=True),
    ]
    for kwargs in try_modes:
        try:
            tdfs = tabula.read_pdf(pdf_path, pandas_options={"dtype": str}, **kwargs)
            for tdf in tdfs:
                if tdf is None or tdf.empty:
                    continue
                dfs.append(standardize_columns(tdf))
        except Exception:
            continue
    if not dfs:
        return pd.DataFrame(columns=["station","location","jurisdiction"])
    cat = pd.concat(dfs, ignore_index=True)
    # 다중행 병합: station/location이 빈 행은 위값으로 채우고, 관할구역은 이어붙이기
    cat["station"] = cat["station"].replace("", pd.NA).ffill()
    cat["location"] = cat["location"].replace("", pd.NA).ffill()
    # 같은 station/location 그룹으로 관할 누적
    cat["key"] = cat["station"] + "||" + cat["location"].fillna("")
    agg = cat.groupby("key", as_index=False).agg({
        "station": "first",
        "location": "first",
        "jurisdiction": lambda s: ' '.join([x for x in s.astype(str) if x and x!="None"]).strip()
    })
    return agg.drop(columns=["key"])


def extract_with_plumber(pdf_path: str) -> pd.DataFrame:
    """
    표 구조가 아니어도 텍스트를 긁어 '경찰서 헤더'→'위치'→'관할' 블록으로 재구성.
    """
    if not HAS_PLUMBER:
        return pd.DataFrame(columns=["station","location","jurisdiction"])

    blocks = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text(x_tolerance=1.5, y_tolerance=2.0) or ""
            text = normalize_korean_text(text)
            if not text:
                continue
            # "경찰서" 헤더를 기준으로 섹션 분리 (예: '서울중부\n경 찰 서' → '서울중부경찰서')
            # 1) '경찰서'가 포함된 구간을 헤더로 간주
            parts = re.split(r'(?:^|\s)([가-힣A-Za-z·\d]+경찰서)(?:\s|$)', text)
            # re.split 결과는 [잡텍스트, 헤더, 본문, 헤더, 본문, ...] 형태
            # 페이지마다 독립적으로 조각을 모은다
            tmp = []
            i = 0
            while i < len(parts):
                chunk = parts[i]
                if i+1 < len(parts) and rx.search(r'경찰서$', parts[i+1] or ''):
                    # parts[i+1] = station
                    station = normalize_korean_text(parts[i+1])
                    body = normalize_korean_text(parts[i+2] if i+2 < len(parts) else "")
                    tmp.append((station, body))
                    i += 3
                else:
                    i += 1
            blocks.extend(tmp)

    # body에서 '위치'와 '관할구역' 키워드 추출
    rows = []
    for station, body in blocks:
        # 위치: '위치' 키워드 다음 ~ '관할' 이전
        loc = ""
        jur = body
        m_loc = re.search(r'위\s*치\s*([^\n]+?)\s+(?:관\s*할|구\s*역|명\s*칭|$)', body)
        if m_loc:
            loc = normalize_korean_text(m_loc.group(1))
            # 관할구역: '관할' 이후 전체
            m_j = re.search(r'(?:관\s*할\s*구\s*역|관\s*할)(.+)$', body)
            jur = normalize_korean_text(m_j.group(1) if m_j else body)
        else:
            # 위치가 표에서 분리 안된 경우: 본문 전체를 관할로 처리
            jur = normalize_korean_text(jur)
        rows.append(dict(station=station, location=loc, jurisdiction=jur))

    df = pd.DataFrame(rows)
    # 병합/중복 정리: 같은 station+location은 관할구역 이어붙이기
    if not df.empty:
        df["station"] = df["station"].map(normalize_korean_text)
        df["location"] = df["location"].map(normalize_korean_text)
        df["jurisdiction"] = df["jurisdiction"].map(normalize_korean_text)
        df["key"] = df["station"] + "||" + df["location"]
        df = df.groupby("key", as_index=False).agg({
            "station": "first",
            "location": "first",
            "jurisdiction": lambda s: ' '.join([x for x in s if x]).strip()
        }).drop(columns=["key"])
    return df


# ---------- 2단계: 관할구역 → 토큰(행정동/도로 등) ----------
SEP_PATTERN = rx.compile(r'[,\u3001/;·]|(?:\s{2,})')  # ,、/;· 또는 큰 공백
PAREN = re.compile(r'[\(\)\[\]]')
PARTIAL = re.compile(r'일부$')
ROAD_KEYWORDS = ('로', '로길', '대로', '길', '거리', '고개', '지하')  # 도로/주소성 키워드

def split_jurisdiction_to_tokens(jur: str):
    jur = normalize_korean_text(jur)
    jur = PAREN.sub(' ', jur)
    # ‘부터/까지’ 같은 구간 표기는 유지하되 토큰은 분리
    raw = [t.strip() for t in SEP_PATTERN.split(jur) if t and t.strip()]
    tokens = []
    for t in raw:
        t = normalize_korean_text(t)
        if not t: 
            continue
        tokens.append(t)
    return tokens

def classify_token(tok: str):
    """
    간단 분류:
      - 동/가/읍/면/리 끝 → dong
      - ROAD_KEYWORDS 포함 → road
      - 숫자/번지 위주 → address
      - 그 외 → misc
    """
    if any(tok.endswith(suf) for suf in ('동','가','읍','면','리')):
        return 'dong'
    if any(k in tok for k in ROAD_KEYWORDS):
        return 'road'
    if re.fullmatch(r'[0-9\-·~\.]+호?|[0-9\-·~\.]+', tok):
        return 'address'
    return 'misc'


# ---------- 3단계: dong_boundary.geojson으로 유효성 검증(옵션) ----------
def load_valid_dongs(dong_geo_path: str):
    if not (dong_geo_path and HAS_GPD and os.path.exists(dong_geo_path)):
        return set()
    try:
        gdf = gpd.read_file(dong_geo_path)
        # 컬럼 후보: ADM_NM / adm_nm / EMD_KOR_NM
        name_col = next((c for c in ["ADM_NM","adm_nm","EMD_KOR_NM","dong_name","name"] if c in gdf.columns), None)
        if not name_col:
            return set()
        names = set(map(normalize_korean_text, gdf[name_col].astype(str).unique()))
        return names
    except Exception:
        return set()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True, help="원본 PDF 파일 경로")
    ap.add_argument("--dong-geo", default="", help="(옵션) 행정동 GeoJSON 경로 (유효성 검증용)")
    args = ap.parse_args()

    pdf_path = args.pdf
    assert os.path.exists(pdf_path), f"PDF not found: {pdf_path}"

    print("== 1) PDF → 표 추출 ==")
    df = pd.DataFrame(columns=["station","location","jurisdiction"])
    if HAS_TABULA:
        try:
            df = extract_with_tabula(pdf_path)
            print(f"tabula: {len(df)} rows")
        except Exception as e:
            print(f"tabula failed: {e}")
    if df.empty and HAS_PLUMBER:
        print("fallback: pdfplumber")
        df = extract_with_plumber(pdf_path)
        print(f"pdfplumber: {len(df)} rows")
    if df.empty:
        print("❌ 표 추출에 실패했습니다. tabula(JRE) 또는 pdfplumber를 설치/확인하세요.")
        sys.exit(1)

    # 후처리: 헤더/잡음 제거, station/loc/jur 모두 정규화
    df["station"] = df["station"].map(normalize_korean_text)
    df["location"] = df["location"].map(normalize_korean_text)
    df["jurisdiction"] = df["jurisdiction"].map(normalize_korean_text)

    # 중복 제거 (station+location 기준)
    df["key"] = df["station"] + "||" + df["location"]
    df = df.groupby("key", as_index=False).agg({
        "station":"first","location":"first",
        "jurisdiction": lambda s: ' '.join([x for x in s if x]).strip()
    }).drop(columns=["key"])

    df.to_csv("police_station_clean.csv", index=False, encoding="utf-8-sig")
    print(f"→ police_station_clean.csv 저장 ({len(df)} rows)")

    print("\n== 2) 관할구역 토큰화 / 매핑 전개 ==")
    rows = []
    for _, r in tqdm(df.iterrows(), total=len(df)):
        st = r["station"]
        loc = r["location"]
        jur = r["jurisdiction"]
        tokens = split_jurisdiction_to_tokens(jur)
        for t in tokens:
            cls = classify_token(t)
            if cls == 'dong':
                rows.append(dict(station=st, location=loc, token=t,
                                 token_type='dong',
                                 partial=1 if PARTIAL.search(t) else 0,
                                 raw=jur))
            else:
                rows.append(dict(station=st, location=loc, token=t,
                                 token_type=cls,
                                 partial=1 if PARTIAL.search(t) else 0,
                                 raw=jur))

    tokdf = pd.DataFrame(rows)
    # ‘... 일부’ 꼬리표 제거(정보는 partial 플래그에 보존)
    tokdf.loc[tokdf["partial"]==1, "token"] = tokdf.loc[tokdf["partial"]==1,"token"].str.replace("일부","", regex=False).str.strip()

    # 행정동/도로/기타로 분기
    dong_map = tokdf[tokdf["token_type"]=="dong"][["token","station","partial"]].drop_duplicates()
    dong_map = dong_map.rename(columns={"token":"dong_name","station":"station_name"})
    # 관용 표기 정리(공백/이상문자)
    dong_map["dong_name"] = dong_map["dong_name"].map(normalize_korean_text)
    dong_map["station_name"] = dong_map["station_name"].map(normalize_korean_text)

    # (옵션) 유효 행정동 검증
    valid_dongs = load_valid_dongs(args.dong_geo)
    if valid_dongs:
        dong_map["is_valid_dong"] = dong_map["dong_name"].apply(lambda x: x in valid_dongs)
    else:
        dong_map["is_valid_dong"] = None  # 검증 생략

    # 도로/주소성 토큰은 참고용으로 남김(법령에 도로 범위 조건 다수 존재)
    roads_misc = tokdf[tokdf["token_type"].isin(["road","address","misc"])][
        ["station","token_type","token","partial","raw"]
    ].drop_duplicates()
    roads_misc = roads_misc.rename(columns={"station":"station_name","token":"text"})

    # 산출물 저장
    dong_map.to_csv("dong_to_station.csv", index=False, encoding="utf-8-sig")
    roads_misc.to_csv("unresolved_tokens.csv", index=False, encoding="utf-8-sig")

    print(f"→ dong_to_station.csv 저장 ({len(dong_map)} rows)")
    print(f"→ unresolved_tokens.csv 저장 ({len(roads_misc)} rows)")
    print("\nDONE.")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    main()
