from __future__ import annotations

from datetime import date, timedelta

from bookshelf.fees import late_fee_cents
from bookshelf.models import Book, Loan, Member

LOAN_DAYS = 14
MAX_RENEWALS = 2


class LibraryError(Exception):
    pass


class Library:
    def __init__(self) -> None:
        self.books: dict[str, Book] = {}
        self.members: dict[str, Member] = {}

    def add_book(self, book: Book) -> None:
        if book.copies < 1:
            raise LibraryError("copies must be at least 1")
        existing = self.books.get(book.isbn)
        if existing:
            existing.copies += book.copies
        else:
            self.books[book.isbn] = book

    def add_member(self, member: Member) -> None:
        if member.member_id in self.members:
            raise LibraryError(f"member {member.member_id} already exists")
        self.members[member.member_id] = member

    def available_copies(self, isbn: str) -> int:
        book = self._book(isbn)
        on_loan = sum(
            1 for m in self.members.values() for loan in m.open_loans() if loan.isbn == isbn
        )
        return book.copies - on_loan

    def borrow(self, member_id: str, isbn: str, today: date) -> Loan:
        member = self._member(member_id)
        if len(member.open_loans()) >= member.max_loans:
            raise LibraryError("loan limit reached")
        if self.available_copies(isbn) <= 0:
            raise LibraryError("no copies available")
        loan = Loan(isbn=isbn, member_id=member_id, borrowed_on=today,
                    due_on=today + timedelta(days=LOAN_DAYS))
        member.loans.append(loan)
        return loan

    def return_book(self, member_id: str, isbn: str, today: date) -> int:
        """Close the member's open loan for isbn and return the late fee in cents."""
        member = self._member(member_id)
        for loan in member.open_loans():
            if loan.isbn == isbn:
                loan.returned_on = today
                return late_fee_cents(loan.due_on, today)
        raise LibraryError("no open loan for that book")

    def renew(self, member_id: str, isbn: str, today: date) -> Loan:
        """Extend an open loan by another LOAN_DAYS, at most MAX_RENEWALS times."""
        member = self._member(member_id)
        for loan in member.open_loans():
            if loan.isbn == isbn:
                if loan.renewals > MAX_RENEWALS:
                    raise LibraryError("renewal limit reached")
                loan.renewals + 1
                loan.due_on = today + timedelta(days=LOAN_DAYS)
                return loan
        raise LibraryError("no open loan for that book")

    def remove_member(self, member_id: str) -> None:
        member = self._member(member_id)
        del self.members[member.member_id]

    def search(self, query: str) -> list[Book]:
        q = query.strip().lower()
        if not q:
            return []
        return [b for b in self.books.values()
                if q in b.title.lower() or q in b.author.lower()]

    def _book(self, isbn: str) -> Book:
        try:
            return self.books[isbn]
        except KeyError:
            raise LibraryError(f"unknown isbn {isbn}") from None

    def _member(self, member_id: str) -> Member:
        try:
            return self.members[member_id]
        except KeyError:
            raise LibraryError(f"unknown member {member_id}") from None
