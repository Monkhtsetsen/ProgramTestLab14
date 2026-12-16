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


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах функцүүд
# Кирилл үсэгтэй нүдэнд ижил харагддаг латин үсгүүд
LOOKALIKE = str.maketrans("aceopxyvABCEHKMOPTXY", "асеорхуүАВСЕНКМОРТХУ")


def is_missing(value):
    """Толины "Дутуу утгын тухай тохиролцоо": утгагүй (орлуулагч) утга мөн үү."""
    text = " ".join((value or "").split())
    if text in ("", "-", "0"):
        return True
    return text.lower().translate(LOOKALIKE) == "мэдээлэл байхгүй"


def parse_date(value):
    """YYYY-MM-DD бөгөөд хуанлид байдаг огноо бол date, үгүй бол None."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def person(row):
    """Овог, нэрийг зай ба ижил харагддаг үсгийн ялгаагүйгээр харьцуулах түлхүүр."""
    return tuple(" ".join(row[f].split()).translate(LOOKALIKE) for f in ("lastname", "firstname"))


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen = set()
    owner = {}      # staff_id -> уг ID-г хамгийн түрүүнд авсан хүн
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            continue
        seen.add(key)
        if is_missing(r["staff_id"]):
            continue
        first = owner.setdefault(r["staff_id"], person(r))
        if first != person(r):
            found.append((n, f"U2 {r['staff_id']} өөр хүнд олгогдсон"))
    return found


# ------------------------------------------------------------------ Completeness
OPTIONAL = ("ext_phone", "room")


def check_completeness(rows):
    found = []
    for n, r in rows:
        for field, value in r.items():
            if not is_missing(value):
                continue
            if field not in OPTIONAL:
                found.append((n, f"C1 {field} заавал талбар утгагүй: {value!r}"))
            elif value:     # заавал биш талбар огт хоосон байж болно, орлуулагч утга байж болохгүй
                found.append((n, f"C2 {field} орлуулагч утга: {value!r}"))
    return found


# ------------------------------------------------------------------ Validity
EMAIL = re.compile(r"[^@\s,;]+@[^@\s,;.]+(\.[^@\s,;.]+)+")


def check_validity(rows):
    found = []
    for n, r in rows:
        # Формат шалгалтыг утга байгаа үед л хийнэ: дутуу утга бол Completeness
        has = {f: not is_missing(v) for f, v in r.items()}

        if has["staff_id"] and not re.fullmatch(r"S[0-9]{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат: {r['staff_id']!r}"))

        if has["email"]:
            parts = [p for p in re.split(r"[\s,;]+", r["email"]) if p]
            if sum("@" in p for p in parts) > 1:
                found.append((n, f"V3 нэг нүдэнд олон email: {r['email']!r}"))
            elif not EMAIL.fullmatch(r["email"]):
                found.append((n, f"V2 email формат: {r['email']!r}"))

        if has["ext_phone"] and not re.fullmatch(r"[0-9]{4}", r["ext_phone"]):
            found.append((n, f"V4 ext_phone формат: {r['ext_phone']!r}"))

        if has["room"] and not re.fullmatch(r"[0-9]{3}[а-яёөү]?", r["room"]):
            found.append((n, f"V5 room формат: {r['room']!r}"))

        if has["hire_date"]:
            hired = parse_date(r["hire_date"])
            if hired is None:
                found.append((n, f"V6 hire_date огноо буруу: {r['hire_date']!r}"))
            elif hired > AS_OF:
                found.append((n, f"V7 hire_date ирээдүйд: {r['hire_date']}"))

        if has["updated_at"] and parse_date(r["updated_at"]) is None:
            found.append((n, f"V8 updated_at огноо буруу: {r['updated_at']!r}"))
    return found


# ------------------------------------------------------------------ Consistency
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
    "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер",
}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}


def check_consistency(rows):
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            name = r[field]
            if is_missing(name):
                continue
            bad = re.findall(r"[^А-Яа-яЁёӨөҮү\s-]", name)
            if bad:
                found.append((n, f"K1 {field} кирилл биш тэмдэгт {''.join(bad)!r}: {name!r}"))
            if name != " ".join(name.split()):
                found.append((n, f"K2 {field} илүү зай: {name!r}"))
        if not is_missing(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K3 education жагсаалтад байхгүй: {r['education']!r}"))
        if not is_missing(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K4 job_title жагсаалтад байхгүй: {r['job_title']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        if is_missing(r["unit_id"]):
            continue
        if r["unit_id"] not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй: {r['unit_id']!r}"))
        elif not is_missing(r["unit_name"]) and r["unit_name"] != units[r["unit_id"]]:
            found.append((n, f"A2 {r['unit_id']} нь {units[r['unit_id']]!r}, бичсэн нь {r['unit_name']!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
STALE_BEFORE = date(AS_OF.year - 2, AS_OF.month, AS_OF.day)     # 2024-09-01


def check_timeliness(rows):
    found = []
    for n, r in rows:
        updated = parse_date(r["updated_at"] or "")
        if updated is not None and updated < STALE_BEFORE:
            found.append((n, f"T1 хуучирсан: {r['updated_at']}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    size = Counter(tuple(r[f] for f in qi) for _, r in rows)
    return [n for n, r in rows if size[tuple(r[f] for f in qi)] == 1]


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
