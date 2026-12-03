import numpy as np

from common import COUNTRIES, TECHNOLOGIES, PROBABILITIES


def pool(samples):
    return {tech: np.concatenate([samples[iso, tech] for iso in COUNTRIES])
            for tech in TECHNOLOGIES}


def weighted_summary(samples, weights):
    weights = np.asarray(weights, dtype=float)
    if not np.isfinite(weights).all() or np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError('Invalid regional weights')
    weights /= weights.sum()
    values = np.concatenate(samples)
    mass = np.concatenate([np.full(len(x), w / len(x)) for x, w in zip(samples, weights)])
    order = np.argsort(values)
    cdf = np.cumsum(mass[order])
    return (np.dot(values, mass), *values[order[np.searchsorted(cdf, PROBABILITIES)]])
