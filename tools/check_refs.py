#!/usr/bin/env python3
"""Traceability check: reglament → specs → contract → PRD and design map.

Checks:
1. every §N.M reference in the specs, the PRD, the contract, the design state map, DESIGN.md,
   AGENTS.md and the project skills points to an existing clause of the reglament edition in force;
2. every OpenSpec requirement references a reglament clause or an owner decision (D-NN); every
   D-NN mentioned anywhere in those files exists in docs/product/owner-decisions.md;
3. every error code from ErrorCode in the contract is mapped to a reglament clause or marked as
   technical (the table in the ErrorCode description);
4. every error code mentioned in the specs exists in the contract, and vice versa — every
   non-technical contract code is covered by at least one scenario;
5. every error code has a row in design/state-map.md (an error or visible state cannot reach the
   UI without a variant and text);
6. the MVP operation list in docs/product/PRD.md §5 matches the paths and methods of
   api/openapi.yaml — a new operation needs an explicit PRD scope decision.

Run: python3 tools/check_refs.py  (standard library only)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.reglament import active_text, points  # noqa: E402

SPECS = sorted((ROOT / "openspec" / "specs").glob("*/spec.md"))
CONTRACT = ROOT / "api" / "openapi.yaml"
PRD = ROOT / "docs" / "product" / "PRD.md"
DECISIONS = ROOT / "docs" / "product" / "owner-decisions.md"
STATE_MAP = ROOT / "design" / "state-map.md"
DESIGN = ROOT / "design" / "DESIGN.md"
AGENTS = ROOT / "AGENTS.md"
SKILLS = sorted((ROOT / ".skills").glob("*/SKILL.md"))
REF_FILES = [*SPECS, PRD, CONTRACT, STATE_MAP, DESIGN, AGENTS, *SKILLS]



def cited(text: str) -> set[str]:
    out = set()
    for m in re.finditer(r"§\s?(\d+(?:\.\d+)?)(?:\s?[–-]\s?(\d+(?:\.\d+)?))?", text):
        a, b = m.group(1), m.group(2)
        out.add(a)
        if b and "." in a and "." in b and a.split(".")[0] == b.split(".")[0]:
            for i in range(int(a.split(".")[1]), int(b.split(".")[1]) + 1):
                out.add(f"{a.split('.')[0]}.{i}")
        elif b:
            out.add(b)
    return out


def contract_operations(text: str) -> set[str]:
    """``METHOD /api/path`` for every operation under ``paths:``."""
    ops: set[str] = set()
    in_paths = False
    current: str | None = None
    for line in text.splitlines():
        if line and not line[0].isspace():
            in_paths = line.startswith("paths:")
            current = None
            continue
        if not in_paths:
            continue
        m = re.match(r"^  (/api/\S+):\s*$", line)
        if m:
            current = m.group(1)
            continue
        if re.match(r"^  \S", line):
            current = None
            continue
        m = re.match(r"^    (get|post|put|delete|patch):\s*$", line)
        if m and current:
            ops.add(f"{m.group(1).upper()} {current}")
    return ops


def prd_operations(text: str) -> set[str]:
    """Operations listed in the «API operations» section of the PRD."""
    section = re.search(r"^##\s+5\.\s+API operations\b(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if section is None:
        return set()
    return {
        f"{method.upper()} {path}"
        for method, path in re.findall(r"`(GET|POST|PUT|PATCH|DELETE)\s+(/api/[^`\s]+)`", section.group(1))
    }


def main() -> int:
    reg_id, reg_text = active_text()
    valid = points(reg_text)
    decisions_text = DECISIONS.read_text(encoding="utf-8")
    decisions = set(re.findall(r"\|\s*(D-\d+)\s*\|", decisions_text)) | set(
        re.findall(r"^\s*-\s+\*\*(D-\d+)\.", decisions_text, re.M)
    )
    errors: list[str] = []

    contract = CONTRACT.read_text(encoding="utf-8")
    for path in REF_FILES:
        text = path.read_text(encoding="utf-8")
        for ref in sorted(cited(text) - valid):
            errors.append(f"{path.relative_to(ROOT)}: §{ref} is not in {reg_id}")
        for decision in sorted(set(re.findall(r"\bD-\d+\b", text)) - decisions):
            errors.append(f"{path.relative_to(ROOT)}: {decision} is not in docs/product/owner-decisions.md")

    spec_codes: set[str] = set()
    for spec in SPECS:
        text = spec.read_text(encoding="utf-8")
        spec_codes |= set(re.findall(r"`\d{3} ([A-Z_]+)`", text))
        for block in re.split(r"^### Requirement: ", text, flags=re.M)[1:]:
            title, body = block.split("\n", 1)
            head = body.split("#### Scenario")[0]
            refs = re.findall(r"D-\d+", head)
            if not cited(head) and not refs:
                errors.append(f"{spec.relative_to(ROOT)}: requirement «{title}» has no reglament reference")
            for d in refs:
                if d not in decisions:
                    errors.append(f"{spec.relative_to(ROOT)}: «{title}» references a missing {d}")

    enum = re.search(r"ErrorCode:\n(?:.*\n)*?\s+enum:\n((?:\s+- [A-Z_]+\n)+)", contract)
    codes = re.findall(r"- ([A-Z_]+)", enum.group(1)) if enum else []
    mapping = dict(re.findall(r"-\s+([A-Z_]+):\s*(.+)", contract))
    technical = {c for c, v in mapping.items() if v.strip() == "technical"}
    for code in codes:
        if code not in mapping:
            errors.append(f"api/openapi.yaml: code {code} is not mapped to a reglament clause")
        elif code not in technical and not cited(mapping[code]) and not re.search(r"D-\d+", mapping[code]):
            errors.append(f"api/openapi.yaml: code {code}: «{mapping[code]}» — no § reference")
    for code in sorted(spec_codes - set(codes)):
        errors.append(f"openspec: code {code} is in a scenario but not in the contract")
    for code in sorted(set(codes) - technical - spec_codes):
        errors.append(f"api/openapi.yaml: code {code} is not covered by any OpenSpec scenario")
    state_map = STATE_MAP.read_text(encoding="utf-8")
    for code in codes:
        if not re.search(rf"\b{code}\b", state_map):
            errors.append(f"design/state-map.md: error code {code} has no row (component variant and text)")

    contract_ops = contract_operations(contract)
    prd_ops = prd_operations(PRD.read_text(encoding="utf-8"))
    for op in sorted(contract_ops - prd_ops):
        errors.append(
            f"api/openapi.yaml: operation {op} is not listed in docs/product/PRD.md §5 «API operations» "
            "— a new operation needs a PRD scope decision"
        )
    for op in sorted(prd_ops - contract_ops):
        errors.append(f"docs/product/PRD.md: operation {op} is not in api/openapi.yaml")

    for e in errors:
        print("ERROR:", e)
    print(f"{reg_id}: clauses {len(valid)}; specs {len(SPECS)}; error codes {len(codes)}; "
          f"trace errors {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
