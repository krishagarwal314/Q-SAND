"""
Simulation Router
=================

POST /api/simulate — What-If anomaly simulation.
Varies packet_count_5s and mean_packet_size across user-specified ranges
while holding all other features at their training-set medians, then
runs each combination through the full preprocessing → model pipeline.
"""

import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException
from schemas.requests import SimulateRequest
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["simulate"])

SESSIONS = None

def set_sessions(sessions):
    global SESSIONS
    SESSIONS = sessions

@router.post("/simulate")
async def simulate(request: SimulateRequest):
    """
    What-if simulation: vary packet_count_5s and mean_packet_size,
    hold everything else at training median, predict anomaly probability.
    """
    session = SESSIONS.get(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    model_entry = session.get("models", {}).get(request.model_id)
    if not model_entry:
        raise HTTPException(status_code=404, detail="Model not found.")

    model = model_entry["model"]
    preprocessor = session.get("preprocessor")
    var_selector = session.get("var_selector")

    if not preprocessor or not preprocessor._is_fitted:
        raise HTTPException(status_code=422, detail="Preprocessor not fitted. Train a model first.")

    try:
        # Get the raw (pre-preprocessing) dataframe to compute medians
        raw_df = session["dataframe"].copy()

        # Drop identifiers like the preprocessor does
        useless_ids = ["frame.time", "ip.src_host", "ip.dst_host", "arp.src.hw_mac", "arp.dst.hw_mac"]
        raw_df = raw_df.drop(columns=[c for c in useless_ids if c in raw_df.columns], errors='ignore')
        if "label" in raw_df.columns:
            raw_df = raw_df.drop(columns=["label"])

        # Compute median baseline for each numeric column
        numeric_cols = raw_df.select_dtypes(include=[np.number]).columns.tolist()
        medians = raw_df[numeric_cols].median().to_dict()

        vary_counts = sorted(request.vary_packet_count)
        vary_sizes = sorted(request.vary_mean_packet_size)

        # Build synthetic rows: one per (packet_count, mean_packet_size) combination
        rows = []
        for count in vary_counts:
            for size in vary_sizes:
                row = medians.copy()
                if "packet_count_5s" in row:
                    row["packet_count_5s"] = count
                if "mean_packet_size" in row:
                    row["mean_packet_size"] = size
                # Also set packet_size to mean_packet_size for consistency
                if "packet_size" in row:
                    row["packet_size"] = size
                rows.append(row)

        sim_df = pd.DataFrame(rows)

        # Run through the same preprocessing pipeline used during training
        processed = preprocessor.transform(sim_df)

        # Apply VarianceThreshold feature selection if it was used during training
        if var_selector is not None:
            processed = pd.DataFrame(
                var_selector.transform(processed),
                columns=[processed.columns[i] for i in var_selector.get_support(indices=True)]
            )

        # Get anomaly probabilities
        probas = model.predict_proba(processed)[:, 1]

        # Build results list
        results = []
        idx = 0
        for count in vary_counts:
            for size in vary_sizes:
                results.append({
                    "packet_count_5s": count,
                    "mean_packet_size": size,
                    "anomaly_prob": round(float(probas[idx]), 4),
                })
                idx += 1

        # Build heatmap data (x = sizes, y = counts, z = probabilities)
        z = []
        idx = 0
        for count in vary_counts:
            row = []
            for size in vary_sizes:
                row.append(round(float(probas[idx]), 4))
                idx += 1
            z.append(row)

        heatmap_data = {
            "x": vary_sizes,
            "y": vary_counts,
            "z": z,
        }

        logger.info(f"Simulation complete: {len(results)} combinations, "
                     f"prob range [{min(probas):.4f}, {max(probas):.4f}]")

        return {
            "results": results,
            "heatmap_data": heatmap_data,
        }

    except Exception as e:
        logger.exception("Simulation failed")
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")
