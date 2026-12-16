import csv
import re
import sys
from collections import defaultdict

EXPECTED_ROWS = 20
REQUIRED_FIELDS = ("name", "email", "age", "country", "role")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def load_users(path):
    with open(path, encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise ValueError("CSV толгой мөргүй байна")
        missing = [field for field in REQUIRED_FIELDS if field not in reader.fieldnames]
        if missing:
            raise ValueError("Шаардлагатай багана дутуу: " + ", ".join(missing))
        return [(line_number, row) for line_number, row in enumerate(reader, start=2)]


def check_data(path):
    records = load_users(path)
    issues = []

    if len(records) != EXPECTED_ROWS:
        issues.append(
            f"Мөрийн тоо: {len(records)} — {EXPECTED_ROWS} байх ёстой"
        )

    email_rows = defaultdict(list)
    for line_number, row in records:
        for field in REQUIRED_FIELDS:
            value = row.get(field)
            if value is None or not value.strip():
                issues.append(f"Мөр {line_number}: {field} хоосон")

        email = (row.get("email") or "").strip()
        if email:
            email_rows[email.casefold()].append(line_number)
            if not EMAIL_RE.fullmatch(email):
                issues.append(f"Мөр {line_number}: email={email!r} — формат буруу")

        age_text = (row.get("age") or "").strip()
        if age_text:
            try:
                age = int(age_text)
            except ValueError:
                issues.append(f"Мөр {line_number}: age={age_text!r} — бүхэл тоо биш")
            else:
                if not 0 < age < 120:
                    issues.append(f"Мөр {line_number}: age={age} — мужаас гадуур (0 < age < 120)")

    for email, line_numbers in email_rows.items():
        if len(line_numbers) > 1:
            lines = ", ".join(str(number) for number in line_numbers)
            issues.append(f"Мөр {lines}: {email} — и-мэйл давхардсан")

    return len(records), issues


def main(argv):
    if len(argv) != 2:
        print("Хэрэглээ: python3 check_data.py users.csv", file=sys.stderr)
        return 2

    try:
        row_count, issues = check_data(argv[1])
    except (OSError, csv.Error, ValueError) as error:
        print(f"Өгөгдөл унших алдаа: {error}", file=sys.stderr)
        return 2

    print(f"Нийт өгөгдлийн мөр: {row_count} (толгой мөр = 1)")
    if issues:
        for issue in issues:
            print(issue)
        print(f"Нийт асуудал: {len(issues)}")
        return 1

    print("Асуудал илрээгүй.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
