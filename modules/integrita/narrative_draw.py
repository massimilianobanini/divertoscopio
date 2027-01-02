"""Optional UNDE bridge for a dedicated pool and an authorized Journal.

No new RNG, ledger, disk persistence or cross-domain atomicity. The trusted
caller must supply current checkpoints, persist the draw state and the exact
prepared event before committing it, and disclose only permitted projections.
"""
import re
from .random_draw import MAX_POOL, draw, validate_state
from .engine import digest, require

PREFIX = 'unde:'
REASON = 'UNDE receipt sha256:'


def _key(value):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,48}', value) is not None,
            'invalid narrative draw identifier')
    return value


def _prefix(deck):
    return PREFIX + _key(deck) + ':'


def _reason(deck, record):
    return REASON + digest({'deck': deck, 'receipt': record})


def _reconcile(journal, state, deck):
    """Read private Journal history; reject missing/conflicting receipts before RNG."""
    pool, receipts = validate_state(state)
    # This bridge is explicitly without replacement; the generic RNG allows
    # reinsertion for other adapters. Validate the dedicated pool as a whole.
    used = set(pool)
    for eid, record in receipts.items():
        _key(eid)
        selected = set(record["selected"])
        require(not used.intersection(selected),
                "drawn item reappears in pool or another receipt: recover current checkpoint")
        used.update(selected)
        require(len(used) <= MAX_POOL, "dedicated pool exceeds original item limit")
    prefix = _prefix(deck)
    committed = set()
    for event in journal.snapshot()['data']['events']:
        if event['id'].startswith(prefix):
            eid = event['id'][len(prefix):]
            require(eid in receipts and event['reason'] == _reason(deck, receipts[eid])
                    and event['kind'] == 'adjudication' and event['actor'] is None
                    and event['owner'] is None,
                    'draw receipt missing or conflicting: recover current checkpoint')
            committed.add(eid)
    pending = set(receipts) - committed
    require(len(pending) <= 1, 'multiple pending draws: recover current checkpoint')
    return receipts, pending


def prepare_draw(journal, state, deck, event_id, count, *, authorized=False, consent=False):
    """Return the existing RNG receipt and new pool; no automatic commit or display."""
    require(authorized is True and consent is True, 'authorization/consent required')
    _key(event_id)
    _, pending = _reconcile(journal, state, deck)
    require(not pending or pending == {event_id}, 'finish or recover pending draw first')
    return draw(state, event_id, count, authorized=True, consent=True)


def prepare_effect(journal, state, deck, event_id, changes, *, authorized=False, consent=False):
    """Create the exact Journal event to persist BEFORE committing. No rule inference."""
    require(authorized is True and consent is True, 'authorization/consent required')
    _key(event_id)
    receipts, pending = _reconcile(journal, state, deck)
    require(pending == {event_id}, 'pending receipt required; recover original event on retry')
    import copy
    return {'id': _prefix(deck) + event_id, 'base': journal.revision,
            'kind': 'adjudication', 'actor': None, 'owner': None,
            'reason': _reason(deck, receipts[event_id]), 'changes': copy.deepcopy(changes)}


def commit_effect(journal, state, deck, event_id, event, *, authorized=False, consent=False):
    """Commit once or retry the exact persisted event using Journal authority."""
    require(authorized is True and consent is True, 'authorization/consent required')
    _key(event_id)
    receipts, pending = _reconcile(journal, state, deck)
    require(event_id in receipts and (not pending or pending == {event_id}),
            'draw receipt not reconciled')
    require(isinstance(event, dict) and event.get('id') == _prefix(deck) + event_id
            and event.get('reason') == _reason(deck, receipts[event_id])
            and event.get('kind') == 'adjudication' and event.get('actor') is None
            and event.get('owner') is None, 'effect does not match receipt')
    return journal.commit(event, authorized=True)
