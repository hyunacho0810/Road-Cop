# 🚨 위반 판단 로직 상세 가이드

## 📋 위반 타입 요약

| Type | 위반명 | 감지 위치 | 핸들러 |
|------|--------|-----------|--------|
| Type 1 | 실선구간 차선변경 | 일반도로 | NormalRoadHandler |
| Type 2 | 동시 차로변경 | 일반도로 | NormalRoadHandler |
| Type 3 | 차선 물기 | 일반도로 | NormalRoadHandler |
| Type 4 | 2개 차로 연속변경 | 일반도로 | NormalRoadHandler |
| Type 5 | 중앙선 침범 | 일반도로 | NormalRoadHandler |
| Type 6 | 정지선 침범 | 일반도로 | NormalRoadHandler |
| Type 7 | 꼬리물기 | 교차로 | IntersectionHandler |

---

## 🔍 각 위반 타입별 상세 로직

### Type 1: 실선구간 차선변경

**파일**: [pipeline/normal_road_handler.py](pipeline/normal_road_handler.py)

**판단 조건**:
1. 차량이 차선을 변경함 (A 차로 → B 차로)
2. 변경 시 넘은 차선이 **"실선"**임
3. 실선 = `LaneInfo.line_type == "실선"`

**로직**:
```python
# 1. 차량의 현재 위치에서 가장 가까운 차선 찾기
lane_id, distance = _find_closest_lane(vehicle_position, lanes)

# 2. 이전 프레임과 비교하여 차선 변경 감지
if current_lane_id != previous_lane_id:
    # 3. 넘은 차선 확인
    crossed_lane = _get_crossed_lane(previous_lane_id, current_lane_id, lanes)

    # 4. 실선 체크
    if crossed_lane and crossed_lane.line_type == "실선":
        # 위반!
        violation = Type 1
```

**핵심 함수**:
- `_find_closest_lane()`: 차량에서 가장 가까운 차선 찾기
- `_get_crossed_lane()`: A→B 차선 변경 시 넘은 차선 찾기

---

### Type 2: 동시 차로변경

**파일**: [pipeline/normal_road_handler.py](pipeline/normal_road_handler.py)

**판단 조건**:
1. **4초 이내** 2대 이상의 차량이
2. **같은 차선**으로 진입

**로직**:
```python
# 1. 모든 차선 변경 이벤트 기록
lane_change_events = [
    {'track_id': 1, 'time': 10.5, 'to_lane': 2},
    {'track_id': 3, 'time': 11.2, 'to_lane': 2},
    {'track_id': 5, 'time': 13.8, 'to_lane': 2}
]

# 2. 최근 4초 이내 이벤트 필터링
recent_events = [e for e in events if current_time - e['time'] <= 4.0]

# 3. 같은 차선으로 진입한 차량 그룹화
by_lane = group_by(recent_events, 'to_lane')

# 4. 2대 이상 진입한 차선 찾기
for lane_id, events in by_lane.items():
    if len(events) >= 2:
        # 위반!
        violation = Type 2
```

**핵심 변수**:
- `lane_change_events`: 모든 차선 변경 이력 저장
- `simultaneous_window`: 4초

---

### Type 3: 차선 물기

**파일**: [pipeline/normal_road_handler.py](pipeline/normal_road_handler.py)

**판단 조건**:
1. 차량이 차선 위에 위치 (차선과의 거리 < 30px)
2. **3초 이상** 지속

**로직**:
```python
# 1. 차량 위치에서 가장 가까운 차선까지 거리 계산
vehicle_center = compute_bbox_bottom_center(bbox)
lane_id, distance = _find_closest_lane(vehicle_center, lanes)

# 2. 차선 물기 상태 체크
if distance < lane_distance_threshold (30px):
    # 차선 위에 있음
    if state['straddle_start_frame'] is None:
        # 시작
        state['straddle_start_frame'] = current_frame
    else:
        # 지속 시간 계산
        duration = (current_frame - state['straddle_start_frame']) / fps

        if duration >= 3.0:
            # 위반!
            violation = Type 3
else:
    # 차선에서 벗어남
    state['straddle_start_frame'] = None
```

**핵심 파라미터**:
- `lane_distance_threshold`: 30px
- `straddle_time_threshold`: 3초

---

### Type 4: 2개 차로 연속변경

**파일**: [pipeline/normal_road_handler.py](pipeline/normal_road_handler.py)

**판단 조건**:
1. 차량이 **3초 이내**
2. **2번 차선 변경** (A→B→C)

