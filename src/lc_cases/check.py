"""Rules for a documentary credit presentation, each tied to a UCP 600 article.

The rules paraphrase UCP 600 (ICC Publication No. 600); they do not reproduce its text.
Banks also apply international standard banking practice (ISBP), which this tool does not
encode. A finding here is a reason to look, not a bank's decision.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any


@dataclass(frozen=True)
class Credit:
    currency: str
    amount: float
    about: bool  # "about" or "approximately" applies to amount and quantity
    goods: str
    quantity: float | None
    quantity_in_units: bool  # quantity stated in packing units or individual items
    latest_shipment: date
    expiry: date
    presentation_days: int  # days after shipment allowed for presentation
    partial_shipments_allowed: bool
    insurance_percent: float | None  # None: the credit is silent


@dataclass(frozen=True)
class Presentation:
    presented: date
    shipment: date
    invoice_currency: str
    invoice_amount: float
    invoice_goods: str
    quantity: float | None
    partial: bool
    on_board_notation: bool
    bl_clauses: list[str]
    insurance_amount: float | None
    insurance_date: date | None
    cif_value: float | None


@dataclass(frozen=True)
class Finding:
    rule: str
    article: str
    message: str


DEFECT_WORDS = ("damaged", "torn", "wet", "stained", "broken", "insufficient packing", "defective")


def _norm(text: str) -> str:
    return " ".join(text.lower().split())


def check(c: Credit, p: Presentation) -> list[Finding]:
    out: list[Finding] = []
    if p.presented > c.expiry:
        out.append(Finding("LC-01", "6(e)", "Presented after the credit expired."))
    deadline = p.shipment + timedelta(days=c.presentation_days)
    if p.presented > deadline:
        out.append(
            Finding(
                "LC-02",
                "14(c)",
                f"Presented {(p.presented - p.shipment).days} days after shipment; "
                f"the limit is {c.presentation_days}.",
            )
        )
    if p.shipment > c.latest_shipment:
        out.append(Finding("LC-03", "credit terms", "Shipped after the latest shipment date."))
    if p.invoice_currency != c.currency:
        out.append(Finding("LC-04", "18(a)(iii)", "Invoice currency differs from the credit's."))
    ceiling = c.amount * (1.10 if c.about else 1.0)
    if p.invoice_amount > ceiling + 1e-9:
        out.append(
            Finding(
                "LC-05",
                "18(b), 30(a)",
                "The invoice exceeds what the credit allows; a bank may accept the invoice "
                "but will not pay more than the credit amount.",
            )
        )
    if c.quantity is not None and p.quantity is not None:
        tol = 0.10 if c.about else (0.0 if c.quantity_in_units else 0.05)
        low, high = c.quantity * (1 - tol), c.quantity * (1 + tol)
        if not (low - 1e-9 <= p.quantity <= high + 1e-9):
            out.append(
                Finding(
                    "LC-06",
                    "30(a), 30(b)",
                    f"Quantity {p.quantity:g} is outside the allowed range {low:g} to {high:g}.",
                )
            )
    if _norm(p.invoice_goods) != _norm(c.goods):
        out.append(
            Finding(
                "LC-07",
                "18(c)",
                "The invoice's goods description does not correspond with the credit's.",
            )
        )
    if p.partial and not c.partial_shipments_allowed:
        out.append(Finding("LC-08", "31", "Partial shipment, but the credit prohibits it."))
    if not p.on_board_notation:
        out.append(
            Finding("LC-09", "20(a)(ii)", "The bill of lading does not show shipment on board.")
        )
    bad = [cl for cl in p.bl_clauses if any(w in cl.lower() for w in DEFECT_WORDS)]
    if bad:
        out.append(Finding("LC-10", "27", f"The transport document is not clean: {bad[0]!r}."))
    if p.insurance_amount is not None and p.cif_value is not None:
        required = (c.insurance_percent or 110.0) / 100 * p.cif_value
        if p.insurance_amount + 1e-9 < required:
            out.append(
                Finding(
                    "LC-11",
                    "28(f)(ii)",
                    f"Insurance covers {p.insurance_amount:,.0f}; at least {required:,.0f} "
                    "is required.",
                )
            )
    if p.insurance_date is not None and p.insurance_date > p.shipment:
        out.append(Finding("LC-12", "28(e)", "Insurance is dated after shipment."))
    return out


def _d(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def from_dict(raw: dict[str, Any]) -> tuple[Credit, Presentation]:
    c, p = raw["credit"], raw["presentation"]
    credit = Credit(
        currency=c["currency"],
        amount=float(c["amount"]),
        about=bool(c.get("about", False)),
        goods=c["goods"],
        quantity=c.get("quantity"),
        quantity_in_units=bool(c.get("quantity_in_units", False)),
        latest_shipment=date.fromisoformat(c["latest_shipment"]),
        expiry=date.fromisoformat(c["expiry"]),
        presentation_days=int(c.get("presentation_days", 21)),
        partial_shipments_allowed=bool(c.get("partial_shipments_allowed", True)),
        insurance_percent=c.get("insurance_percent"),
    )
    pres = Presentation(
        presented=date.fromisoformat(p["presented"]),
        shipment=date.fromisoformat(p["shipment"]),
        invoice_currency=p["invoice_currency"],
        invoice_amount=float(p["invoice_amount"]),
        invoice_goods=p["invoice_goods"],
        quantity=p.get("quantity"),
        partial=bool(p.get("partial", False)),
        on_board_notation=bool(p.get("on_board_notation", True)),
        bl_clauses=list(p.get("bl_clauses", [])),
        insurance_amount=p.get("insurance_amount"),
        insurance_date=_d(p.get("insurance_date")),
        cif_value=p.get("cif_value"),
    )
    return credit, pres
