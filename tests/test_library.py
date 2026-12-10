from datetime import date, timedelta

import pytest

from bookshelf.fees import MAX_FEE_CENTS, late_fee_cents
from bookshelf.library import Library, LibraryError
from bookshelf.models import Book, Member

TODAY = date(2026, 1, 1)


@pytest.fixture
def lib():
    lib = Library()
    lib.add_book(Book("9780000000001", "Dune", "Frank Herbert", copies=2))
    lib.add_member(Member("m1", "Asha", max_loans=2))
    lib.add_member(Member("m2", "Ravi"))
    return lib


def test_borrow_reduces_availability(lib):
    lib.borrow("m1", "9780000000001", TODAY)
    assert lib.available_copies("9780000000001") == 1


def test_no_copies_left(lib):
    lib.borrow("m1", "9780000000001", TODAY)
    lib.borrow("m2", "9780000000001", TODAY)
    with pytest.raises(LibraryError):
        lib.borrow("m2", "9780000000001", TODAY)


def test_loan_limit(lib):
    lib.add_book(Book("9780000000002", "Emma", "Jane Austen"))
    lib.add_book(Book("9780000000003", "Ulysses", "James Joyce"))
    lib.borrow("m1", "9780000000001", TODAY)
    lib.borrow("m1", "9780000000002", TODAY)
    with pytest.raises(LibraryError):
        lib.borrow("m1", "9780000000003", TODAY)


def test_return_on_time_is_free(lib):
    lib.borrow("m1", "9780000000001", TODAY)
    assert lib.return_book("m1", "9780000000001", TODAY + timedelta(days=14)) == 0
    assert lib.available_copies("9780000000001") == 2


def test_late_fee_is_capped():
    assert late_fee_cents(TODAY, TODAY + timedelta(days=2)) == 50
    assert late_fee_cents(TODAY, TODAY + timedelta(days=365)) == MAX_FEE_CENTS


def test_search_is_case_insensitive(lib):
    assert [b.title for b in lib.search("HERBERT")] == ["Dune"]
    assert lib.search("   ") == []


def test_renew_extends_due_date(lib):
    loan = lib.borrow("m1", "9780000000001", TODAY)
    renewed = lib.renew("m1", "9780000000001", TODAY + timedelta(days=10))
    assert renewed.due_on == TODAY + timedelta(days=24)
    assert renewed is loan
