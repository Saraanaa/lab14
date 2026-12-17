"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (
    check_uniqueness, check_completeness, check_validity, check_consistency,
    check_accuracy, check_timeliness, k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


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


# ============================================================ Uniqueness
def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_same_staff_id_different_name_is_found():
    rows = rows_of(row(), row(firstname="Дорж", email="dorj.b@example.edu"))
    res = check_uniqueness(rows)
    assert [n for n, _ in res] == [3]
    assert res[0][1].startswith("U2")


def test_u2_same_staff_id_same_name_not_flagged():
    # ижил ID, ижил нэртэй ч бусад талбар өөр → U2 биш (зөвхөн U1-д хамаарахгүй)
    rows = rows_of(row(), row(room="305"))
    assert check_uniqueness(rows) == []


# ============================================================ Completeness
def test_c1_empty_required_email_is_found():
    rows = rows_of(row(email=""))
    res = check_completeness(rows)
    assert [n for n, _ in res] == [2]
    assert any("email" in w for _, w in res)


def test_c2_placeholder_room_optional_is_found():
    rows = rows_of(row(room="мэдээлэл байхгүй"))
    res = check_completeness(rows)
    assert [n for n, _ in res] == [2]
    assert res[0][1].startswith("C2")


def test_completeness_clean_row_not_flagged():
    assert check_completeness(rows_of(row())) == []


def test_c2_empty_optional_is_placeholder_too():
    # Толь: 'хоосон' утга бүгд орлуулагч утга = Бүрэн байдлын зөрчил (заавал биш
    # баганад ч гэсэн) — толь 'Заавал: үгүй' гэдэг нь зөвхөн хоосон нь 'болно' гэсэн үг биш
    res = check_completeness(rows_of(row(ext_phone="", room="")))
    assert sorted(n for n, _ in res) == [2, 2]
    assert all(w.startswith("C2") for _, w in res)


# ============================================================ Validity
def test_v1_bad_staff_id_found():
    res = check_validity(rows_of(row(staff_id="X12")))
    assert [n for n, _ in res] == [2]
    assert res[0][1].startswith("V1")


def test_v3_hire_date_after_as_of_found():
    res = check_validity(rows_of(row(hire_date="2030-01-01")))
    assert [n for n, _ in res] == [2]
    assert res[0][1].startswith("V3")


def test_v4_email_format_and_multiple_emails():
    res = check_validity(rows_of(
        row(email="bad@@example.edu"),
        row(email="a@example.edu; b@example.edu", staff_id="S10002"),
    ))
    assert sorted({n for n, _ in res}) == [2, 3]


def test_validity_clean_row_not_flagged():
    assert check_validity(rows_of(row())) == []


def test_validity_boundary_hire_date_equals_as_of_is_valid():
    # зааг зөвшөөрөгдөнө: hire_date = as-of огноо (2026-09-01) хойш биш
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


def test_validity_room_with_cyrillic_letter_is_valid():
    assert check_validity(rows_of(row(room="321а"))) == []


def test_validity_empty_value_not_counted_here():
    # утга байхгүй бол Validity-д тоолохгүй (Completeness-д тоолно)
    assert check_validity(rows_of(row(email="", ext_phone="", room=""))) == []


# ============================================================ Consistency
def test_k1_latin_letter_in_name_found():
    res = check_consistency(rows_of(row(firstname="Tэмүүлэн")))
    assert [n for n, _ in res] == [2]
    assert any(w.startswith("K1") for _, w in res)


def test_k2_extra_space_in_name_found():
    res = check_consistency(rows_of(row(lastname="Номин  ")))
    assert [n for n, _ in res] == [2]
    assert any(w.startswith("K2") for _, w in res)


def test_k3_job_title_outside_list_found():
    res = check_consistency(rows_of(row(job_title="Директор")))
    assert [n for n, _ in res] == [2]
    assert res[0][1].startswith("K3")


def test_k4_education_wrong_case_found():
    res = check_consistency(rows_of(row(education="магистр")))
    assert [n for n, _ in res] == [2]
    assert res[0][1].startswith("K4")


def test_consistency_clean_row_not_flagged():
    assert check_consistency(rows_of(row())) == []


def test_consistency_mongolian_ue_oe_letters_allowed():
    # ү (U+04AF), ө (U+04E9) кирилл монгол үсэг — зөрчил биш
    assert check_consistency(rows_of(row(lastname="Мөнхзул", firstname="Пүрэв"))) == []


def test_consistency_hyphenated_name_allowed():
    assert check_consistency(rows_of(row(lastname="Бат-Эрдэнэ"))) == []


# ============================================================ Accuracy
def test_a1_unknown_unit_id_found():
    res = check_accuracy(rows_of(row(unit_id="U99")), UNITS)
    assert [n for n, _ in res] == [2]
    assert res[0][1].startswith("A1")


def test_a2_unit_name_mismatch_found():
    res = check_accuracy(rows_of(row(unit_id="U02")), UNITS)
    assert [n for n, _ in res] == [2]
    assert res[0][1].startswith("A2")


def test_accuracy_clean_row_not_flagged():
    assert check_accuracy(rows_of(row()), UNITS) == []


# ============================================================ Timeliness
def test_t1_stale_updated_at_found():
    res = check_timeliness(rows_of(row(updated_at="2023-11-11")))
    assert [n for n, _ in res] == [2]
    assert res[0][1].startswith("T1")


def test_timeliness_boundary_2024_09_01_is_not_stale():
    # зааг: updated_at < 2024-09-01 хуучирсан; тэнцүү бол хуучирсан биш
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_timeliness_clean_row_not_flagged():
    assert check_timeliness(rows_of(row())) == []


# ============================================================ k-anonymity
def test_k_anonymity_unique_combination_flagged():
    # хоёр мөр ижил (unit_id, job_title, education) тул k=2 — flag БИШ
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="s@example.edu"))
    assert k_anonymity(rows) == []


def test_k_anonymity_singleton_combination_flagged():
    # 2-р мөр нь job_title-оор ялгаатай → хоёр дахь хослол ганц (k=1)
    rows = rows_of(row(), row(staff_id="S10002", email="s@example.edu", job_title="Профессор"))
    assert k_anonymity(rows) == [2, 3]


def test_k_anonymity_shared_combination_not_flagged():
    rows = rows_of(row(), row(staff_id="S10002", email="s@example.edu"))  # ижил unit/job/edu
    assert k_anonymity(rows) == []
