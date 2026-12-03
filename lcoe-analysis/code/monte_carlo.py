import math
import random

import numpy as np

from calculate_lcoe import lcoe
from common import COUNTRIES, N, SEED, PROBABILITIES, TECHNOLOGIES
from prepare_parameters import fit


def summarize(sample):
    return (sample.mean(), *np.quantile(sample, PROBABILITIES, method='linear'))


def simulate(parameters, n=N, seed=SEED):
    """Replay the published MT19937 stream and scale common CAPEX by country."""
    rng = random.Random(seed)
    output = {}
    for tech in TECHNOLOGIES:
        reference = parameters['KGZ', tech]
        mu, sigma = fit(reference['low'], reference['high'])
        draws = []
        for _ in range(n):
            draws.append(math.exp(mu + sigma * rng.gauss(0, 1)))
            # Preserve the historical stream position. Capacity factor stays fixed.
            rng.gauss(0, 1)
        shared = np.asarray(draws)
        for iso in COUNTRIES:
            key = iso, tech
            p = parameters[key]
            capex = shared * (p['tic'] / p['global_tic'])
            output[key] = capex, lcoe(capex, p['fom'], p['cf'], p['rate'], p['years'], p['vom'])
    return output
