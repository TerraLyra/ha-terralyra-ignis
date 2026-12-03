"""Regression checks for BM RSS examples; offline research only."""
import unittest
from bm_hu_gazetteer import load_review_places
from bm_location_candidates import review_locations
from bm_fire_scope import review_fire_scope


class December03Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.places = load_review_places()

    def review(self, title, body):
        return review_locations(title, body, '', self.places)

    def test_workshop_fire_and_shared_responder_list(self):
        title = 'Kigyulladt egy műhely Celldömölkön'
        body = ('Tűz keletkezett egy szerelőműhelyben Celldömölkön, a Csokonai utcában. '
                'A sárvári hivatásos és a celldömölki önkormányzati tűzoltók oltják a lángokat.')
        result = self.review(title, body)
        incident = [m for m in result.mentions if m.settlement_name == 'Celldömölk' and m.evidence == 'Celldömölkön']
        responders = [m for m in result.mentions if m.evidence.casefold() in ('sárvári', 'celldömölki')]
        self.assertTrue(incident)
        self.assertTrue(all(not m.context_hints for m in incident))
        self.assertEqual({m.settlement_name for m in responders}, {'Sárvár', 'Celldömölk'})
        self.assertTrue(all(any(h.kind == 'responder_list_reference' for h in m.context_hints) for m in responders))
        self.assertEqual(review_fire_scope(title, body)['category'], 'local_asset_fire_candidate')
        self.assertFalse(result.incident_location_verified)

    def test_harmas_count_not_promoted_and_real_place_preserved(self):
        result = self.review('Hármas karambol Budapest XVIII. kerületében', 'Három személyautó ütközött össze Budapesten.')
        counts = [m for m in result.mentions if m.settlement_name == 'Hármas']
        self.assertTrue(counts)
        self.assertTrue(all(any(h.kind == 'possible_vehicle_count' for h in m.context_hints) for m in counts))
        self.assertTrue(any(m.settlement_name == 'Budapest' for m in result.mentions))
        self.assertEqual(review_fire_scope(result.title, result.description)['category'], 'non_fire_report_candidate')
        genuine = self.review('Hármas közelében történt baleset', '')
        self.assertTrue(any(m.settlement_name == 'Hármas' and not m.context_hints for m in genuine.mentions))

    def test_gyor_fire_and_unit_reference(self):
        title = 'Tűz ütött ki egy győri faházban'
        body = ('Kigyulladt egy faház Győr külterületén. '
                'A győri hivatásos tűzoltók megfékezték a lángokat.')
        result = self.review(title, body)
        self.assertTrue(any(m.evidence == 'győri' and m.field == 'title' and not m.context_hints for m in result.mentions))
        self.assertTrue(any(m.evidence == 'győri' and any(h.kind == 'responder_reference' for h in m.context_hints) for m in result.mentions))
        self.assertEqual(review_fire_scope(title, body)['category'], 'local_asset_fire_candidate')
        self.assertEqual(review_fire_scope('A faház nem ég', '')['category'], 'unknown')
        self.assertEqual(review_fire_scope('Egy műhely előtt baleset történt', '')['category'], 'unknown')
        self.assertEqual(review_fire_scope('Faház mellett füst száll fel', '')['category'], 'unknown')
