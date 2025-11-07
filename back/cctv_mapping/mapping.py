import csv
import googlemaps
from pprint import pprint

raw = open('OpenData_CCTV_UTF8.csv', 'r', encoding='utf-8', newline='')
raw_r = csv.reader(raw)

first = open('first_mapping_result.csv', 'r', encoding='utf-8', newline='')
first_r = csv.reader(first)

already_mapped = set()
for line in first_r:
    already_mapped.add(line[0])

temp = open('not_mapped.csv', 'w', encoding='utf-8', newline='')
temp_r = csv.writer(temp)

final = []

for line in raw_r:
    if line[1] in already_mapped:
        continue
    final.append(line)

final.sort(key=lambda x: x[1])
for f in final:
    temp_r.writerow(f)


# GOOGLE_API_KEY="AIzaSyCqOnMhbILFymMli0q4JRsY2lD9-DSvwUM"
# gmaps = googlemaps.Client(key=GOOGLE_API_KEY)

# for line in second_r:
#     x, y = line[5], line[4]
#     try:
#         detail_address = gmaps.reverse_geocode((x, y), language="ko", result_type="sublocality")
#         print(detail_address[0]["formatted_address"])
#     except:
#         break


# address_result = gmaps.reverse_geocode((35.0177349, 128.7319259), language="ko", result_type="")
# pprint(address_result)