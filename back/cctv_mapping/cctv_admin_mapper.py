import csv
import pandas as pd

file_name = "센서스 공간정보 지역 코드.xlsx"

df = pd.read_excel(file_name)
data = {}

for index, row in df.iterrows():
    sido = str(row[0])
    sigungu = str(row[2])
    upmyendong = str(row[4])
    if len(sigungu) == 2:
        sigungu = "0" + sigungu
    if len(upmyendong) == 2:
        upmyendong = "0" + upmyendong
    code = sido + sigungu + upmyendong
    data[code] = {"시군구": row[3], "읍면동": row[5]}

temp = open('cctv_with_dong_and_station.csv', 'r', encoding='utf-8', newline='')
new_file = open('new_file.csv', 'w', encoding='utf-8', newline='')
temp_r = csv.reader(temp)
new_r = csv.writer(new_file)

header = next(temp_r)
header.append('SIGUNGU_NM')
header.append('DONG_NM')
new_r.writerow(header)

for line in temp_r:
    try:
        line.append(data[line[4]]['시군구'])
        line.append(data[line[4]]['읍면동'])
        new_r.writerow(line)
    except:
        new_r.writerow(line)