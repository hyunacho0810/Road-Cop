-- Delete all existing data from tables in reverse dependency order
DELETE FROM media_file;
DELETE FROM video_qr;
DELETE FROM violation_event;
DELETE FROM cctv;
DELETE FROM car_info;
DELETE FROM violation_type;
DELETE FROM police_station;

-- Begin inserting dummy data
-- police_station: 강남경찰서 없으면 추가
INSERT INTO police_station
  (station_code, password, station_name, allowed_ip_range, address, boundary_polygon, created_at, updated_at)
SELECT
  'RC-1810357-12345',
  '$2b$12$i2JRB9MD9G4Vpu4wfIEeqOMvAx1JesYGQzn.BCjHuUFWUYWCH/w/e',
  '강남경찰서',
  '0.0.0.0/0',
  '서울특별시 강남구 테헤란로 114',
  '{"type":"Polygon","coordinates":[[[127.0276,37.4979],[127.0286,37.4979],[127.0286,37.4989],[127.0276,37.4989],[127.0276,37.4979]]]}',
  NOW(), NOW()
WHERE NOT EXISTS (
  SELECT 1 FROM police_station WHERE station_name = '강남경찰서'
);

-- violation_type: 7가지 위반유형 삽입(없을 때만)
INSERT INTO violation_type (code, violation_name, description, law, fine_amount, created_at)
SELECT v.code, v.violation_name, v.description, NULL::text, v.fine_amount, NOW()
FROM (VALUES
  ('NO_TURN_SIGNAL',          '방향지시등 불이행',          '방향지시등 없이 차선 변경(도로교통법)',            30000),
  ('SOLID_LINE_CHANGE',       '실선구간 차선변경',          '실선구간에서의 차선 변경',                        30000),
  ('SIMULTANEOUS_LANE_CHANGE','동시 차로변경',              '여러 차량과 동시에 차로 변경',                    30000),
  ('LANE_CROSSING',           '차선 물기',                  '차선을 걸치거나 물며 주행',                        30000),
  ('DOUBLE_LANE_CHANGE',      '2개 차로 연속 변경',         '두 개 차로를 연속으로 변경',                      30000),
  ('CONGESTED_LANE_CHANGE',   '정체구간 차선변경',          '정체 중 차선 변경',                               30000),
  ('UNSAFE_DISTANCE_CHANGE',  '안전거리 미확보 차선변경',   '앞차와 거리 미확보 상태에서 차선 변경',            20000)
) AS v(code, violation_name, description, fine_amount)
WHERE NOT EXISTS (SELECT 1 FROM violation_type t WHERE t.code = v.code);

-- car_info: 6개 중 중복 id는 무시
INSERT INTO car_info (id, car_type, name, address, phone_number) VALUES
  ('12가3456', '승용차', '강수민', '서울특별시 강남구 역삼동 123-45', 1012345678),
  ('34나5678', '승용차', '구하린', '서울특별시 강남구 역삼동 678-90', 1023456789),
  ('56다7890', '승용차', '김진효', '서울특별시 강남구 역삼동 987-65', 1034567890),
  ('78라1234', '승용차', '이상민', '서울특별시 강남구 역삼동 432-10', 1045678901),
  ('90마5678', '승용차', '이상용', '서울특별시 강남구 역삼동 192-83', 1056789012),
  ('98바7654', '승용차', '조현아', '서울특별시 강남구 역삼동 746-50', 1056789012)
ON CONFLICT (id) DO NOTHING;

-- cctv: 강남대로 3대 (없을 때만)
INSERT INTO cctv (station_fk, cctv_name, external_kind, external_key, x_coord, y_coord, address)
SELECT
  (SELECT id FROM police_station WHERE station_name='강남경찰서' LIMIT 1),
  v.cctv_name, 'GN', v.external_key, v.x_coord, v.y_coord, v.address
