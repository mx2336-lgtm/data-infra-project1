"""Offline checks for the peer-feedback changes; AI/DB UI calls are mocked."""
import ast
import copy
import importlib.util
import json
import os
import runpy
from pathlib import Path
import tempfile
import tomllib
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

import duckdb
import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
CONFIG = tomllib.loads(Path('project.toml').read_text())
spec = importlib.util.spec_from_file_location('noise_pipeline', ROOT / 'pipeline.py')
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


def fixture_database():
    con = duckdb.connect(':memory:')
    con.sql("ATTACH ':memory:' AS course")
    con.sql('USE course.main')
    now = datetime.now().replace(microsecond=0) - timedelta(days=1)
    boroughs = ['BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND']
    rows = []
    for i in range(120):
        rows.append(dict(unique_key=str(i), created_date=now - timedelta(hours=i % 24),
                         closed_date=None if i % 3 == 0 else now + timedelta(hours=2),
                         borough=boroughs[i % 5], incident_zip=['10001', '11226', '02139', 'invalid'][i % 4],
                         agency='NYPD', status='Closed', complaint_type='Noise - Residential'))
    rows.append(dict(rows[0], unique_key='unspecified', borough='UNSPECIFIED'))
    pipeline.load(con, pd.DataFrame(rows))
    pipeline.validate(con, CONFIG['checks'])
    pipeline.transform(con, CONFIG['tables'])
    con.sql("CREATE TABLE pipeline_runs AS SELECT 'nyc_residential_noise' AS project, current_timestamp AS last_success")
    return con


def app_functions():
    # Use the real guard, caption and chart code without executing the page.
    tree = ast.parse(Path('app.py').read_text())
    keep = []
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            keep.append(n)
        elif isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in {'BLOCKED', 'BLOCKED_FUNCTIONS'} for t in n.targets):
            keep.append(n)
        elif isinstance(n, ast.ClassDef) and n.name == 'AIError':
            keep.append(n)
        elif isinstance(n, ast.FunctionDef) and n.name in {'context_caption', 'guard', 'chart_for', 'generation_text'}:
            keep.append(n)
    ns = {'MAX_ROWS': 200}
    exec(compile(ast.Module(body=keep, type_ignores=[]), 'app.py', 'exec'), ns)
    return ns


