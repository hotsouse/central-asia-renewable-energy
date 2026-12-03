import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

from common import PV, WIND, RESULTS, STATISTICS, read_csv, sha256
from plot_figure3 import NAME, draw


class FigureTests(unittest.TestCase):
    def test_figure(self):
        regional = {r['Technology']: r for r in read_csv(RESULTS / 'regional_summary.csv')}
        summary = {key: tuple(float(row[name]) for name in STATISTICS)
                   for key, row in regional.items()}
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            os.environ.setdefault('MPLCONFIGDIR', tmp)
            coords, family = draw(summary, directory, ('png', 'pdf', 'svg'))
            self.assertEqual([(row[0], row[1]) for row in coords], [(WIND, 2), (PV, 1)])
            for tech, _, p05, p25, median, p75, p95, mean in coords:
                np.testing.assert_allclose((mean, median, p05, p25, p75, p95),
                                           summary[tech], rtol=1e-13, atol=1e-12)
            for extension in ('png', 'pdf'):
                name = f'{NAME}.{extension}'
                self.assertEqual(sha256(directory / name), sha256(RESULTS / name))
            doc = ET.parse(directory / f'{NAME}.svg')
            elements = doc.findall('.//{http://www.w3.org/2000/svg}text')
            labels = [item.text for item in elements]
            for item in elements:
                for expected in (family, 'font-size: 30px', 'font-weight: 700'):
                    self.assertIn(expected, item.attrib['style'])
            for label in (PV, WIND, 'Box: P25–P75', 'Whiskers: P05–P95', 'Mean',
                          'LCOE (USD 2025/MWh)'):
                self.assertIn(label, labels)
        with Image.open(RESULTS / f'{NAME}.png') as png:
            self.assertEqual(png.size, (10800, 6000))
            self.assertTrue(all(abs(value - 600) < .01 for value in png.info['dpi']))
