from argparse import ArgumentParser
import json
import os
from pathlib import Path
import sys
import tempfile

sys.dont_write_bytecode = True

from aggregate_region import pool
from calculate_lcoe import lcoe
from common import ROOT, PROCESSED, RESULTS, KEYS, PV, WIND, STATISTICS, N, SEED, read_csv, verify_inputs, write_csv
from convergence import run as convergence
from monte_carlo import simulate, summarize
from prepare_parameters import prepare
from process_solar_resources import process as process_solar
from process_wind_resources import masks, process as process_wind
from sensitivity import run as sensitivity


def main():
    parser = ArgumentParser(description='Reproduce Central Asia LCOE from the frozen parameters or source rasters.')
    parser.add_argument('--numeric-only', action='store_true', help='Skip all figure exports.')
    parser.add_argument('--from-raw', action='store_true', help='Recalculate resource CF and parameters after verifying source rasters.')
    args = parser.parse_args()
    verify_inputs(from_raw=args.from_raw)
    for folder in ('data/processed', 'outputs'):
        (ROOT / folder).mkdir(exist_ok=True)
    if args.from_raw:
        geometry = masks()
        with tempfile.TemporaryDirectory(prefix='lcoe-resource-build-') as temp:
            directory = Path(temp)
            parameters = prepare(process_solar(geometry, directory),
                                 process_wind(geometry, directory), directory)
    else:
        rows = read_csv(PROCESSED / 'parameters.csv')
        values = ('cf', 'tic', 'global_tic', 'fom', 'rate', 'vom', 'low', 'high',
                  'mu', 'sigma', 'capex_mean')
        parameters = {
            (row['ISO3'], row['Technology']):
                {name: float(row[name]) for name in values} | {'years': int(row['years'])}
            for row in rows
        }
        if set(parameters) != set(KEYS) or len(rows) != len(KEYS):
            raise ValueError('Unexpected country and technology keys in processed parameters')
    draws = simulate(parameters)
    samples = pool({key: pair[1] for key, pair in draws.items()})
    summary = {tech: summarize(sample) for tech, sample in samples.items()}
    write_csv(RESULTS / 'country_mc_samples.csv',
              ('ISO3', 'Technology', 'Draw', 'CAPEX_USD2025_kW', 'LCOE_USD2025_MWh'),
              ((*key, i, capex, cost) for key, (capexs, costs) in draws.items()
               for i, (capex, cost) in enumerate(zip(capexs, costs), 1)))
    points = {key: lcoe(p['tic'], p['fom'], p['cf'], p['rate'], p['years'], p['vom'])
              for key, p in parameters.items()}
    write_csv(RESULTS / 'country_summary.csv',
              ('ISO3', 'Technology', *STATISTICS, 'N', 'CF', 'Point_at_TIC'),
              ((*key, *summarize(pair[1]), N, parameters[key]['cf'], points[key]) for key, pair in draws.items()))
    write_csv(RESULTS / 'regional_summary.csv',
              ('Technology', *STATISTICS, 'N', 'Weight per country'),
              ((tech, *summary[tech], len(samples[tech]), .2) for tech in (WIND, PV)))
    write_csv(RESULTS / 'regional_mc_samples.csv',
              ('Solar_PV_LCOE_USD2025_MWh', 'Onshore_Wind_LCOE_USD2025_MWh'),
              zip(samples[PV], samples[WIND]))
    verdict = convergence(parameters)
    sensitivity(parameters, draws)
    if not args.numeric_only:
        with tempfile.TemporaryDirectory(prefix='lcoe-matplotlib-') as cache:
            os.environ.setdefault('MPLCONFIGDIR', cache)
            from plot_figure3 import draw
            draw(summary)
    print(json.dumps({'seed': SEED, 'n_per_country': N, 'convergence_all_groups': verdict}))


if __name__ == '__main__':
    main()
