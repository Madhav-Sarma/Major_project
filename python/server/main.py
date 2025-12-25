from typing import Dict, Any
from fastapi import FastAPI
from pydantic import BaseModel
import torch
import numpy as np

from python.models.multimodal_unet import MultiModalUNet
from python.server.utils.data_io import load_optical_patch, load_sparse_xrf, load_confidence_weights

app = FastAPI(title="Lunar Elemental Mapping API")


class PredictRequest(BaseModel):
    lat: float
    lon: float
    patch_size_px: int = 128


# Initialize model once (CPU for boilerplate)
model = MultiModalUNet()
model.eval()


@app.post("/predict")
async def predict(req: PredictRequest) -> Dict[str, Any]:
    # Load inputs
    optical_np = load_optical_patch(req.lat, req.lon, req.patch_size_px)  # 1xHxW
    xrf_np = load_sparse_xrf(req.lat, req.lon, req.patch_size_px)        # 3xHxW

    # To torch
    optical = torch.from_numpy(optical_np).unsqueeze(0)  # NxCxHxW -> 1x1xHxW
    xrf = torch.from_numpy(xrf_np).unsqueeze(0)          # 1x3xHxW

    with torch.no_grad():
        preds = model(xrf, optical)  # 1x3xHxW

    preds_np = preds.squeeze(0).detach().cpu().numpy()  # 3xHxW

    # Convert to lists for JSON
    mg_map = preds_np[0].tolist()
    al_map = preds_np[1].tolist()
    si_map = preds_np[2].tolist()

    return {
        "lat": req.lat,
        "lon": req.lon,
        "resolution_km": 12.5,
        "abundance": {
            "Mg": mg_map,
            "Al": al_map,
            "Si": si_map,
        },
        "shape": [req.patch_size_px, req.patch_size_px],
    }
