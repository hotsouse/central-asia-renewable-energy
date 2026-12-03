import csv
from math import exp, isclose
from statistics import NormalDist
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import rasterio
from rasterio.transform import from_origin

from calculate_lcoe import crf, discounted_lcoe, lcoe
from common import (COUNTRIES, KEYS, N, PV, WIND, PROCESSED, PROBABILITIES, RAW,
                            RESULTS, ROOT, STATISTICS, read_csv, sha256, verify_inputs)
from monte_carlo import simulate
from process_wind_resources import cell_area, spatial_mean


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parameters = {(r['ISO3'], r['Technology']): r
                          for r in read_csv(PROCESSED / 'parameters.csv')}
        cls.countries = {(r['ISO3'], r['Technology']): r
                         for r in read_csv(RESULTS / 'country_summary.csv')}
        cls.regional = {r['Technology']: r for r in read_csv(RESULTS / 'regional_summary.csv')}
        cls.country = {key: [] for key in KEYS}
        cls.capex = {key: [] for key in KEYS}
        with (RESULTS / 'country_mc_samples.csv').open() as file:
            for row in csv.DictReader(file):
                key = row['ISO3'], row['Technology']
                cls.country[key].append(float(row['LCOE_USD2025_MWh']))
                cls.capex[key].append(float(row['CAPEX_USD2025_kW']))
        with (RESULTS / 'regional_mc_samples.csv').open() as file:
            cls.samples = dict(zip((PV, WIND), np.loadtxt(file, delimiter=',', skiprows=1).T))

    def test_manifest(self):
        verify_inputs()
        entries = read_csv(ROOT / 'data/input_manifest.csv')
        bundled = {row['file'] for row in entries if row['availability'] == 'Bundled'}
        downloadable = {row['file'] for row in entries if row['availability'] == 'Raster download'}
        available = {path.relative_to(ROOT).as_posix() for path in RAW.iterdir()}
        self.assertTrue(bundled <= available <= bundled | downloadable)
        for row in entries:
            if row['file'] in available & downloadable:
                self.assertEqual(sha256(ROOT / row['file']), row['sha256'])

    def test_crf(self):
        for rate in (0, .04, .08, .12):
            for years in (20, 25, 30):
                self.assertAlmostEqual(crf(rate, years), 1 / sum(
                    (1 + rate) ** -y for y in range(1, years + 1)), places=14)

    def test_formula_and_units(self):
        self.assertAlmostEqual(float(lcoe(8760, 0, 1, rate=0, years=1, vom=2)), 1002)
        for key, row in self.parameters.items():
            arguments = [float(row[k]) for k in ('tic', 'fom', 'cf', 'rate')]
            self.assertAlmostEqual(float(lcoe(*arguments, int(row['years']), 0)),
                                   float(discounted_lcoe(*arguments, int(row['years']), 0)))
            self.assertAlmostEqual(float(lcoe(*arguments)), float(self.countries[key]['Point_at_TIC']))

    def test_physical_cf(self):
        for cf in (0, 1.001, float('nan'), -.1):
            with self.assertRaises(ValueError):
                lcoe(1000, 20, cf)

    def test_price_basis(self):
        for (_, tech), row in self.parameters.items():
            self.assertEqual(row['price_year'], '2025')
            expected = 11.23 if tech == PV else 38 * 116.1 / 115.1
            self.assertAlmostEqual(float(row['fom']), expected, places=12)

    def test_solar_level1(self):
        values = dict(zip(COUNTRIES, (3.685, 4.1149, 4.3406, 4.3678, 4.2688)))
        for r in read_csv(PROCESSED / 'solar_resources.csv'):
            day = values[r['ISO3']]
            self.assertEqual(day, float(r['daily_kWh_per_kWp_DC']))
            self.assertAlmostEqual(float(r['cf_AC_over_DC']) * 8760, day * 365.25)
            self.assertLess(abs(float(r['raster_relative_difference'])), .1)

    def test_wind_frozen_resource_benchmark(self):
        expected = (.384607420826, .168666036150, .180953474968, .348455504084, .330298697303)
        for r, value in zip(read_csv(PROCESSED / 'wind_resources.csv'), expected):
            self.assertAlmostEqual(float(r['gross_cf']), value, places=10)
            self.assertGreater(float(r['valid_km2']) / float(r['mask_km2']), .98)
            self.assertEqual(r['crs'], 'EPSG:4326')
            self.assertAlmostEqual(float(r['x_deg']), .0025)

    def test_latitude_area(self):
        equator = cell_area(from_origin(0, .5, 1, 1), 1)[0]
        latitude60 = cell_area(from_origin(0, 60.5, 1, 1), 1)[0]
        self.assertAlmostEqual(latitude60 / equator, .5, places=13)
        self.assertAlmostEqual(np.average([1, 0], weights=[equator, latitude60]), 2 / 3)

    def test_spatial_lake_exclusion(self):
        def polygon(west, south, east, north):
            ring = [(west, south), (east, south), (east, north), (west, north), (west, south)]
            return {'type': 'Polygon', 'coordinates': [ring]}

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'test.tif'
            transform = from_origin(0, 61, 1, 30)
            with rasterio.open(path, 'w', driver='GTiff', height=2, width=2, count=1,
                               dtype='float32', crs='EPSG:4326', transform=transform) as dataset:
                dataset.write(np.array([[1, 0], [.5, .5]], dtype='float32'), 1)
            lake_bounds = (1, 31, 2, 61)
            result = spatial_mean(path, polygon(0, 1, 2, 61),
                                  [(lake_bounds, polygon(*lake_bounds))], wind=True)
            first, second = cell_area(transform, 2)
            self.assertEqual(result[1], 3)
            self.assertAlmostEqual(result[0], (first + second) / (first + 2 * second))

    def test_capex_calibration(self):
        for key, p in self.parameters.items():
            lo, hi, mu, sigma, mean = [float(p[k]) for k in ('low', 'high', 'mu', 'sigma', 'capex_mean')]
            normal = NormalDist(mu, sigma)
            self.assertTrue(isclose(exp(normal.inv_cdf(.05)), lo))
            self.assertTrue(isclose(exp(normal.inv_cdf(.95)), hi))
            self.assertTrue(isclose(exp(mu + sigma**2 / 2), mean))
            cap = np.array(self.capex[key])
            self.assertTrue(np.isfinite(cap).all() and np.all(cap > 0))
            self.assertTrue(np.allclose(np.quantile(cap, [.05, .95]), [lo, hi], rtol=.05))

    def test_stream_repeatability(self):
        params = {key: {k: float(p[k]) for k in ('cf', 'fom', 'rate', 'vom', 'low', 'high', 'tic', 'global_tic')}
                  | {'years': int(p['years'])} for key, p in self.parameters.items()}
        draws = simulate(params, 1000, 67)
        again = simulate(params, 1000, 67)
        different = simulate(params, 1000, 68)
        for key in KEYS:
            np.testing.assert_array_equal(draws[key][0], again[key][0])
            self.assertFalse(np.array_equal(draws[key][0], different[key][0]))
    def test_published_mt19937_replay(self):
        # Reference statistics are for assertions only, never model inputs.
        expected = {
            'Solar PV': (51.78029166998982, 49.168671874684904, 30.81258169883915,
                         40.33511095410644, 60.30605114127037, 81.55731608829186),
            'Onshore wind': (77.43560613973352, 71.3817506228097, 37.4495652539695,
                             52.79494107628721, 95.25135974167813, 139.11960038919642),
        }
        for tech, reference in expected.items():
            actual = [float(self.regional[tech][name]) for name in STATISTICS]
            np.testing.assert_allclose(actual, reference, atol=1e-10, rtol=0)
        for tech in (PV, WIND):
            base = np.array(self.capex['KGZ', tech])
            for iso in COUNTRIES:
                scale = float(self.parameters[iso, tech]['capex_scale'])
                np.testing.assert_allclose(self.capex[iso, tech], base * scale, rtol=1e-14)
        self.assertAlmostEqual(self.capex['KAZ', PV][0], 422.32975999868194, delta=1e-10)

    def test_regional_pool_and_statistics(self):
        self.assertEqual(set(self.country), set(KEYS))
        self.assertEqual(len(self.country), 10)
        for tech in (PV, WIND):
            parts = [self.country[iso, tech] for iso in COUNTRIES]
            self.assertTrue(all(len(x) == N for x in parts))
            expected = np.concatenate(parts)
            data = self.samples[tech]
            np.testing.assert_array_equal(data, expected)
            self.assertTrue(np.isfinite(data).all() and np.all(data > 0))
            self.assertEqual(int(self.regional[tech]['N']), 5 * N)
            self.assertEqual(float(self.regional[tech]['Weight per country']), .2)
            self.assertAlmostEqual(data.mean(), np.mean([np.mean(x) for x in parts]))
            for name, value in zip(STATISTICS, (data.mean(), *np.quantile(data, PROBABILITIES))):
                self.assertAlmostEqual(float(self.regional[tech][name]), value)

    def test_readme_results(self):
        text = (ROOT / 'README.md').read_text(encoding='utf-8')
        table = text.split('<!-- results:start -->', 1)[1].split('<!-- results:end -->', 1)[0]
        table_rows = [line.split('|')[1:-1] for line in table.strip().splitlines()]
        self.assertEqual(len(table_rows), 8)
        for name, solar, wind in table_rows[2:]:
            self.assertEqual(solar.strip(), f"{float(self.regional[PV][name.strip()]):.2f}")
            self.assertEqual(wind.strip(), f"{float(self.regional[WIND][name.strip()]):.2f}")

    def test_convergence(self):
        data = read_csv(RESULTS / 'validation_summary.csv')
        self.assertEqual(len(data), 5 * 5 * 12 * 6)
        self.assertEqual(len({r['Seed'] for r in data}), 5)
        self.assertTrue(all(r['Pass'] == 'True' for r in data if int(r['N_per_country']) == N))

    def test_sensitivity(self):
        rows = read_csv(RESULTS / 'sensitivity_analysis.csv')
        for tech in (PV, WIND):
            stats = [r for r in rows if r['Region'] == 'Central Asia' and r['Technology'] == tech]
            for scenario, value in [('WACC', '0.08'), ('Years', '25'),
                                    ('CF multiplier', '1'), ('FOM multiplier', '1')]:
                row, = [r for r in stats if r['Scenario'] == scenario and r['Value'] == value]
                self.assertAlmostEqual(float(row['Delta_mean_vs_base']), 0)
        weights = read_csv(PROCESSED / 'regional_alternative_weights.csv')
        for tech in (PV, WIND):
            for basis in {r['Basis'] for r in weights}:
                self.assertAlmostEqual(sum(float(r['Weight']) for r in weights
                                           if (r['Technology'], r['Basis']) == (tech, basis)), 1)
