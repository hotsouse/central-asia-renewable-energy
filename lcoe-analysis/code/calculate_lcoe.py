import numpy as np

from common import HOURS, RATE, LIFE


def crf(rate, years):
    return rate / -np.expm1(-years * np.log1p(rate)) if rate else 1 / years


def lcoe(capex, fom, cf, rate=RATE, years=LIFE, vom=0):
    if not 0 < cf <= 1:
        raise ValueError(f'CF outside (0,1]: {cf}')
    return (np.asarray(capex) * crf(rate, years) + fom) / (HOURS * cf / 1000) + vom


def discounted_lcoe(capex, fom, cf, rate=RATE, years=LIFE, vom=0, degradation=0):
    annual = [HOURS * cf / 1000 * (1 - degradation) ** (year - 1)
              for year in range(1, years + 1)]
    discount = [(1 + rate) ** -year for year in range(1, years + 1)]
    energy = sum(e * d for e, d in zip(annual, discount))
    return (np.asarray(capex) + sum((fom + vom * e) * d for e, d in zip(annual, discount))) / energy
