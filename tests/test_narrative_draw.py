import copy
import pathlib
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from modules.integrita.engine import Journal
from modules.integrita.narrative_draw import prepare_draw, prepare_effect, commit_effect


class NarrativeDraw(unittest.TestCase):
    def setUp(self):
        self.j = Journal('original-campaign', 'original-rules', {'a': {'owner': 'one', 'label': 'A', 'resources': {'energy': {'value': 5, 'max': 5}}}})
        self.p = {'pool': ['place', 'object', 'event', 'person'], 'events': {}}
        self.kw = {'authorized': True, 'consent': True}
        self.changes = [{'op': 'resource', 'actor': 'a', 'key': 'energy', 'delta': -1}]

    def prepare(self):
        return prepare_draw(self.j, self.p, 'deck', 'd1', 2, **self.kw)

    def complete(self):
        out = self.prepare()
        event = prepare_effect(self.j, out['state'], 'deck', 'd1', self.changes, **self.kw)
        commit_effect(self.j, out['state'], 'deck', 'd1', event, **self.kw)
        return out, event

    def test_retry_after_draw_and_commit(self):
        out = self.prepare()
        self.j = Journal.restore(self.j.snapshot())
        with patch('modules.integrita.random_draw.secrets.randbelow', side_effect=AssertionError('unexpected RNG')):
            r = prepare_draw(self.j, out['state'], 'deck', 'd1', 2, **self.kw)
        self.assertEqual(r['record'], out['record'])
        e = prepare_effect(self.j, r['state'], 'deck', 'd1', self.changes, **self.kw)
        commit_effect(self.j, r['state'], 'deck', 'd1', e, **self.kw)
        self.j = Journal.restore(self.j.snapshot())
        before = self.j.snapshot()
        self.assertTrue(commit_effect(self.j, r['state'], 'deck', 'd1', e, **self.kw)['duplicate'])
        self.assertEqual(self.j.snapshot(), before)
        self.assertEqual(self.j.player_view('one')['actors']['a']['resources']['energy']['value'], 4)

    def test_stale_pool_blocks_same_and_new_draw_before_rng(self):
        self.complete()
        self.j = Journal.restore(self.j.snapshot())
        with patch('modules.integrita.random_draw.secrets.randbelow', side_effect=AssertionError('unexpected RNG')) as rng:
            for eid in ['d1', 'd2']:
                with self.assertRaisesRegex(ValueError, 'receipt missing'):
                    prepare_draw(self.j, self.p, 'deck', eid, 1, **self.kw)
            self.assertEqual(rng.call_count, 0)

    def test_changed_receipt_blocks_before_rng(self):
        out, _ = self.complete()
        changed = copy.deepcopy(out['state'])
        changed['events']['d1']['selected'].reverse()
        with patch('modules.integrita.random_draw.secrets.randbelow', side_effect=AssertionError('unexpected RNG')):
            with self.assertRaisesRegex(ValueError, 'conflicting'):
                prepare_draw(self.j, changed, 'deck', 'd2', 1, **self.kw)

    def test_pending_blocks_new_draw(self):
        out = self.prepare()
        with patch('modules.integrita.random_draw.secrets.randbelow', side_effect=AssertionError('unexpected RNG')):
            with self.assertRaisesRegex(ValueError, 'pending'):
                prepare_draw(self.j, out['state'], 'deck', 'd2', 1, **self.kw)

    def test_changed_event_rejected_and_no_mutation(self):
        out, e = self.complete()
        before = self.j.snapshot()
        e['changes'][0]['delta'] = -2
        with self.assertRaises(ValueError):
            commit_effect(self.j, out['state'], 'deck', 'd1', e, **self.kw)
        self.assertEqual(self.j.snapshot(), before)

    def test_consent_and_no_mutation(self):
        p = copy.deepcopy(self.p)
        before = self.j.snapshot()
        with patch('modules.integrita.random_draw.secrets.randbelow', side_effect=AssertionError('unexpected RNG')):
            with self.assertRaises(ValueError):
                prepare_draw(self.j, self.p, 'deck', 'd1', 2, authorized=True)
        out = self.prepare()
        self.assertEqual(self.p, p)
        self.assertEqual(self.j.snapshot(), before)
        self.assertEqual(len(out['state']['pool']), 2)

    def test_next_draw_after_commit(self):
        out, _ = self.complete()
        r = prepare_draw(self.j, out['state'], 'deck', 'd2', 2, **self.kw)
        self.assertEqual(r['state']['pool'], [])
        self.assertEqual(set(out['record']['selected']) & set(r['record']['selected']), set())

    def test_wrong_deck_or_event_reason_rejected(self):
        out = self.prepare()
        e = prepare_effect(self.j, out['state'], 'deck', 'd1', self.changes, **self.kw)
        before = self.j.snapshot()
        with self.assertRaises(ValueError):
            commit_effect(self.j, out['state'], 'other', 'd1', e, **self.kw)
        self.assertEqual(self.j.snapshot(), before)

    def test_reinserted_committed_item_blocked_before_rng(self):
        out, _ = self.complete()
        bad = copy.deepcopy(out['state'])
        bad['pool'].append(out['record']['selected'][0])
        with patch('modules.integrita.random_draw.secrets.randbelow', side_effect=AssertionError('unexpected RNG')) as rng:
            with self.assertRaises(ValueError):
                prepare_draw(self.j, bad, 'deck', 'd2', 1, **self.kw)
            self.assertEqual(rng.call_count, 0)

    def test_overlapping_pending_and_committed_receipts_blocked(self):
        out, _ = self.complete()
        bad = copy.deepcopy(out['state'])
        bad['events']['d2'] = {'id':'d2','count':1,'selected':[out['record']['selected'][0]],'source':'OS_RANDOM'}
        before = self.j.snapshot()
        with self.assertRaises(ValueError):
            prepare_effect(self.j, bad, 'deck', 'd2', self.changes, **self.kw)
        self.assertEqual(self.j.snapshot(), before)

    def test_pool_and_receipts_total_limit(self):
        out, _ = self.complete()
        bad = copy.deepcopy(out['state'])
        bad['pool'] = ['new'+str(i) for i in range(512)]
        with patch('modules.integrita.random_draw.secrets.randbelow', side_effect=AssertionError('unexpected RNG')) as rng:
            with self.assertRaises(ValueError):
                prepare_draw(self.j, bad, 'deck', 'd2', 1, **self.kw)
            self.assertEqual(rng.call_count, 0)

    def test_pending_reinserted_item_blocks_effect_and_draw_retry(self):
        out = self.prepare()
        bad = copy.deepcopy(out['state'])
        bad['pool'].append(out['record']['selected'][0])
        with self.assertRaises(ValueError):
            prepare_effect(self.j, bad, 'deck', 'd1', self.changes, **self.kw)
        with self.assertRaises(ValueError):
            prepare_draw(self.j, bad, 'deck', 'd1', 2, **self.kw)

    def test_reserved_event_wrong_kind_rejected(self):
        out = self.prepare()
        e = prepare_effect(self.j, out['state'], 'deck', 'd1', self.changes, **self.kw)
        e['kind']='correction'
        self.j.commit(e, authorized=True)
        with patch('modules.integrita.random_draw.secrets.randbelow', side_effect=AssertionError('unexpected RNG')) as rng:
            with self.assertRaises(ValueError):
                prepare_draw(self.j, out['state'], 'deck', 'd2', 1, **self.kw)
            self.assertEqual(rng.call_count, 0)

    def test_unrelated_journal_event_preserves_pending_revision_guard(self):
        out = self.prepare()
        e = prepare_effect(self.j, out['state'], 'deck', 'd1', self.changes, **self.kw)
        self.j.commit(dict(e, id='unrelated',reason='other action'),authorized=True)
        before = self.j.snapshot()
        with self.assertRaises(ValueError):
            commit_effect(self.j,out['state'],'deck','d1',e,**self.kw)
        self.assertEqual(before,self.j.snapshot())
