#!/usr/bin/env python3
"""
Лаб 14, Ажил 4 — Хэрэглэгчийн синтетик өгөгдлийн чанарын шалгалт (өөрөө бичсэн).

Хэрэглээ:  python3 check_data.py users.csv

Шалгана:
  1. Мөрийн тоо (толгой = 1; хүлээгдэх 20 өгөгдлийн мөр)
  2. И-мэйлийн давхардал
  3. И-мэйлийн формат (локал@домэйн.tld)
  4. Насны муж (0 < age < 120, бүхэл тоо)
  5. Хоосон / орлуулагч талбар
  6. Багана тоо (мөр бүр 5 талбартай эсэх)
Мөрийн дугаар: файлын мөрийн дугаар — толгой = 1, эхний өгөгдлийн мөр = 2.
"""
import csv
import re
import sys

EXPECTED_ROWS = 20
COLUMNS = ["name", "email", "age", "country", "role"]
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")
PLACEHOLDERS = {"", "-", "0", "n/a", "na", "null", "none", "мэдээлэл байхгүй", "байхгүй"}


def load(path):
    """(мөрийн дугаар, dict|null rows) — толгой = 1."""
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            return [], []
        for n, rec in enumerate(reader, start=2):
            if len(rec) != len(header):
                rows.append((n, None, rec, header))  # баганын тоо зөрүүтэй
            else:
                rows.append((n, dict(zip(header, rec)), rec, header))
    return rows, header


def check(path):
    rows, header = load(path)
    problems = []
    seen = {}  # email -> эхний мөрийн дугаар

    if header != COLUMNS:
        problems.append(f"Толгой мөр: баганууд {header} — хүлээгдэх {COLUMNS}")

    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо: {len(rows)} — хүлээгдэх {EXPECTED_ROWS}")

    for n, d, rec, hdr in rows:
        if d is None:
            problems.append(f"Мөр {n}: баганын тоо {len(rec)} — хүлээгдэх {len(hdr)}: {rec}")
            continue

        for col in COLUMNS:
            val = (d.get(col) or "").strip()
            if val.lower() in PLACEHOLDERS:
                problems.append(f"Мөр {n}: '{col}' хоосон/орлуулагч утга ({d.get(col)!r})")

        email = (d.get("email") or "").strip()
        if email and not EMAIL_RE.match(email):
            problems.append(f"Мөр {n}: email формат буруу — {email!r}")

        # давхардал: эхний тохиолдлын мөрийг давхар («доод талын» нь зөрчил)
        if email:
            key = email.lower()
            if key in seen:
                problems.append(f"Мөр {seen[key]}, {n}: {email} давхардсан")
            else:
                seen[key] = n

        age_raw = (d.get("age") or "").strip()
        if age_raw:
            try:
                age = int(age_raw)
                if not (0 < age < 120):
                    problems.append(f"Мөр {n}: age={age} — мужаас гадуур (0<age<120)")
            except ValueError:
                problems.append(f"Мөр {n}: age={age_raw!r} нь бүхэл тоо биш")

    return rows, problems


def main():
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py <csv>")
    path = sys.argv[1]
    rows, problems = check(path)
    print(f"Файл: {path}")
    print(f"Өгөгдлийн мөр: {len(rows)} (хүлээгдэх {EXPECTED_ROWS})")
    if problems:
        print(f"\nОЛДСОН АСУУДЛУУД ({len(problems)}):")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("\nАсуудал олдсонгүй — өгөгдөл цэвэр.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
