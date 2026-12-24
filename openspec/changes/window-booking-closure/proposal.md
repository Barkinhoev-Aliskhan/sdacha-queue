# window-booking-closure — temporarily close booking on one window

> Proposal only, not implemented. **Blocked:** the scenario has no clause in the reglament edition
> in force (REG-QUEUE-2) and no owner decision (D-NN). No spec delta, contract or code exists until
> the owner approves the wording.

## Why

A teacher opens the schedule, selects one specific window and temporarily closes booking for it,
stating a reason. The window itself is not cancelled. A student still sees the window in the
schedule but cannot book its slots; the window has a separate visual state «Booking closed» and
shows the reason, distinct from a cancelled window, a taken slot and other booking prohibitions.
After the booking is reopened, the student can book available slots by the usual rules (§3).

Out of scope (from the task): bulk closing of windows, notifications, approvals, moving bookings.

This is the requested scenario, not an approved rule. The current reglament has no clause for it:
REG-QUEUE-2 §2.4 says booking opens right after publication and §2.5 covers only cancelling a
window; REG-QUEUE-3 is a draft with a waitlist, a 1-hour cancellation and no-show expiry, nothing
about closing booking. `docs/product/owner-decisions.md` has no decision on it. The reglament and
owner decisions are owner-only (AGENTS.md).

## Proposed wording for the owner (not in force)

> 2.6. A teacher may temporarily close booking on a window, stating a reason. The window is not
> cancelled; active bookings in it remain. While booking is closed, new bookings for the window's
> slots are impossible. The teacher may reopen booking; after that, free slots are booked by the
> usual rules (§3).

## Open questions for the owner

1. **Roles:** who may close and reopen — only a teacher (like cancelling a window, §2.5), or also
   the window's host assistant (§2.3)?
2. **Reason:** mandatory? Maximum length? Shown to the student (the scenario says the reason is
   shown) and to whom else? Does a missing reason fail with `REASON_REQUIRED` (§4.3) or a new code?
3. **Existing bookings:** do active bookings in the window stay `active` while booking is closed?
   Can the host still cancel them (§4.3) and mark attendance (§5.1)? Do no-show counters change? (The
   scenario says the window is not cancelled, so nothing should be cancelled.)
4. **Duration:** is closing manual until reopened, with no automatic reopening? The scenario says
   "temporarily" and "after reopening"; confirm there is no time-bounded closure.
5. **Contract shape:** a new `Window.status` value (`closed`) with a reason field, or separate
   fields (for example `bookingClosed` + `bookingClosedReason`)? What are the close and reopen
   operation ids and paths? Does the owner approve extending the 12 MVP operations in PRD §5?
6. **Refusal code and check order:** a new code (for example `WINDOW_BOOKING_CLOSED`) in `ErrorCode`,
   `Slot.blockReason` and `rules.booking_block`; where does it stand relative to `NO_SHOW_LIMIT`,
   `WINDOW_CANCELLED`, `SLOT_TAKEN` and `TOO_LATE`? What do `Slot.bookable` / `blockReason` show for
   each viewer (student, assistant, teacher)?
7. **Visibility and day schedule:** the student sees the window with its slots and the closed state;
   what do `listWindows` and `getDaySchedule` return for a closed window? Is the day schedule still
   available to the host and a teacher as before?
8. **Design state:** the new state must be distinct from `Window.status = cancelled`, `taken` and
   the 2-hour `closed` state (`TOO_LATE`) and must show the reason
   (`design/state-map.md`, section 5, item 4; `design/DESIGN.md`).

## Impact (after the owner approves a rule)

- Reglament clause (e.g. §2.6) or D-NN in `docs/product/owner-decisions.md`;
- `openspec/changes/window-booking-closure/specs/` spec delta (windows, booking) with
  given → when → then scenarios and boundary/refusal cases;
- `api/openapi.yaml` + version bump, `docs/product/PRD.md` §5–§6, `docs/help/`;
- `design/state-map.md` rows and a distinct variant, then `frontend/src/view.ts` and mockups;
- `backend/app/rules.py`, `service.py`, `db.py`, generated models and client, tests;
- `docs/process/WORKFLOW.md` is followed; all checks from `AGENTS.md`.
