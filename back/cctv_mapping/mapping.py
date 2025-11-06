import csv
import googlemaps
from pprint import pprint

# temp = open('not_mapped.csv', 'w', encoding='utf-8', newline='')
# temp_r = csv.writer(temp)

# for line in raw_r:
#     if line[1] in already_mapped:
#         continue
#     temp_r.writerow(line)

second = open('not_mapped.csv', 'r', encoding='utf-8')
second_r = list(csv.reader(second))
print(len(second_r))

GOOGLE_API_KEY="AIzaSyCqOnMhbILFymMli0q4JRsY2lD9-DSvwUM"
gmaps = googlemaps.Client(key=GOOGLE_API_KEY)

# for line in second_r:
#     x, y = line[5], line[4]
#     try:
#         detail_address = gmaps.reverse_geocode((x, y), language="ko", result_type="sublocality")
#         print(detail_address[0]["formatted_address"])
#     except:
#         break


address_result = gmaps.reverse_geocode((35.0177349, 128.7319259), language="ko", result_type="")
pprint(address_result)