"""Parse transaction receipts and expose gas usage and log counts."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


class ReceiptError(ValueError):
    """Raised when a receipt record cannot be interpreted."""


@dataclass(frozen=True)
class Receipt:
    tx_hash: str
    status: int
    gas_used: int
    block_number: int
    log_count: int

    @property
    def failed(self) -> bool:
        return self.status == 0

    @property
    def short_hash(self) -> str:
        return self.tx_hash[:10] if self.tx_hash else "unknown"


def _as_int(value: Any, label: str) -> int:
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value, 16) if value.lower().startswith("0x") else int(value, 10)
        except ValueError as exc:
            raise ReceiptError(f"{label} is not a number: {value!r}") from exc
    raise ReceiptError(f"{label} must be int or numeric string")


def _as_status(value: Any) -> int:
    status = _as_int(value, "status")
    if status not in (0, 1):
        raise ReceiptError(f"status out of range: {status}")
    return status


def _as_logs(value: Any) -> list:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ReceiptError("logs must be a list")
    return value


def parse_receipt(record: dict) -> Receipt:
    if not isinstance(record, dict):
        raise ReceiptError("receipt entry must be an object")
    tx_hash = record.get("transactionHash") or record.get("hash") or ""
    return Receipt(
        tx_hash=str(tx_hash),
        status=_as_status(record.get("status", 1)),
        gas_used=_as_int(record.get("gasUsed", 0), "gasUsed"),
        block_number=_as_int(record.get("blockNumber", 0), "blockNumber"),
        log_count=len(_as_logs(record.get("logs"))),
    )


def load_receipts(path: Path) -> list[Receipt]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        raw = raw.get("receipts", [])
    if not isinstance(raw, list):
        raise ReceiptError("top level JSON must be a list or an object with receipts")
    return [parse_receipt(item) for item in raw]


def select(receipts: Iterable[Receipt], failed_only: bool = False) -> list[Receipt]:
    items = list(receipts)
    if failed_only:
        return [item for item in items if item.failed]
    return items


def totals(receipts: Iterable[Receipt]) -> dict:
    items = list(receipts)
    return {
        "count": len(items),
        "failed": sum(1 for item in items if item.failed),
        "gas_used": sum(item.gas_used for item in items),
        "logs": sum(item.log_count for item in items),
    }


def format_row(receipt: Receipt) -> str:
    state = "FAIL" if receipt.failed else "OK"
    return (
        f"{receipt.short_hash:<12} {state:<5} "
        f"gas={receipt.gas_used:<9} logs={receipt.log_count:<3} block={receipt.block_number}"
    )
