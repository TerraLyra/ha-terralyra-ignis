import json
import unittest
from bm_hu_gazetteer import load_review_places
from bm_review_sample import evaluate_sample


class DecemberReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.places = load_review_places()

    def review(self, title, description):
        sample = [{'title': title, 'description': description, 'source_url': 'https://example.invalid/1'}]
        return evaluate_sample(json.dumps(sample, ensure_ascii=False).encode(), self.places)['results'][0]

    def test_szihalom_building_and_responding_brigades(self):
        result = self.review(
            'Tűz volt egy szihalomi épületben',
            'Ágy, használati tárgyak, felhalmozott szemét kapott lángra egy romos állapotú épületben Szihalom Jókai Mór útján. Az esethez a mezőkövesdi hivatásos, illetve helyi önkéntes tűzoltók vonultak, egy vízsugárral avatkoztak be, a tüzet rövid idő alatt eloltották. A tűzoltók az épületben egy embert találtak, mentőt riasztottak hozzá.',
        )
        mentions = result['review']['mentions']
        for form in ('szihalomi', 'Szihalom'):
            self.assertTrue(any(m['evidence'] == form and m['settlement_name'] == 'Szihalom' for m in mentions), form)
        self.assertTrue(any(m['evidence'] == 'mezőkövesdi' and m['settlement_name'] == 'Mezőkövesd' and any(h['kind'] == 'responder_list_reference' for h in m['context_hints']) for m in mentions))
        self.assertFalse(result['review']['incident_location_verified'])
        self.assertEqual('local_asset_fire_candidate', result['fire_scope']['category'])
        self.assertTrue(result['fire_scope']['requires_review'])
        self.assertEqual('unknown', self.review('Nem égett az épület', 'Nem keletkezett tűz.')['fire_scope']['category'])

    def test_incident_and_brigade_list_with_source_typo(self):
        result = self.review('Ég egy melléképület Berettyóújfaluban', 'Kigyulladt egy melléképület Berettyóújfaluban. A debreceni és a berettyóújfalui hivatásos, valamit a konyári önkéntes tűzoltók oltják a lángokat.')
        mentions = result['review']['mentions']
        for form in ('debreceni', 'berettyóújfalui', 'konyári'):
            self.assertTrue(any(m['evidence'].lower() == form and any(h['kind'] == 'responder_list_reference' for h in m['context_hints']) for m in mentions), form)
        self.assertTrue(any(m['evidence'] == 'Berettyóújfaluban' and m['settlement_name'] == 'Berettyóújfalu' for m in mentions))
        self.assertFalse(result['review']['incident_location_verified'])
        self.assertEqual('local_asset_fire_candidate', result['fire_scope']['category'])

    def test_brigades_not_incident_and_negative_spread(self):
        result = self.review('Kigyulladt egy ház Bárándon', 'Tűz ütött ki egy bárándi családi házban. A püspökladányi és hajdúszoboszlói hivatásos tűzoltók oltanak. A lángok a lakóházhoz épített melléképületre nem terjedtek át.')
        mentions = result['review']['mentions']
        for form in ('püspökladányi', 'hajdúszoboszlói'):
            self.assertTrue(any(m['evidence'] == form and any(h['kind'] == 'responder_list_reference' for h in m['context_hints']) for m in mentions), form)
        self.assertEqual('local_asset_fire_candidate', result['fire_scope']['category'])
        self.assertTrue(result['fire_scope']['requires_review'])
        self.assertEqual('unknown', self.review('Tűz lehetett', 'A házban nem volt tűz.')['fire_scope']['category'])

    def test_tornyosnemeti_and_exit_direction(self):
        result = self.review('Melléképület gyulladt ki Tornyosnémetiben', 'Tűz ütött ki egy melléképületben Tornyosnémetin. A gönci és encsi hivatásos tűzoltók oltanak.')
        self.assertTrue(any(m['evidence'] == 'Tornyosnémetin' and m['settlement_name'] == 'Tornyosnémeti' for m in result['review']['mentions']))
        for form in ('gönci', 'encsi'):
            self.assertTrue(any(m['evidence'] == form and any(h['kind'] == 'responder_list_reference' for h in m['context_hints']) for m in result['review']['mentions']), form)
        result = self.review('Felborult egy kisbusz Balatonboglárnál', 'Balatonboglár térségében, a Budapest felé vezető oldalon, a balatonboglári-lengyeltóti lehajtó előtt történt baleset.')
        self.assertTrue(any(m['evidence'] == 'Budapest' and any(h['kind'] == 'direction_reference' for h in m['context_hints']) for m in result['review']['mentions']))
        for form in ('balatonboglári', 'lengyeltóti'):
            self.assertTrue(any(m['evidence'] == form and any(h['kind'] == 'road_exit_reference' for h in m['context_hints']) for m in result['review']['mentions']), form)


if __name__ == '__main__':
    unittest.main()
