## 0. Owner decision (blocking)
- [ ] 0.1 Approve the reglament clause text (e.g. §2.6) or an owner decision D-NN and answer the
      open questions in `proposal.md`
- [ ] 0.2 The owner records the clause in `docs/reglament/` or the decision in
      `docs/product/owner-decisions.md` (an agent does not edit these files)

## 1. Specification and design
- [ ] 1.1 Spec delta in `openspec/changes/window-booking-closure/specs/` (windows and booking),
      every requirement references the new clause or D-NN
- [ ] 1.2 `design/state-map.md`: a row for the new window closure state, distinct from cancelled,
      taken and `TOO_LATE` (`closed`), with the reason and texts; update `design/DESIGN.md` and the
      mockups

## 2. Contract and product scope
- [ ] 2.1 `docs/product/PRD.md` §5–§6: the operation list and scope decision
- [ ] 2.2 `api/openapi.yaml`: close/reopen operations, fields, reason, new refusal code, check order
      in the descriptions; bump `info.version`; regenerate models and client

## 3. Backend
- [ ] 3.1 Red scenario tests for the spec delta first
- [ ] 3.2 `backend/app/rules.py` (one decision function used by both POST and GET flags),
      `service.py`, `db.py`; boundary tests in `test_boundaries.py` for the new code order

## 4. Frontend
- [ ] 4.1 `frontend/src/view.ts` + `view.test.ts` rows from the state map, a distinct variant
- [ ] 4.2 e2e: close a window, student sees the closed state and reason, cannot book; reopen, can book

## 5. Checks
- [ ] 5.1 All commands from `AGENTS.md` pass; no production code in the scenario-preparation PR
