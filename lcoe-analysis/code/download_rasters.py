"""Retrieve and verify the ten GeoTIFFs required for the full resource run."""
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

from common import RAW, ROOT, read_csv, sha256


def main():
    for row in read_csv(ROOT / 'data/input_manifest.csv'):
        if row['availability'] != 'Raster download':
            continue
        destination = ROOT / row['file']
        if destination.parent != RAW or not row['source_url'].startswith('https://'):
            raise ValueError(f'Unexpected raster manifest entry: {destination.name}')
        if destination.exists():
            if sha256(destination) != row['sha256']:
                raise ValueError(f'{destination.name}: checksum mismatch; move this file before retrying')
            print(f'{destination.name}: verified local copy')
            continue

        with TemporaryDirectory(dir=RAW, prefix='.raster-') as working:
            download = Path(working) / 'payload'
            candidate = Path(working) / destination.name
            with urlopen(row['source_url'], timeout=90) as response, download.open('wb') as out:
                copyfileobj(response, out, length=1024 * 1024)
            if row['archive_member']:
                with ZipFile(download) as source:
                    matching = [name for name in source.namelist()
                                if Path(name).name == row['archive_member']]
                    if len(matching) != 1:
                        raise ValueError(f'{destination.name}: expected one {row["archive_member"]}')
                    with source.open(matching[0]) as content, candidate.open('wb') as out:
                        copyfileobj(content, out, length=1024 * 1024)
            else:
                candidate = download
            if sha256(candidate) != row['sha256']:
                raise ValueError(f'{destination.name}: source changed; obtain the archived snapshot')
            candidate.replace(destination)
        print(f'{destination.name}: downloaded and verified')


if __name__ == '__main__':
    main()