class PeerImprovements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = fixture_database()
        cls.fn = app_functions()

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_cloud_export_accepts_published_midnight_dates(self):
        cloud = duckdb.connect(':memory:')
        cloud.sql("ATTACH ':memory:' AS course")
        cloud.sql('USE course.main')
        for table in [t['name'] for t in CONFIG['tables']] + ['pipeline_runs']:
            # Reproduce pipeline.publish's pandas bridge without cloud credentials.
            cloud.register('published_frame', self.con.sql('SELECT * FROM ' + table).df())
            cloud.sql('CREATE TABLE ' + table + ' AS SELECT * FROM published_frame')
            cloud.unregister('published_frame')
        original_path = Path('cloud_evidence.json')
        previous = original_path.read_bytes() if original_path.exists() else None
        try:
            with patch.dict(os.environ, {'MOTHERDUCK_TOKEN': 'offline-test-placeholder', 'motherduck_token': 'offline-test-placeholder'}), patch('duckdb.connect', return_value=cloud), patch('builtins.print'):
                runpy.run_path(str(ROOT / 'review/export_cloud_evidence.py'), run_name='__main__')
            evidence = json.loads(original_path.read_text())
            self.assertEqual(evidence['rows_by_table']['noise_zip_summary'], 3)
            self.assertEqual(len(evidence['borough_rates']), 5)
        finally:
            if previous is not None:
                original_path.write_bytes(previous)
            elif original_path.exists():
                original_path.unlink()

    def test_zip_numerator_denominator_and_text_codes(self):
        actual = self.con.sql('SELECT * FROM noise_zip_summary ORDER BY zip_code').df()
        self.assertEqual(list(actual.zip_code), ['02139', '10001', '11226'])
        self.assertEqual(list(actual.total_requests), [30, 30, 30])
        self.assertEqual(list(actual.requests_without_closed_date), [10, 10, 10])
        self.assertTrue((actual.pct_without_closed_date == 33.33).all())
        self.assertEqual(int(actual.total_requests.sum()) + self.con.sql('SELECT count(*) FROM nyc_noise_requests WHERE zip_code IS NULL').fetchone()[0], 120)

    def test_weekend_night_boundaries_and_temporal_reconciliation(self):
        con = duckdb.connect(':memory:')
        timestamps = ['2026-12-04 21:59:59', '2026-12-04 22:00:00',
                      '2026-12-05 05:59:59', '2026-12-05 06:00:00',
                      '2026-12-05 22:00:00', '2026-12-06 05:59:59',
                      '2026-12-06 06:00:00', '2026-12-07 00:00:00']
        fixture = pd.DataFrame([dict(unique_key=str(i), created_date=t, closed_date=None,
                      borough='BROOKLYN', incident_zip='11226', agency='NYPD', status='Open')
                      for i,t in enumerate(timestamps)])
        pipeline.load(con, fixture)
        pipeline.transform(con, CONFIG['tables'])
        flags = con.sql('SELECT is_weekend_late_night FROM nyc_noise_requests ORDER BY request_id').fetchall()
        self.assertEqual([x[0] for x in flags], [False,True,True,False,True,True,False,False])
        nights = con.sql('SELECT DISTINCT night_start_date FROM nyc_noise_requests WHERE is_weekend_late_night ORDER BY 1').fetchall()
        self.assertEqual([str(x[0]) for x in nights], ['2026-12-04','2026-12-05'])
        self.assertEqual(con.sql('SELECT sum(request_count) FROM noise_by_weekday_hour').fetchone()[0],8)
        self.assertEqual(con.sql('SELECT request_count,observed_weekend_nights FROM noise_weekend_night_zips').fetchone(),(4,2))
        con.close()

    def test_population_join_and_ratio(self):
        rows = self.con.sql('SELECT * FROM noise_borough_rates').df()
        self.assertEqual(len(rows), 5)
        self.assertEqual(int(rows.total_requests.sum()), 120)
        self.assertEqual(int(rows.population.sum()), 8584629)
        for row in rows.itertuples():
            self.assertAlmostEqual(row.requests_per_1000_residents, 1000 * row.total_requests / row.population, delta=.00051)
            self.assertEqual(str(row.population_reference_date.date()), '2025-07-01')
            self.assertIn('not an annual rate', row.interpretation_note)

    def test_bad_population_stops_validation(self):
        original = pd.read_csv('data/nyc_borough_population_2025.csv')
        broken = [pd.concat([original, original.iloc[[0]]]), original.iloc[:-1], original.assign(population=0)]
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / 'population.csv'
            checks = copy.deepcopy(CONFIG['checks'][-2:])
            for c in checks:
                c['sql'] = c['sql'].replace('data/nyc_borough_population_2025.csv', str(file))
            for frame in broken:
                frame.to_csv(file, index=False)
                with self.assertRaises(pipeline.ValidationError):
                    pipeline.validate(self.con, checks)

    def test_dictionary_covers_all_published_columns(self):
        dictionary = Path('docs/data_dictionary.md').read_text()
        for table in CONFIG['tables']:
            self.assertIn('course.main.' + table['name'], dictionary)
            for name, *_ in self.con.sql('DESCRIBE ' + table['name']).fetchall():
                self.assertIn('| ' + name + ' |', dictionary)
        self.assertNotIn('These tables contain no population denominator', dictionary)

    def test_rate_chart_uses_rate_not_reference_date(self):
        frame = self.con.sql('SELECT * FROM noise_borough_rates').df()
        chart = self.fn['chart_for'](frame).to_dict()
        self.assertEqual(chart['mark']['type'], 'bar')
        self.assertEqual(chart['encoding']['x']['field'], 'borough')
        self.assertEqual(chart['encoding']['y']['field'], 'requests_per_1000_residents')

    def test_weekend_zip_chart_uses_zip_and_count(self):
        frame = pd.DataFrame({'zip_code':['11226','10456'], 'request_count':[10,5],
                              'observed_weekend_nights':[1,1],
                              'first_observed_request':pd.to_datetime(['2026-12-04 22:00','2026-12-04 23:00']),
                              'last_observed_request':pd.to_datetime(['2026-12-05 01:00','2026-12-05 02:00'])})
        chart = self.fn['chart_for'](frame).to_dict()
        self.assertEqual(chart['mark']['type'],'bar')
        self.assertEqual(chart['encoding']['x']['field'],'zip_code')
        self.assertEqual(chart['encoding']['y']['field'],'request_count')

    def test_coverage_empty_and_guardrails(self):
        self.assertIn('unavailable', self.fn['context_caption'](None))
        self.assertIn('0 recorded', self.fn['context_caption']({'records': 0, 'first_created': None, 'last_created': None}))
        for sql in ['DROP TABLE course.main.nyc_noise_requests', 'SELECT 1; DELETE FROM course.main.nyc_noise_requests', "SELECT * FROM read_csv('/etc/passwd')"]:
            self.assertIsNotNone(self.fn['guard'](sql)[1])
        self.assertIsNone(self.fn['guard']('SELECT * FROM course.main.noise_zip_summary')[1])

    def test_reads_all_visible_response_parts(self):
        payload = {'candidates': [{'finishReason': 'STOP', 'content': {'parts': [
            {'text': 'private reasoning', 'thought': True},
            {'text': 'Based on July 1, 2025, the '},
            {'text': 'Bronx has 0.881 requests per 1,000 residents.'}
        ]}}]}
        self.assertEqual(self.fn['generation_text'](payload),
                         'Based on July 1, 2025, the Bronx has 0.881 requests per 1,000 residents.')
        plan = {'candidates': [{'content': {'parts': [{'text': '{"answerable":'}, {'text': 'true}'}]}}]}
        self.assertEqual(json.loads(self.fn['generation_text'](plan)), {'answerable': True})

    def test_incomplete_or_empty_response_is_not_presented(self):
        for finish in ['MAX_TOKENS', 'SAFETY', 'CONTINUATION']:
            with self.subTest(finish=finish), self.assertRaises(self.fn['AIError']):
                self.fn['generation_text']({'candidates': [{'finishReason': finish,
                    'content': {'parts': [{'text': 'A partial answer'}]}}]})
        for payload in [{'candidates': []}, {'candidates': [{'content': {'parts': []}}]},
                        {'candidates': [{'content': {'parts': [{'text': 'reasoning', 'thought': True}]}}]}]:
            with self.assertRaises(self.fn['AIError']):
                self.fn['generation_text'](payload)

    def test_page_and_both_new_examples(self):
        class Response:
            status_code = 200
            def __init__(self, text): self.text = text
            def json(self):
                split = len(self.text) // 2
                return {'candidates': [{'finishReason': 'STOP', 'content': {'parts': [{'text': self.text[:split]}, {'text': self.text[split:]}]}}]}
        def ai_response(url, headers, json, timeout):
            prompt = json['contents'][0]['parts'][0]['text']
            if json['generationConfig'].get('responseMimeType'):
                table = 'noise_zip_summary' if 'QUESTION: Compare zip code' in prompt else 'noise_borough_rates'
                return Response(__import__('json').dumps({'answerable': True, 'sql': 'SELECT * FROM course.main.' + table}))
            return Response('Offline UI test: supporting rows are shown below.')
        with patch.dict(os.environ, {'MOTHERDUCK_TOKEN': 'offline-test-placeholder', 'GEMINI_API_KEY': 'offline-test-placeholder'}), patch('duckdb.connect', return_value=self.con), patch('requests.post', side_effect=ai_response):
            app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=20).run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.metric[0].value, '120')
            self.assertTrue(any('New York local time' in c.value for c in app.caption))
            for key in ['example3', 'example4']:
                app.button(key=key).click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertIn('Offline UI test', app.success[0].value)
                self.assertTrue(any('Request snapshot: 120' in c.value for c in app.caption))


if __name__ == '__main__':
    unittest.main(verbosity=2)
