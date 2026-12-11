import os
import sys
import json
import csv
import datetime

TOTAL = 0
ERRORS = []


def process(path, log=[]):
    global TOTAL
    f = open(path)
    reader = csv.reader(f)
    for row in reader:
        if row[0] == "id":
            continue
        try:
            oid = row[0]
            weight = float(row[1])
            dist = float(row[2])
            kind = row[3]
            city = row[4]
            promo = row[5]
        except:
            print("bad row: %s" % row)
            ERRORS.append(row)
            continue
        if weight <= 0 or weight > 1000:
            print("bad weight " + str(weight))
            continue
        if dist <= 0 or dist > 5000:
            print("bad dist " + str(dist))
            continue
        if kind == "standard":
            price = 500 + weight * 12 + dist * 8.5
        elif kind == "express":
            price = 900 + weight * 20 + dist * 14
            if dist > 300:
                price = price * 1.15
        elif kind == "fragile":
            price = 700 + weight * 15 + dist * 10
            price = price + 350
        elif kind == "freight":
            price = 2500 + weight * 7 + dist * 6
            if weight > 500:
                price = price * 0.9
        else:
            print("unknown kind " + kind)
            continue
        if city == "Almaty":
            price = price * 1.0
        elif city == "Astana":
            price = price * 1.1
        elif city == "Shymkent":
            price = price * 0.95
        else:
            price = price * 1.25
        if promo == "SALE10":
            price = price - price * 0.1
        elif promo == "SALE20":
            price = price - price * 0.2
        elif promo == "VIP":
            price = price - 500
            if price < 0:
                price = 0
        price = round(price, 2)
        TOTAL = TOTAL + price
        log.append([oid, price])
        print("order %s: %s" % (oid, price))
    f.close()
    out = open("report.json", "w")
    json.dump({"total": TOTAL, "orders": log}, out)
    return log


def quick_quote():
    weight = float(input("weight: "))
    dist = float(input("distance: "))
    kind = input("kind: ")
    city = input("city: ")
    if weight <= 0 or weight > 1000:
        print("bad weight")
        return
    if dist <= 0 or dist > 5000:
        print("bad dist")
        return
    if kind == "standard":
        price = 500 + weight * 12 + dist * 8.5
    elif kind == "express":
        price = 900 + weight * 20 + dist * 14
        if dist > 300:
            price = price * 1.15
    elif kind == "fragile":
        price = 700 + weight * 15 + dist * 10
        price = price + 350
    elif kind == "freight":
        price = 2500 + weight * 7 + dist * 6
        if weight > 500:
            price = price * 0.9
    else:
        print("unknown kind " + kind)
        return
    if city == "Almaty":
        price = price * 1.0
    elif city == "Astana":
        price = price * 1.1
    elif city == "Shymkent":
        price = price * 0.95
    else:
        price = price * 1.25
    print("price: " + str(round(price, 2)))


if __name__ == "__main__":
    mode = input("mode (batch/quote): ")
    if mode == "batch":
        process(sys.argv[1] if len(sys.argv) > 1 else input("file: "))
    else:
        quick_quote()
