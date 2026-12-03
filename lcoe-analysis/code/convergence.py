import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr

from aggregate_region import pool
from calculate_lcoe import crf
from common import (HOURS, TECHNOLOGIES, STATISTICS, PROBABILITIES,
                     RESULTS, write_csv)
from monte_carlo import simulate, summarize

SIZES = (1_000, 5_000, 10_000, 50_000, 100_000)
SEEDS = (7301, 7302, 7303, 7304, 7305)


def exact_summary(rows):
    """Independent analytic mean and numerical inversion of the exact mixture CDF."""
    cf, fom, rate, years, vom, mu, sigma = np.array([
        [p[k] for k in ('cf', 'fom', 'rate', 'years', 'vom', 'mu', 'sigma')]
        for p in rows]).T
    factor = crf(rate[0], int(years[0])) / (HOURS * cf / 1000)
    offset = fom / (HOURS * cf / 1000) + vom

    def cdf(value):
        capex = np.maximum((value - offset) / factor, np.finfo(float).tiny)
        return ndtr((np.log(capex) - mu) / sigma).mean()

    upper = 2 * max(offset + factor * np.exp(mu + 5 * sigma))
    return (np.mean(offset + factor * np.exp(mu + sigma**2 / 2)),
            *(brentq(lambda x: cdf(x) - prob, min(offset), upper)
              for prob in PROBABILITIES))


def run(parameters):
    references = {key: exact_summary([p]) for key, p in parameters.items()}
    references.update({('Central Asia', tech): exact_summary(
        [p for (_, name), p in parameters.items() if name == tech]) for tech in TECHNOLOGIES})
    rows = []
    for seed in SEEDS:
        for n in SIZES:
            country = {key: costs for key, (_, costs) in simulate(parameters, n, seed).items()}
            groups = country.copy()
            groups.update({('Central Asia', tech): x for tech, x in pool(country).items()})
            for key, sample in groups.items():
                for stat, value, reference in zip(STATISTICS, summarize(sample), references[key]):
                    tolerance = max(1.0, .02 * reference)
                    error = value - reference
                    rows.append((*key, seed, n, len(sample), stat, value, reference, error,
                                 tolerance, abs(error) <= tolerance))
    write_csv(RESULTS / 'validation_summary.csv',
              ('Region', 'Technology', 'Seed', 'N_per_country', 'sample_size', 'Statistic',
               'Estimate', 'Exact_reference', 'Error', 'Tolerance', 'Pass'), rows)
    return {n: all(row[-1] for row in rows if row[3] == n) for n in SIZES}