FROM (VALUES
  ('CCTV-GL-001', '강남대로 CCTV 1', 127.02760000, 37.49790000, '서울 강남구 강남대로 1'),
  ('CCTV-GL-002', '강남대로 CCTV 2', 127.02860000, 37.49840000, '서울 강남구 강남대로 2'),
  ('CCTV-GL-003', '강남대로 CCTV 3', 127.02690000, 37.49890000, '서울 강남구 강남대로 3')
) AS v(external_key, cctv_name, x_coord, y_coord, address)
WHERE NOT EXISTS (SELECT 1 FROM cctv c WHERE c.external_key = v.external_key);

-- violation_event: 5건(E1,E2,E4 → notice 생성 예정, E3,E5 → pending)
WITH
  t_no_signal  AS (SELECT id FROM violation_type WHERE code='NO_TURN_SIGNAL' LIMIT 1),
  t_solid_line AS (SELECT id FROM violation_type WHERE code='SOLID_LINE_CHANGE' LIMIT 1),
  t_lane_cross AS (SELECT id FROM violation_type WHERE code='LANE_CROSSING' LIMIT 1),
  t_double     AS (SELECT id FROM violation_type WHERE code='DOUBLE_LANE_CHANGE' LIMIT 1),
  t_congested  AS (SELECT id FROM violation_type WHERE code='CONGESTED_LANE_CHANGE' LIMIT 1),
  c1 AS (SELECT id FROM cctv WHERE external_key='CCTV-GL-001' LIMIT 1),
  c2 AS (SELECT id FROM cctv WHERE external_key='CCTV-GL-002' LIMIT 1),
  c3 AS (SELECT id FROM cctv WHERE external_key='CCTV-GL-003' LIMIT 1)

INSERT INTO violation_event (type_fk, cctv_fk, license_plate, detected_at, status, expiration_date, created_at, updated_at)
VALUES
  ((SELECT id FROM t_no_signal),  (SELECT id FROM c1), '12가3456', NOW() - INTERVAL '2 days', 'pending', (NOW()+INTERVAL '60 days')::date, NOW(), NOW()),
  ((SELECT id FROM t_solid_line), (SELECT id FROM c2), '34나5678', NOW() - INTERVAL '1 day', 'pending', (NOW()+INTERVAL '60 days')::date, NOW(), NOW()),
  ((SELECT id FROM t_lane_cross), (SELECT id FROM c2), '56다7890', NOW(), 'pending', (NOW()+INTERVAL '60 days')::date, NOW(), NOW()),
  ((SELECT id FROM t_double),     (SELECT id FROM c3), '78라1234', NOW(), 'pending', (NOW()+INTERVAL '60 days')::date, NOW(), NOW()),
  ((SELECT id FROM t_congested),  (SELECT id FROM c1), '90마5678', NOW(), 'pending', (NOW()+INTERVAL '60 days')::date, NOW(), NOW());

-- media_file: 각 이벤트에 video, image 1개씩 추가
INSERT INTO media_file (violation_fk, file_type, file_path_s3, file_name, file_size, created_at)
SELECT id,
       'video',
       format('s3://demo-bucket/events/%s/video.mp4', id),
       format('%s_video.mp4', id),
       25000000,
       NOW()
FROM violation_event
WHERE license_plate IN ('12가3456','34나5678','56다7890','78라1234','90마5678');

INSERT INTO media_file (violation_fk, file_type, file_path_s3, file_name, file_size, created_at)
SELECT id,
       'image',
       format('s3://demo-bucket/events/%s/image.jpg', id),
       format('%s_image.jpg', id),
       2000000,
       NOW()
FROM violation_event
WHERE license_plate IN ('12가3456','34나5678','56다7890','78라1234','90마5678');

-- video_qr: notice 발급용 QR
INSERT INTO video_qr (qr_token, qr_url, expires_at, created_at)
VALUES
  ('QR-VID-001', 'https://example.com/qr/QR-VID-001', NOW() + INTERVAL '30 days', NOW()),
  ('QR-VID-002', 'https://example.com/qr/QR-VID-002', NOW() + INTERVAL '30 days', NOW()),
  ('QR-VID-004', 'https://example.com/qr/QR-VID-004', NOW() + INTERVAL '30 days', NOW())
ON CONFLICT (qr_token) DO NOTHING;
