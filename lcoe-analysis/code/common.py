from pathlib import Path
import csv
import hashlib

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw'
PROCESSED = ROOT / 'data/processed'
RESULTS = ROOT / 'outputs'
COUNTRIES = dict(KAZ='Kazakhstan', KGZ='Kyrgyzstan', TJK='Tajikistan',
                 TKM='Turkmenistan', UZB='Uzbekistan')
PV, WIND = 'Solar PV', 'Onshore wind'
TECHNOLOGIES = (PV, WIND)
KEYS = tuple((iso, tech) for tech in TECHNOLOGIES for iso in COUNTRIES)
N = 10_000
SEED = 20261024
HOURS = 8760
DAYS = 365.25
RATE = 0.08
LIFE = 25
STATISTICS = ('Mean', 'Median', 'P05', 'P25', 'P75', 'P95')
PROBABILITIES = (.5, .05, .25, .75, .95)


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def write_csv(path, columns, rows):
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(columns)
        writer.writerows(rows)


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def verify_inputs(from_raw=False):
    for row in read_csv(ROOT / 'data/input_manifest.csv'):
        scope = row['availability']
        if scope == 'Reference only' or (scope == 'Raster download' and not from_raw):
            continue
        path = ROOT / row['file']
        if not path.is_file():
            instruction = ' Run python code/download_rasters.py first.' if scope == 'Raster download' else ''
            raise FileNotFoundError(f'Missing {row["file"]}.{instruction}')
        if sha256(path) != row['sha256']:
            raise ValueError(f'Input checksum mismatch: {row["file"]}')
