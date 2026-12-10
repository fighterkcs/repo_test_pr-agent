from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    copies: int = 1


@dataclass
class Loan:
    isbn: str
    member_id: str
    borrowed_on: date
    due_on: date
    returned_on: date | None = None
    renewals: int = 0

    @property
    def is_open(self) -> bool:
        return self.returned_on is None


@dataclass
class Member:
    member_id: str
    name: str
    max_loans: int = 3
    loans: list[Loan] = field(default_factory=list)

    def open_loans(self) -> list[Loan]:
        return [loan for loan in self.loans if loan.is_open]
