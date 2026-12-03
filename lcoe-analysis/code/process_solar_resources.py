from openpyxl import load_workbook

from common import COUNTRIES, RAW, PROCESSED, DAYS, HOURS, write_csv
from process_wind_resources import spatial_mean


def process(geography, output_dir=PROCESSED):
    countries, lakes = geography
    workbook = load_workbook(RAW / 'solargis_pvout_level1_extract.xlsx',
                             data_only=True, read_only=True)
    primary, check = [
        {row[0]: (i, row) for i, row in enumerate(workbook[name].values, 1)
         if row[0] in COUNTRIES}
        for name in ('Country indicators', 'Summary statistics')]
    workbook.close()
    rows = []
    for iso in COUNTRIES:
        index, row = primary[iso]
        check_index, check_row = check[iso]
        daily = row[11]
        if daily != check_row[15] or not 0 < row[7] <= 1:
            raise ValueError(f'Level 1 source mismatch: {iso}')
        annual = daily * DAYS
        raster, cells, area, *_ = spatial_mean(RAW / f'{iso}_PVOUT.tif', countries[iso],
                                               lakes, wind=False)
        rows.append((iso, f'L{index}', f'P{check_index}', row[7], daily, annual,
                     annual / HOURS, raster, raster / annual - 1, cells, area))
    write_csv(output_dir / 'solar_resources.csv',
              ('ISO3', 'Country indicators', 'Summary statistics', 'level1_area_fraction',
               'daily_kWh_per_kWp_DC', 'annual_kWh_per_kWp_DC', 'cf_AC_over_DC',
               'unfiltered_raster_kWh_per_kWp_DC', 'raster_relative_difference',
               'raster_valid_cells', 'raster_valid_km2'), rows)
    return {row[0]: row[6] for row in rows}