**로직**:
```python
# 차량 상태에 차선 변경 이력 저장
state['lane_change_history'] = [
    {'frame': 100, 'from_lane': 0, 'to_lane': 1},
    {'frame': 130, 'from_lane': 1, 'to_lane': 2}
]

# 차선 변경 감지 시
if lane_changed:
    # 이력 추가
    state['lane_change_history'].append({
        'frame': current_frame,
        'from_lane': prev_lane,
        'to_lane': current_lane
    })

    # 최근 3초 이내 이력만 유지
    recent_history = [
        h for h in state['lane_change_history']
        if (current_frame - h['frame']) / fps <= 3.0
    ]

    # 2번 이상 변경했는지 체크
    if len(recent_history) >= 2:
        # 위반!
        violation = Type 4
```

**핵심 파라미터**:
- `lane_change_window`: 3초

---

### Type 5: 중앙선 침범

**파일**: [pipeline/normal_road_handler.py](pipeline/normal_road_handler.py)

**판단 조건**:
1. 차선이 **노란색**(황색) 이중선
2. 차량이 그 차선을 넘음
3. 차량 bbox의 **1/3 이상**이 침범

**로직**:
```python
# 1. 노란색 차선 찾기
yellow_lanes = [l for l in lanes if l.line_color == "황색"]

# 2. 차량과 노란 차선 overlap 계산
for lane in yellow_lanes:
    # 차선을 bbox로 변환 (폴리라인 → 박스)
    lane_bbox = convert_polyline_to_bbox(lane.points)

    # Overlap 비율 계산 (차량 bbox 기준)
    overlap_ratio = compute_overlap_ratio(vehicle_bbox, lane_bbox)

    # 3. 1/3 (33%) 이상 침범 체크
    if overlap_ratio >= 0.33:
        # 위반!
        violation = Type 5
```

**핵심 조건**:
- `line_color == "황색"` (노란색)
- `overlap_ratio >= 0.33` (1/3 이상)

---

### Type 6: 정지선 침범

**파일**: [pipeline/normal_road_handler.py](pipeline/normal_road_handler.py)

**판단 조건**:
1. 차량이 정지선 bbox와 **overlap ≥ 30%**
2. **매 프레임마다 체크** (중복 위반 가능)

**로직**:
```python
# 정지선과 overlap 체크 (정지 여부 무관)
for track in tracks:
    bbox = track.bbox

    for stopline in stoplines:
        overlap = bbox_overlap_ratio(bbox, stopline_bbox)

        if overlap >= 0.3:  # 30% 이상
            # 위반!
            violation = Type 6
            # 같은 차량이 여러 프레임에서 위반 가능
```

**핵심 파라미터**:
- `stopline_overlap_threshold`: 0.3 (30%) - 코드에서 하드코딩됨

**특징**:
- ⚠️ **중복 위반 허용**: 한 차량이 여러 프레임에서 정지선을 침범하면 매번 위반으로 기록됨
- 정지 여부와 무관하게 정지선을 넘으면 위반

---

### Type 7: 꼬리물기

**파일**: [pipeline/intersection_handler.py](pipeline/intersection_handler.py)

**판단 조건**:
1. **교차로** (횡단보도 4개 이상 클러스터링)
2. 횡단보도 영역 내부에서
3. **5초 이상** 체류

**로직**:
```python
# 1. 교차로 영역 정의 (4개 횡단보도의 convex hull)
intersection_zone = compute_convex_hull(crosswalks)  # 다각형

# 2. 차량이 교차로 내부에 있는지 체크
vehicle_center = compute_bbox_bottom_center(bbox)
is_inside = point_in_polygon(vehicle_center, intersection_zone)

# 3. 체류 시간 계산
if is_inside:
    if state['entry_frame'] is None:
        # 진입
        state['entry_frame'] = current_frame
    else:
        # 체류 시간
        dwell_time = (current_frame - state['entry_frame']) / fps

        if dwell_time >= 5.0:
            # 위반!
            violation = Type 7
else:
    # 교차로 벗어남
    state['entry_frame'] = None
```

**핵심 조건**:
- 횡단보도 4개 이상 감지 → 교차로로 분류
- `dwell_time_threshold`: 5초 (main_pipeline.py:100에서 명시적 설정)

---

## 🔧 주요 유틸리티 함수

### 1. **bbox_overlap_ratio(bbox1, bbox2)**
**파일**: [utils/geometry.py](utils/geometry.py:159)

bbox1이 bbox2와 겹치는 비율 계산 (bbox1 기준)

