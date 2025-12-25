"""Process Chandrayaan-2 CLASS Level-1 ZIP bundles into per-spectrum numpy archives.

Usage (PowerShell):
  python python/scripts/process_class_zip.py --zip-path class_2025Dec20T081225391.zip --output-dir data/class/l1_processed
"""
from __future__ import annotations

import argparse
import io
import json
import zipfile
from pathlib import Path
from typing import Dict, Optional, Tuple
import xml.etree.ElementTree as ET

import numpy as np
from astropy.io import fits

XRAY_WINDOWS_KEV: Dict[str, Tuple[float, float]] = {
    "Mg": (1.20, 1.40),  # Mg K-alpha ~1.25 keV
    "Al": (1.45, 1.65),  # Al K-alpha ~1.49 keV
    "Si": (1.70, 1.90),  # Si K-alpha ~1.74 keV
}


def integrate_counts(energy: np.ndarray, counts: np.ndarray, window: Tuple[float, float]) -> float:
    mask = (energy >= window[0]) & (energy <= window[1])
    if not np.any(mask):
        return 0.0
    # trapz captures area under the curve to smooth noise
    return float(np.trapz(counts[mask], energy[mask]))


def read_fits_from_zip(zf: zipfile.ZipFile, member: str):
    with zf.open(member) as fh:
        buf = io.BytesIO(fh.read())
    hdul = fits.open(buf, memmap=False)
    return hdul


def find_xml_flag(zf: zipfile.ZipFile, member: str) -> Optional[int]:
    xml_member = str(Path(member).with_suffix(".xml"))
    if xml_member not in zf.namelist():
        return None
    with zf.open(xml_member) as fh:
        data = fh.read()
    root = ET.fromstring(data)
    for elem in root.iter():
        tag = elem.tag.lower().split('}')[-1]
        if tag in {"solar_flare_flag", "solarflareflag", "solar_flare"}:
            try:
                return int(elem.text.strip())
            except (AttributeError, ValueError):
                return None
    return None


def infer_weight(flag: Optional[int]) -> float:
    if flag is None:
        return 1.0
    return 1.0 if flag == 0 else 0.3


def process_member(zf: zipfile.ZipFile, member: str, output_dir: Path) -> Optional[Dict]:
    hdul = read_fits_from_zip(zf, member)
    try:
        hdu = hdul[1] if len(hdul) > 1 else hdul[0]
        data = hdu.data
        if data is None:
            return None
        energy = np.asarray(data["ENERGY"], dtype=np.float32)
        counts = np.asarray(data["COUNTS"], dtype=np.float32)
        if energy.ndim > 1:
            energy = energy.reshape(-1)
        if counts.ndim > 1:
            counts = counts.reshape(-1)

        header = hdu.header
        lat = float(header.get("LAT", np.nan))
        lon = float(header.get("LON", np.nan))
        start_time = header.get("START_TIME") or header.get("START_TIM")
        stop_time = header.get("STOP_TIME") or header.get("STOP_TIM")
        exposure = float(header.get("EXPOSURE", header.get("INT_TIME", np.nan)))

        xml_flag = find_xml_flag(zf, member)
        weight = infer_weight(xml_flag)

        window_integrals = {
            element: integrate_counts(energy, counts, window)
            for element, window in XRAY_WINDOWS_KEV.items()
        }

        stem = Path(member).stem
        out_path = output_dir / f"{stem}.npz"
        np.savez_compressed(
            out_path,
            energy=energy,
            counts=counts,
            lat=np.float32(lat),
            lon=np.float32(lon),
            start_time=np.array(start_time or "", dtype=np.string_),
            stop_time=np.array(stop_time or "", dtype=np.string_),
            exposure=np.float32(exposure),
            solar_flare_flag=np.int32(xml_flag if xml_flag is not None else -1),
            weight=np.float32(weight),
            mg=np.float32(window_integrals["Mg"]),
            al=np.float32(window_integrals["Al"]),
            si=np.float32(window_integrals["Si"]),
        )

        record = {
            "output": str(out_path),
            "lat": lat,
            "lon": lon,
            "start_time": start_time,
            "stop_time": stop_time,
            "solar_flare_flag": xml_flag,
            "weight": weight,
            "integrals": window_integrals,
        }
        return record
    finally:
        hdul.close()


def main():
    parser = argparse.ArgumentParser(description="Convert CLASS Level-1 ZIP bundle into per-spectrum .npz files.")
    parser.add_argument("--zip-path", required=True, help="Path to CLASS Level-1 ZIP file (as downloaded from PRADAN)")
    parser.add_argument("--output-dir", required=True, help="Directory to store processed spectra")
    args = parser.parse_args()

    zip_path = Path(args.zip_path).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    if not zip_path.exists():
        raise FileNotFoundError(f"ZIP file not found: {zip_path}")

    records = []
    with zipfile.ZipFile(zip_path) as zf:
        fits_members = sorted([m for m in zf.namelist() if m.lower().endswith(".fits")])
        if not fits_members:
            raise RuntimeError("No FITS files found inside the ZIP bundle")
        for idx, member in enumerate(fits_members, start=1):
            print(f"[{idx}/{len(fits_members)}] Processing {member} ...")
            rec = process_member(zf, member, output_dir)
            if rec:
                records.append(rec)

    manifest_path = output_dir / f"{zip_path.stem}_manifest.json"
    manifest = {
        "source_zip": str(zip_path),
        "count": len(records),
        "records": records,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2))
    print(f"Saved {len(records)} spectra to {output_dir}")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
