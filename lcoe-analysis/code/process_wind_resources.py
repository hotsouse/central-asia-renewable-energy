from zipfile import ZipFile
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.windows import Window, bounds
import shapefile

from common import COUNTRIES, RAW, PROCESSED, sha256, write_csv

EARTH_RADIUS_KM = 6371.0088


def shapes(layer):
    with ZipFile(RAW / f'{layer}.zip') as archive:
        with archive.open(f'{layer}.shp') as geometry, archive.open(f'{layer}.dbf') as table:
            reader = shapefile.Reader(shp=geometry, dbf=table)
            return [(item.record.as_dict(), item.shape.bbox, item.shape.__geo_interface__)
                    for item in reader.iterShapeRecords()]


def masks():
    return ({record['ADM0_A3']: geometry for record, _, geometry in
             shapes('ne_10m_admin_0_countries') if record['ADM0_A3'] in COUNTRIES},
            [(box, geometry) for _, box, geometry in shapes('ne_10m_lakes')])


def overlaps(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def cell_area(transform, nrows):
    north = np.radians(transform.f + transform.e * np.arange(nrows))
    south = north + np.radians(transform.e)
    return EARTH_RADIUS_KM ** 2 * np.radians(transform.a) * (np.sin(north) - np.sin(south))


def spatial_mean(path, country, lakes, wind):
    total = valid_area = land_area = 0.0
    cells = negatives = 0
    minimum, maximum = np.inf, -np.inf
    with rasterio.open(path) as dataset:
        t = dataset.transform
        if (dataset.crs.to_epsg() != 4326 or dataset.count != 1 or not t.is_rectilinear
                or t.a <= 0 or t.e >= 0 or t.b or t.d
                or dataset.scales != (1.0,) or dataset.offsets != (0.0,)):
            raise ValueError(f'Unsupported raster layout: {path.name}')
        relevant = [(box, g) for box, g in lakes if overlaps(box, dataset.bounds)]
        for start in range(0, dataset.height, 128):
            window = Window(0, start, dataset.width, min(dataset.height - start, 128))
            transform = dataset.window_transform(window)
            values = dataset.read(1, window=window, masked=True)
            box = bounds(window, t)
            polygons = [(country, 1)] + [(g, 0) for b, g in relevant if overlaps(b, box)]
            land = rasterize(polygons, out_shape=values.shape, transform=transform,
                             dtype='uint8', all_touched=False).astype(bool)
            valid = land & ~np.ma.getmaskarray(values) & np.isfinite(values.data)
            if not wind:
                valid &= values.data > 0
            weights = cell_area(transform, values.shape[0])
            land_area += np.dot(land.sum(axis=1), weights)
            valid_area += np.dot(valid.sum(axis=1), weights)
            selected = values.data[valid]
            cells += selected.size
            if selected.size:
                minimum = min(minimum, float(selected.min()))
                maximum = max(maximum, float(selected.max()))
                negatives += np.count_nonzero(selected < 0)
                rows = np.where(valid, np.maximum(values.data, 0), 0).sum(axis=1, dtype='float64')
                total += np.dot(rows, weights)
        if valid_area <= 0 or valid_area / land_area < .98:
            raise ValueError(f'Insufficient land-mask coverage: {path.name}')
        if (wind and (minimum < -.01 or maximum > 1)) or (not wind and maximum >= 4000):
            raise ValueError(f'Unexpected raster units or values: {path.name}')
        return (total / valid_area, cells, valid_area, land_area, negatives, minimum,
                maximum, dataset.crs.to_string(), *dataset.res, dataset.nodata,
                dataset.width, dataset.height, str(dataset.tags()), sha256(path))


def process(geography, output_dir=PROCESSED):
    countries, lakes = geography
    rows = {}
    for iso in COUNTRIES:
        rows[iso] = spatial_mean(RAW / f'{iso}_capacity-factor_IEC2.tif',
                                 countries[iso], lakes, wind=True)
    write_csv(output_dir / 'wind_resources.csv',
              ('ISO3', 'gross_cf', 'cells', 'valid_km2', 'mask_km2', 'clipped_negative',
               'raw_min', 'raw_max', 'crs', 'x_deg', 'y_deg', 'nodata', 'width',
               'height', 'tags', 'sha256'), ((iso, *row) for iso, row in rows.items()))
    return {iso: row[0] for iso, row in rows.items()}