```python
overlap_ratio = intersection_area / bbox1_area
```

**사용처**:
- Type 5: 중앙선 침범 (차량 vs 노란 차선)
- Type 6: 정지선 침범 (차량 vs 정지선)

---

### 2. **point_to_line_distance(point, line)**
**파일**: [utils/geometry.py](utils/geometry.py:41)

점과 차선(폴리라인) 사이의 최소 거리 계산

```python
min_distance = min([distance(point, segment) for segment in line])
```

**사용처**:
- Type 3: 차선 물기 (차량이 차선 위에 있는지)

---

### 3. **compute_bbox_bottom_center(bbox)**
**파일**: [utils/geometry.py](utils/geometry.py:25)

바운딩 박스 하단 중심점 계산 (차량 위치)

```python
cx = (x1 + x2) / 2
cy = y2  # 하단
return (cx, cy)
```

**사용처**:
- 모든 위반: 차량의 위치를 나타내는 기준점

---

## 📊 위반 타입별 파라미터 요약

| Type | 핵심 파라미터 | 기본값 | 설명 |
|------|--------------|--------|------|
| Type 1 | - | - | 실선 여부만 체크 |
| Type 2 | `simultaneous_window` | 4초 | 동시 차로변경 판단 윈도우 |
| Type 3 | `lane_distance_threshold` | 30px | 차선 물기 판단 거리 |
| Type 3 | `straddle_time_threshold` | 3초 | 차선 물기 최소 시간 |
| Type 4 | `lane_change_window` | 3초 | 연속변경 판단 윈도우 |
| Type 5 | `overlap_ratio` | 0.33 | 중앙선 침범 비율 (1/3) |
| Type 6 | `stopline_overlap_threshold` | 0.1 | 정지선 침범 비율 (10%) |
| Type 7 | `dwell_time_threshold` | 5초 | 교차로 체류 시간 |
| Type 7 | `overlap_ratio_threshold` | 0.3 | 교차로 내부 판단 비율 |

---

## 🎯 데이터 흐름

```
[YOLO 검출]
    ├─ vehicles: List[Dict]
    ├─ crosswalks: List[Dict]
    └─ stoplines: List[Dict]
         ↓
[ByteTrack 추적]
    └─ tracks: List[Track] (track_id 부여)
         ↓
[씬 분류]
    ├─ 교차로 → IntersectionHandler
    │              └─ Type 7
    │
    └─ 일반도로 → NormalRoadHandler
                    ├─ Type 1~5 (차선 기반)
                    └─ Type 6 (정지선 기반)
```

---

## 💡 핵심 알고리즘

### 차선 변경 감지

```python
# 1. 매 프레임마다 차량의 현재 차선 계산
current_lane_id = find_closest_lane(vehicle_position, lanes)

# 2. 이전 프레임과 비교
if current_lane_id != previous_lane_id:
    # 차선 변경 발생!

    # Type 1: 실선 체크
    crossed_lane = get_crossed_lane(prev, current, lanes)
    if crossed_lane.line_type == "실선":
        violation = Type 1

    # Type 4: 이력 추가 & 체크
    state['lane_change_history'].append(...)
    if len(recent_history) >= 2:
        violation = Type 4

    # Type 2: 전역 이벤트 기록
    lane_change_events.append(...)
```

### 상태 추적

각 차량(`track_id`)마다 상태 딕셔너리 유지:

```python
vehicle_states[track_id] = {
    'current_lane_id': 1,
    'previous_lane_id': 0,
    'previous_bbox': [x1, y1, x2, y2],
    'previous_frame': 150,
    'straddle_start_frame': None,  # Type 3
    'lane_change_history': [...],  # Type 4
    'stopline_violation_detected': False,  # Type 6
    'entry_frame': None  # Type 7
}
```

---

## ✅ 정리

### 간단한 위반 (조건 1개)
- **Type 1**: 실선 넘음
- **Type 5**: 노란선 1/3 이상 침범
- **Type 6**: 정지선 10% 이상 침범 (정지 시)

### 시간 기반 위반
- **Type 2**: 4초 이내 2대 이상
- **Type 3**: 3초 이상 차선 위
- **Type 4**: 3초 이내 2번 변경
- **Type 7**: 5초 이상 교차로 체류

### 복잡한 위반
- **Type 2**: 전역 이벤트 추적 필요
- **Type 4**: 차량별 이력 관리 필요

---

**작성 일시**: 2025-11-11
**버전**: 1.0
