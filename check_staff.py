#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = "2024-09-01"   # updated_at < 2024-09-01 бол хуучирсан (толь)

JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
# Толины "Дутуу утгын тухай тохиролцоо": хоосон, зайтай, '-', '0', 'мэдээлэл байхгүй'
# (гарнаас буруу үсгээр 'байхгvй' гэж бичигдсэн хувилбарыг ч орлуулагч гэж тоолно).
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"}
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at"]

# Кирилл а-я Ёё + монгол ү (U+04AF), ө (U+04E9) — Python-ийн А-Я а-я муж ү/ө-гүй
RE_CYR_NAME = re.compile(r"^[А-Яа-яЁёӨөҮү]+(?:-[А-Яа-яЁёӨөҮү]+)*$")
RE_STAFF_ID = re.compile(r"^S\d{5}$")
RE_EMAIL = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$")
RE_PHONE = re.compile(r"^\d{4}$")
RE_ROOM = re.compile(r"^\d{3}[а-яё]?$")
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


def _is_placeholder(v):
    """Хоосон / орлуулагч утга эсэх (толины тохиролцоо)."""
    return v is None or v.strip().lower() in PLACEHOLDERS


def _valid_date(v):
    """YYYY-MM-DD хэлбэртэй, бодит календарийн огноо эсэх."""
    if not RE_DATE.match(v):
        return None
    try:
        y, m, d = map(int, v.split("-"))
        return date(y, m, d)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа өмнөх мөртэй ижил бол доод мөр нь зөрчил.
    U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон бол доод мөр нь зөрчил."""
    found = []
    seen_rows = {}
    seen_id = {}   # staff_id -> (lastname, firstname) эхний тохиолдол
    for n, r in rows:
        key = tuple(r.values())
        if key in seen_rows:
            found.append((n, "U1 яг ижил мөр (давхардал)"))
        else:
            seen_rows[key] = n
        sid = r.get("staff_id", "")
        name = (r.get("lastname"), r.get("firstname"))
        if sid in seen_id and seen_id[sid] != name:
            found.append((n, "U2 staff_id өөр хүнд давхардсан"))
        else:
            seen_id.setdefault(sid, name)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар (толь: Заавал=тийм) хоосон эсвэл орлуулагч утга.
    C2: заавал бус талбар (ext_phone, room) орлуулагч утга. (Хоосон нь OK — үгүй гэдэг.)"""
    found = []
    for n, r in rows:
        for col, v in r.items():
            if not _is_placeholder(v):
                continue
            if col in REQUIRED:
                found.append((n, f"C1 заавал '{col}' хоосон/орлуулагч ({v!r})"))
            else:
                found.append((n, f"C2 '{col}' орлуулагч утга ({v!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Утга байгаа үед л формат шалгана (толь: утгагүй утгыг Completeness-д тоолно)."""
    found = []
    for n, r in rows:
        sid = r.get("staff_id", "")
        if not _is_placeholder(sid) and not RE_STAFF_ID.match(sid):
            found.append((n, "V1 staff_id 'S'+5 орон биш"))

        # огноонууд
        for col in ("hire_date", "updated_at"):
            v = r.get(col, "")
            if _is_placeholder(v):
                continue
            d = _valid_date(v)
            if d is None:
                found.append((n, f"V2 {col} YYYY-MM-DD биш ({v!r})"))
            elif col == "hire_date" and d > AS_OF:
                found.append((n, f"V3 hire_date as-of ({AS_OF}) -оос хойш ({v})"))

        # и-мэйл: яг нэг, локал@домэйн.tld
        em = r.get("email", "")
        if not _is_placeholder(em):
            if em.count("@") != 1 or ";" in em or "," in em or " " in em:
                found.append((n, f"V4 email нэг нүдэнд олон/буруу хаяг ({em!r})"))
            elif not RE_EMAIL.match(em):
                found.append((n, f"V4 email формат буруу ({em!r})"))

        # дотоод утас: яг 4 орон
        ph = r.get("ext_phone", "")
        if not _is_placeholder(ph) and not RE_PHONE.match(ph):
            found.append((n, f"V5 ext_phone 4 орон биш ({ph!r})"))

        # өрөө: 3 орон + нэг кирилл жижиг үсэг
        rm = r.get("room", "")
        if not _is_placeholder(rm) and not RE_ROOM.match(rm):
            found.append((n, f"V6 room формат буруу ({rm!r})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1: нэрэнд кирилл биш үсэг (латин г.м.).
    K2: эхэнд/төгсгөлд/дотор илүү зай.
    K3: job_title хяналттай жагсаалтаас гадуур.
    K4: education 'Бакалавр'/'Магистр'/'Доктор' -оос өөр бичлэг."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r.get(col, "")
            if _is_placeholder(v):
                continue
            if v != v.strip() or "  " in v:
                found.append((n, f"K2 '{col}' илүү зай ({v!r})"))
            if not RE_CYR_NAME.match(v.strip()):
                found.append((n, f"K1 '{col}' кирилл биш/буруу тэмдэгт ({v!r})"))
        jt = r.get("job_title", "")
        if not _is_placeholder(jt) and jt not in JOB_TITLES:
            found.append((n, f"K3 job_title жагсаалтаас гадуур ({jt!r})"))
        ed = r.get("education", "")
        if not _is_placeholder(ed) and ed not in EDUCATION:
            found.append((n, f"K4 education 'Бакалавр/Магистр/Доктор' биш ({ed!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1: unit_id units.csv-д байх ёстой.
    A2: unit_name тухайн unit_id-ийн нэртэй ЯГ таарах ёстой."""
    found = []
    for n, r in rows:
        uid = r.get("unit_id", "")
        uname = r.get("unit_name", "")
        if uid not in units:
            found.append((n, f"A1 unit_id '{uid}' units.csv-д алга"))
        elif uname != units[uid]:
            found.append((n, f"A2 unit_name '{uname}' ≠ units.csv '{units[uid]}'"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01 (2 жилээс илүү хуучирсан). Зааг = биш."""
    found = []
    for n, r in rows:
        v = r.get("updated_at", "")
        if _is_placeholder(v):
            continue  # Completeness-д тоолсон
        d = _valid_date(v)
        if d is not None and d < date(2024, 9, 1):
            found.append((n, f"T1 updated_at хуучирсан ({v} < {STALE_BEFORE})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r.get(c, "") for c in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r.get(c, "") for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
