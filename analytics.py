import pandas as pd


def prepare(rows):
    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame
    frame["observation_date"] = pd.to_datetime(frame["observation_date"])
    frame = frame.sort_values("observation_date").reset_index(drop=True)
    frame["cpi_mom_pct"] = frame["cpi"].pct_change(fill_method=None) * 100
    frame["fedfunds_mom"] = frame["fedfunds"].diff()
    return frame


def summary(frame):
    if frame.empty:
        return {"months": 0, "latest_cpi": None, "latest_rate": None}
    latest = frame.iloc[-1]
    return {"months": len(frame), "latest_cpi": latest["cpi"],
            "latest_rate": latest["fedfunds"]}
