import csv
import googlemaps
from pprint import pprint

before = open('not_mapped.csv', 'r', encoding='utf-8')
after = open('new_file.csv', 'r', encoding='utf-8')

bf = csv.reader(before)
af = csv.reader(after)

next(af)

while True:
    bi = next(bf)
    ai = next(af)
    if bi[1] != ai[0]:
        print(bi)
        print(ai)
        break