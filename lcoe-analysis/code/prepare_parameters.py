from math import exp, log
from statistics import NormalDist

from openpyxl import load_workbook

from common import KEYS, PV, RAW, PROCESSED, RATE, LIFE, read_csv, write_csv

Z95 = NormalDist().inv_cdf(.95)


def fit(low, high):
    return (log(low) + log(high)) / 2, (log(high) - log(low)) / (2 * Z95)


def read_muv():
    observations = read_csv(RAW / 'muv_2024_2025.csv')
    if [row['Year'] for row in observations] != ['2024', '2025']:
        raise ValueError('Unexpected MUV extract observation years')
    published = tuple(float(row['MUV_2010_100']) for row in observations)
    original = RAW / 'CMO-Historical-Data-Annual.xlsx'
    if original.is_file():
        workbook = load_workbook(original, read_only=True, data_only=True)
        try:
            sheet = workbook['Annual Indices (Real)']
            if (sheet['A74'].value, sheet['A75'].value, sheet['R6'].value) != (
                    2024, 2025, 'Deflator MUV Index'):
                raise ValueError('Unexpected MUV worksheet or observation years')
            if published != (sheet['R74'].value, sheet['R75'].value):
                raise ValueError('MUV extract differs from the original workbook')
        finally:
            workbook.close()
    return published


def prepare(solar, wind, output_dir=PROCESSED):
    muv24, muv25 = read_muv()
    evidence = {(r['ISO3'], r['Technology']): r for r in read_csv(RAW / 'economic_inputs.csv')}
    output = {}
    for iso, tech in KEYS:
        row = evidence[iso, tech]
        tic, global_tic, low, high, fom, year = (
            float(row[k]) for k in ('TIC', 'global_TIC', 'P05', 'P95', 'FOM', 'FOM_price_year'))
        mu, sigma = fit(low, high)
        scale = tic / global_tic
        local_mu = mu + log(scale)
        output[iso, tech] = dict(
            cf=(solar if tech == PV else wind)[iso], tic=tic, global_tic=global_tic,
            fom=fom * (muv25 / muv24 if year == 2024 else 1), fom_source=fom,
            fom_original_price_year=int(year), muv2024=muv24, muv2025=muv25,
            rate=RATE, years=LIFE, vom=0., price_year=2025, capex_scale=scale,
            low=low * scale, high=high * scale, mu=local_mu, sigma=sigma,
            capex_median=exp(local_mu), capex_mean=exp(local_mu + sigma**2 / 2),
            tic_scope=row['TIC_scope'], fom_scope=row['FOM_scope'])
    columns = tuple(next(iter(output.values())))
    write_csv(output_dir / 'parameters.csv', ('ISO3', 'Technology', *columns),
              ((*key, *params.values()) for key, params in output.items()))
    return output
