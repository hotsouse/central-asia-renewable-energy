from statistics import NormalDist

import numpy as np
from scipy.special import logit, ndtr

from aggregate_region import pool, weighted_summary
from calculate_lcoe import lcoe, discounted_lcoe
from common import COUNTRIES, PV, WIND, TECHNOLOGIES, RAW, PROCESSED, RESULTS, STATISTICS, read_csv, write_csv
from monte_carlo import summarize


def run(parameters, draws):
    base = pool({key: x[1] for key, x in draws.items()})
    base_stats = {tech: summarize(x) for tech, x in base.items()}
    rows, weight_rows = [], []

    def add(region, tech, scenario, value, status, stats, note):
        delta = stats[0] - (base_stats[tech][0] if region == 'Central Asia'
                            else draws[region, tech][1].mean())
        rows.append((region, tech, scenario, value, status, *stats, delta, note))

    choices = [('WACC', [0.04, .06, .08, .10, .12]), ('Years', [20, 25, 30]),
               ('CF multiplier', [.8, .9, 1, 1.1, 1.2]),
               ('FOM multiplier', [.8, .9, 1, 1.1, 1.2])]
    scenarios = [(k, v, TECHNOLOGIES) for k, values in choices for v in values]
    scenarios += [('PV degradation', .005, (PV,)),
                  ('Wind gross-to-net loss', .16, (WIND,)),
                  ('Wind gross-to-net loss', .18, (WIND,)),
                  ('CAPEX log-logistic', 'P05/P95 matched', TECHNOLOGIES),
                  ('CAPEX mean anchored', 'TIC as mean', TECHNOLOGIES),
                  ('Wind FOM original unchanged', 38., (WIND,))]
    for scenario, value, techs in scenarios:
        for tech in techs:
            regional = []
            for iso in COUNTRIES:
                p = parameters[iso, tech]
                capex = draws[iso, tech][0]
                rate, years, fom, cf = (p[k] for k in ('rate', 'years', 'fom', 'cf'))
                degradation = 0
                if scenario == 'WACC':
                    rate = value
                elif scenario == 'Years':
                    years = value
                elif scenario == 'CF multiplier':
                    cf *= value
                elif scenario == 'FOM multiplier':
                    fom *= value
                elif scenario == 'PV degradation':
                    degradation = value
                elif scenario == 'Wind gross-to-net loss':
                    cf *= (1 - value)
                elif scenario == 'CAPEX log-logistic':
                    z = (np.log(capex) - p['mu']) / p['sigma']
                    u = np.clip(ndtr(z), np.finfo(float).eps, 1 - np.finfo(float).eps)
                    scale = p['sigma'] * NormalDist().inv_cdf(.95) / logit(.95)
                    capex = np.exp(p['mu'] + scale * logit(u))
                elif scenario == 'CAPEX mean anchored':
                    capex = capex * p['tic'] / p['capex_mean']
                elif scenario == 'Wind FOM original unchanged':
                    fom = value
                if not 0 < cf <= 1:
                    raise ValueError(f'Invalid CF in sensitivity: {iso} {tech} {scenario}')
                values = (discounted_lcoe(capex, fom, cf, rate, years, p['vom'], degradation)
                          if degradation else lcoe(capex, fom, cf, rate, years, p['vom']))
                regional.append(values)
                add(iso, tech, scenario, value, 'DIAGNOSTIC', summarize(values), '')
            add('Central Asia', tech, scenario, value, 'DIAGNOSTIC',
                summarize(np.concatenate(regional)), 'Equal-country weights')

    for tech in TECHNOLOGIES:
        p = parameters['KAZ', tech]
        x = lcoe(draws['KAZ', tech][0], p['fom'], p['cf'], .063, p['years'], p['vom'])
        add('KAZ', tech, 'IRENA 2021 real WACC', .063, 'DIAGNOSTIC', summarize(x),
            'Historical real after-tax model benchmark for Kazakhstan only')

    observed = {(r['Country/area'], r['Technology'], r['Data Type']): r['Electricity statistics']
                for r in read_csv(RAW / 'IRENASTAT_2024_extract.csv') if r['Year'] == '2024'}
    for tech, label in [(PV, 'Solar photovoltaic'), (WIND, 'Onshore wind energy')]:
        samples = [draws[iso, tech][1] for iso in COUNTRIES]
        add('Central Asia', tech, 'Equal country weights', 2024, 'BASELINE',
            base_stats[tech], 'Year applies to comparison data only')
        for data_type in ('Electrical Installed Capacity (MW)', 'Electricity Generation (GWh)'):
            source = [observed.get((name, label, data_type), '..') for name in COUNTRIES.values()]
            weights = [0 if x == '..' else float(x) for x in source]
            missing = [iso for iso, x in zip(COUNTRIES, source) if x == '..']
            status = 'REPORTED_ONLY' if missing else 'COMPLETE'
            note = 'Unreported excluded: ' + ', '.join(missing) if missing else 'All five reported'
            add('Central Asia', tech, data_type, 2024, status,
                weighted_summary(samples, weights), note)
            for iso, raw, weight in zip(COUNTRIES, source, weights):
                weight_rows.append((iso, tech, data_type, 2024, raw, weight / sum(weights), status))
    write_csv(RESULTS / 'sensitivity_analysis.csv',
              ('Region', 'Technology', 'Scenario', 'Value', 'Status', *STATISTICS,
               'Delta_mean_vs_base', 'Note'), rows)
    write_csv(PROCESSED / 'regional_alternative_weights.csv',
              ('ISO3', 'Technology', 'Basis', 'Year', 'IRENASTAT_value', 'Weight', 'Status'),
              weight_rows)
