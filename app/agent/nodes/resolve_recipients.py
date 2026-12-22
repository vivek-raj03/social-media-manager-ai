import re
from pathlib import Path
import pandas as pd

from app.agent.state import AgentState, GateResult
from app.core.config import settings
from app.services.recipient_store import save_list

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
PREVIEW_SIZE = 3
EMAIL_COLUMN_MIN_MATCH = 0.6   # share of cells that must look like emails
MAX_ROWS_READ = 10_000         # never load an unbounded file


def _mask_email(email: str) -> str:
    local, _, domain = email.partition("@")
    return f"{local[:1]}***@{domain}"


def _fail(reason: str) -> dict:
    return {
        "recipient_check": GateResult(status="failed", failed_type="hard_fail", reason=reason)
    }


# ---------- reading the file ----------
def _find_file(file_id: str) -> Path:
    # file_id comes from our upload endpoint, but never trust it inside a path
    if not file_id.replace("-", "").isalnum():
        raise ValueError("Invalid file id")
    matches = list(Path(settings.upload_dir).glob(f"{file_id}.*"))
    if not matches:
        raise FileNotFoundError("Recipient file not found")
    return matches[0]


def _read_table(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path, dtype=str, keep_default_na=False, nrows=MAX_ROWS_READ)
    if suffix in (".xlsx", ".xls"):
        return pd.read_excel(path, dtype=str, keep_default_na=False, nrows=MAX_ROWS_READ)
    raise ValueError("Unsupported file type. Use .xlsx or .csv")


# ---------- finding columns ----------
def _find_email_column(df: pd.DataFrame) -> str | None:
    # 1. by header name
    for col in df.columns:
        if "mail" in str(col).lower():
            return col
    # 2. by content: the column where most cells look like emails
    best_col, best_share = None, 0.0
    for col in df.columns:
        cells = df[col].astype(str).str.strip()
        if len(cells) == 0:
            continue
        share = cells.str.match(EMAIL_RE).mean()
        if share > best_share:
            best_col, best_share = col, share
    return best_col if best_share >= EMAIL_COLUMN_MIN_MATCH else None


def _find_column(df: pd.DataFrame, keywords: tuple[str, ...]) -> str | None:
    for col in df.columns:
        name = str(col).lower().replace("_", " ").strip()
        if any(k in name for k in keywords):
            return col
    return None


# ---------- building the clean list ----------
def _rows_from_sheet(df: pd.DataFrame) -> tuple[list[dict], str | None]:
    email_col = _find_email_column(df)
    if email_col is None:
        return [], "No email column found in the file."

    first_col = _find_column(df, ("first name", "firstname", "first"))
    full_col = _find_column(df, ("full name", "fullname", "name"))

    rows = []
    for _, row in df.iterrows():
        full = str(row[full_col]).strip() if full_col else ""
        first = str(row[first_col]).strip() if first_col else (full.split(" ")[0] if full else "")
        rows.append({
            "email": str(row[email_col]).strip(),
            "first_name": first,
            "full_name": full or first,
        })
    return rows, None


def _clean(rows: list[dict]) -> list[dict]:
    seen, clean = set(), []
    for r in rows:
        email = r["email"].lower()
        if not EMAIL_RE.match(email) or email in seen:
            continue
        seen.add(email)
        clean.append({**r, "email": email})
    return clean


# ---------- the node ----------
def resolve_recipients(state: AgentState) -> dict:
    """Plain Python. Turns typed addresses and/or an uploaded sheet into one
    cleaned list, stores it, and puts only a reference in state."""
    if "email" not in state["platforms"]:
        return {}

    rows: list[dict] = []

    file_id = state.get("recipient_file_id")
    if file_id:
        try:
            df = _read_table(_find_file(file_id))
        except Exception as e:
            return _fail(f"Could not read the recipient file: {e}")
        sheet_rows, error = _rows_from_sheet(df)
        if error:
            return _fail(error)
        rows.extend(sheet_rows)

    for address in state.get("typed_recipients", []):
        rows.append({"email": address.strip(), "first_name": "", "full_name": ""})

    clean = _clean(rows)

    if not clean:
        return _fail("No valid email addresses found.")
    if len(clean) > settings.max_recipients_per_send:
        return _fail(
            f"{len(clean)} recipients is over the limit of "
            f"{settings.max_recipients_per_send} per send."
        )

    list_id = save_list(state["user_id"], clean)
    return {
        "recipient_list_id": list_id,
        "recipient_count": len(clean),
        "recipient_preview": [_mask_email(r["email"]) for r in clean[:PREVIEW_SIZE]],
        "recipient_check": GateResult(status="ok"),
    }