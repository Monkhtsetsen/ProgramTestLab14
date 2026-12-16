"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U07": "Сургалтын алба"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def codes(found):
    """[(2, "V2 email ...")] -> [(2, "V2")]"""
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness: U2
def test_u2_same_id_for_another_person_is_found_on_lower_row():
    rows = rows_of(row(), row(staff_id="S10002"), row(firstname="Сүх", email="sukh.b@example.edu"))
    assert codes(check_uniqueness(rows)) == [(4, "U2")]


def test_u2_same_person_with_updated_phone_is_not_found():
    rows = rows_of(row(), row(ext_phone="9999"))
    assert check_uniqueness(rows) == []


def test_u2_same_person_with_space_or_latin_letter_is_not_another_person():
    rows = rows_of(row(firstname="Эрдэнэ"), row(firstname="Эpдэнэ "))     # латин p, илүү зай
    assert check_uniqueness(rows) == []


def test_same_name_with_different_ids_is_not_found():
    assert check_uniqueness(rows_of(row(), row(staff_id="S10002"))) == []


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй"])
def test_c1_missing_required_value_is_found(value):
    assert codes(check_completeness(rows_of(row(email=value)))) == [(2, "C1")]


@pytest.mark.parametrize("value", [" ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c2_placeholder_in_optional_field_is_found(value):
    assert codes(check_completeness(rows_of(row(room=value)))) == [(2, "C2")]


def test_completeness_clean_row_is_not_found():
    assert check_completeness(rows_of(row())) == []


def test_completeness_empty_optional_fields_are_not_found():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


def test_completeness_value_containing_zero_is_not_found():
    assert check_completeness(rows_of(row(ext_phone="0000", room="100"))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("field, value, code", [
    ("staff_id", "10001", "V1"),
    ("staff_id", "S1001", "V1"),
    ("email", "bold.bexample.edu", "V2"),
    ("email", "bold.b@example", "V2"),
    ("email", "bold.b@@example.edu", "V2"),
    ("email", "bold.b@example.edu.", "V2"),
    ("email", "a@example.edu; b@example.edu", "V3"),
    ("email", "a@example.edu b@example.edu", "V3"),
    ("ext_phone", "123", "V4"),
    ("ext_phone", "12345", "V4"),
    ("room", "30", "V5"),
    ("room", "304a", "V5"),             # латин a
    ("room", "304А", "V5"),             # кирилл том үсэг
    ("hire_date", "2019/03/15", "V6"),
    ("hire_date", "15.03.2019", "V6"),
    ("hire_date", "2026-13-01", "V6"),  # 13-р сар
    ("hire_date", "2026-09-02", "V7"),  # as-of огнооноос нэг өдрийн дараа
    ("updated_at", "2026-02-30", "V8"),
])
def test_validity_violation_is_found(field, value, code):
    assert codes(check_validity(rows_of(row(**{field: value})))) == [(2, code)]


@pytest.mark.parametrize("field, value", [
    ("email", "b@mail.example.edu"),
    ("room", "321а"),                   # кирилл а
    ("room", "321ө"),
    ("hire_date", "2026-09-01"),        # яг as-of огноо
    ("hire_date", "2024-02-29"),        # өндөр жил
])
def test_validity_correct_value_is_not_found(field, value):
    assert check_validity(rows_of(row(**{field: value}))) == []


def test_validity_does_not_count_missing_values_again():
    rows = rows_of(row(email="", ext_phone="0", room="мэдээлэл байхгvй"))
    assert check_validity(rows) == []
    assert codes(check_completeness(rows)) == [(2, "C1"), (2, "C2"), (2, "C2")]


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("field, value, code", [
    ("firstname", "Эpдэнэ", "K1"),      # латин p
    ("lastname", "Жaргал", "K1"),       # латин a
    ("firstname", " Болд", "K2"),
    ("lastname", "Бат ", "K2"),
    ("firstname", "Мөнх  Эрдэнэ", "K2"),
    ("education", "магистр", "K3"),
    ("education", "Магистр ", "K3"),
    ("education", "MSc", "K3"),
    ("job_title", "багш", "K4"),
])
def test_consistency_violation_is_found(field, value, code):
    assert codes(check_consistency(rows_of(row(**{field: value})))) == [(2, code)]


@pytest.mark.parametrize("field, value", [
    ("firstname", "Мөнх-Эрдэнэ"),       # зураас зөвшөөрнө
    ("lastname", "Өлзий"),
    ("firstname", "Үүрцайх"),
    ("education", "Доктор"),
    ("job_title", "Номын санч"),
])
def test_consistency_correct_value_is_not_found(field, value):
    assert check_consistency(rows_of(row(**{field: value}))) == []


# ------------------------------------------------------------------ Accuracy
def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


@pytest.mark.parametrize("name", ["Сургалтын алба", "Компьютерийн ухааны тэнхим "])
def test_a2_unit_name_not_matching_reference_is_found(name):
    assert codes(check_accuracy(rows_of(row(unit_name=name)), UNITS)) == [(2, "A2")]


def test_accuracy_matching_units_are_not_found():
    rows = rows_of(row(), row(unit_id="U07", unit_name="Сургалтын алба"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_one_day_before_limit_is_found():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


@pytest.mark.parametrize("value", ["2024-09-01", "2024-09-02", "2026-09-01"])
def test_timeliness_limit_and_newer_are_not_found(value):
    assert check_timeliness(rows_of(row(updated_at=value))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_returns_only_rows_with_unique_combination():
    rows = rows_of(row(), row(firstname="Сүх"), row(education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_no_unique_rows():
    assert k_anonymity(rows_of(row(), row(firstname="Сүх"))) == []
