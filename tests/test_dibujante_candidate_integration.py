import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import candidate_integration as ci


class IntegrationTests(unittest.TestCase):
    def test_defaults_do_not_enable_marks_or_comedy(self):
        r = ci.resolve_request(illustration='doodle')
        self.assertEqual(r['technical_contract'], 'boceto-regions')
        self.assertFalse(r['marks_enabled'])
        self.assertFalse(r['humor_requested'])
        self.assertEqual(r['format_request'], '1:1')
        self.assertEqual(r['styles']['variant'], 'basic')
        self.assertEqual(r['artistic_direction'], 'docs/dibujante-bocetos/doodle-v2.1.md')

    def test_independent_axes(self):
        for variant in ['basic', 'advanced']:
            for coloring in ['color-plano', 'cel-shading']:
                r = ci.resolve_request(illustration='anime', variant=variant, mode='ilustracion-color', coloring=coloring, format_request='16:9')
                self.assertEqual(r['styles']['variant'], variant)
                self.assertEqual(r['styles']['coloring']['id'], coloring)
                self.assertEqual(r['format_request'], '16:9')
                self.assertIsNone(r['artistic_direction'])
                self.assertEqual(r['eye_representation'], 'color-pupils')

    def test_mode_conflict(self):
        with self.assertRaises(ValueError):
            ci.resolve_request(mode='boceto', coloring='color-plano')

    def test_marks_require_explicit_scope_and_features(self):
        with self.assertRaises(ValueError):
            ci.resolve_request(eye_representation='dot-eyes')
        r = ci.resolve_request(eye_representation='dot-eyes', mark_authorization='Owner: this commission only', marks=['two dot eyes'])
        self.assertTrue(r['marks_enabled'])
        self.assertEqual(r['technical_contract'], 'boceto-mark-v21')

    def test_color_does_not_inherit_marks(self):
        with self.assertRaises(ValueError):
            ci.resolve_request(mode='ilustracion-color', coloring='color-plano', eye_representation='dot-eyes', mark_authorization='scope', marks=['eyes'])

    def test_wrong_eye_contract(self):
        with self.assertRaises(ValueError):
            ci.resolve_request(eye_representation='color-pupils')

    def test_not_original_rejected(self):
        for op in ['recolor', 'photo']:
            with self.assertRaises(ValueError):
                ci.resolve_request(operation=op)

    def record(self, **kwargs):
        resolved = ci.resolve_request(**kwargs)
        obs = [{'id':k, 'condition':True, 'disposition':'represented', 'source_locator':'test', 'text':k, 'clause_ids':['c1']} for k in resolved['required_obligations']]
        return {'resolution':resolved, 'artistic_decisions':{'pose':'fixed'}, 'user_requirements':['fixed pose'], 'clauses':[{'id':'c1','text':'A specific visual prompt.', 'source_ids':[o['id'] for o in obs]}], 'obligations':obs, 'payload':{'prompt':'A specific visual prompt.','transparent_background':False}, 'semantic_review':{'status':'reviewed','notes':'Documentary test fixture only, no artistic claim'}, 'unverified_capabilities':['generation'], 'conflicts':[]}

    def test_record_and_payload(self):
        self.assertTrue(ci.check_record(self.record())['ok'])

    def test_missing_technical_obligation(self):
        r = self.record(); r['obligations'].pop()
        self.assertFalse(ci.check_record(r)['ok'])

    def test_unsupported_parameter(self):
        for param in ['size','seed','model','quality','format','referenced_image_paths']:
            r = self.record(); r['payload'][param]='invented'
            self.assertFalse(ci.check_record(r)['ok'])

    def test_orphan_and_prompt_drift(self):
        r = self.record(); r['payload']['prompt']='changed'
        self.assertFalse(ci.check_record(r)['ok'])
        r = self.record(); r['clauses'][0]['source_ids'].append('missing')
        self.assertFalse(ci.check_record(r)['ok'])

    def test_no_semantic_proof_from_coverage(self):
        r = self.record(); r['semantic_review']['status']='pending'
        self.assertFalse(ci.check_record(r)['ok'])

    def test_numeric_boolean_cannot_hide_empty_prompt(self):
        r = self.record(); r['clauses']=[]; r['payload']['prompt']=''
        for o in r['obligations']:
            o.update(condition=1, clause_ids=[])
        self.assertFalse(ci.check_record(r)['ok'])

    def test_visual_obligations_cannot_be_agent_only(self):
        r = self.record(); r['clauses']=[]; r['payload']['prompt']=''
        for o in r['obligations']:
            o.update(disposition='agent_only', reason='execution', clause_ids=[])
        self.assertFalse(ci.check_record(r)['ok'])

    def test_edges_must_be_reciprocal(self):
        r = self.record(); r['clauses'][0]['source_ids']=['user']
        self.assertFalse(ci.check_record(r)['ok'])

    def test_inactive_obligation_requires_reason(self):
        r = self.record(); r['obligations'][0].update(condition=False, disposition='represented', clause_ids=[])
        self.assertFalse(ci.check_record(r)['ok'])

    def test_invariants_cannot_be_switched_off(self):
        r = self.record()
        for o in r['obligations']:
            if o['id'] != 'user':
                o.update(condition=False, disposition='inapplicable', reason='Not applicable', clause_ids=[])
        r['clauses'][0]['source_ids']=['user']
        self.assertFalse(ci.check_record(r)['ok'])

    def omit(self, record, obligation):
        record['obligations'] = [o for o in record['obligations'] if o['id'] != obligation]
        for clause in record['clauses']:
            clause['source_ids'] = [oid for oid in clause['source_ids'] if oid != obligation]

    def test_mark_permission_cannot_remove_visibility(self):
        r = self.record(eye_representation='dot-eyes', marks=['eyes'], mark_authorization='Owner: dot eyes')
        self.assertTrue(ci.check_record(r)['ok'])
        self.omit(r, 'stroke-visibility')
        result = ci.check_record(r)
        self.assertFalse(result['ok'])
        self.assertTrue(any('stroke-visibility' in error for error in result['errors']))

    def test_hierarchy_is_required_only_for_advanced(self):
        basic = self.record()
        self.assertNotIn('stroke-hierarchy', basic['resolution']['required_obligations'])
        advanced = self.record(variant='advanced')
        self.assertTrue(ci.check_record(advanced)['ok'])
        self.omit(advanced, 'stroke-hierarchy')
        self.assertFalse(ci.check_record(advanced)['ok'])

    def test_visibility_cannot_be_execution_only(self):
        r = self.record()
        obligation = next(o for o in r['obligations'] if o['id'] == 'stroke-visibility')
        obligation.update(disposition='agent_only', reason='outside prompt', clause_ids=[])
        r['clauses'][0]['source_ids'].remove('stroke-visibility')
        self.assertFalse(ci.check_record(r)['ok'])

    def test_color_separation_cannot_be_lost_during_condensation(self):
        for coloring in ['color-plano', 'cel-shading']:
            with self.subTest(coloring=coloring):
                r = self.record(mode='ilustracion-color', coloring=coloring)
                self.assertTrue(ci.check_record(r)['ok'])
                self.omit(r, 'chromatic-separation')
                self.assertFalse(ci.check_record(r)['ok'])


if __name__ == '__main__':
    unittest.main()
