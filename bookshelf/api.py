from __future__ import annotations

from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from bookshelf.library import Library, LibraryError
from bookshelf.models import Book, Member

app = FastAPI(title="Bookshelf")
library = Library()


class BookIn(BaseModel):
    isbn: str = Field(min_length=10, max_length=13)
    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    copies: int = Field(default=1, ge=1)


class MemberIn(BaseModel):
    member_id: str = Field(min_length=1)
    name: str = Field(min_length=1)


class LoanIn(BaseModel):
    member_id: str
    isbn: str


def _fail(exc: LibraryError) -> HTTPException:
    return HTTPException(status_code=400, detail=str(exc))


@app.post("/books", status_code=201)
def add_book(body: BookIn) -> dict:
    try:
        library.add_book(Book(**body.model_dump()))
    except LibraryError as exc:
        raise _fail(exc) from exc
    return {"isbn": body.isbn, "available": library.available_copies(body.isbn)}


@app.post("/members", status_code=201)
def add_member(body: MemberIn) -> dict:
    try:
        library.add_member(Member(**body.model_dump()))
    except LibraryError as exc:
        raise _fail(exc) from exc
    return {"member_id": body.member_id}


@app.get("/books/search")
def search(q: str) -> list[dict]:
    return [vars(b) for b in library.search(q)]


@app.post("/loans", status_code=201)
def borrow(body: LoanIn) -> dict:
    try:
        loan = library.borrow(body.member_id, body.isbn, date.today())
    except LibraryError as exc:
        raise _fail(exc) from exc
    return {"isbn": loan.isbn, "due_on": loan.due_on.isoformat()}


@app.post("/returns")
def return_book(body: LoanIn) -> dict:
    try:
        fee = library.return_book(body.member_id, body.isbn, date.today())
    except LibraryError as exc:
        raise _fail(exc) from exc
    return {"late_fee_cents": fee}
