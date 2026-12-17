import plotly.graph_objects as go
from plotly.subplots import make_subplots
from plotly.offline import plot


def render(frame):
    dates = frame["observation_date"].dt.strftime("%b %Y")
    line = make_subplots(specs=[[{"secondary_y": True}]])
    line.add_trace(go.Scatter(x=dates, y=frame["cpi"], name="CPI index",
                              line={"color": "#2673b8"}), secondary_y=False)
    line.add_trace(go.Scatter(x=dates, y=frame["fedfunds"], name="Fed funds (%)",
                              line={"color": "#e28b26"}), secondary_y=True)
    line.add_trace(go.Scatter(x=dates, y=frame["sp500"], name="S&P 500 (monthly close)",
                              yaxis="y3", line={"color": "#25845a"}))
    line.update_layout(title="Inflation, interest rates, and stock market",
        hovermode="x unified", margin={"r": 110},
        yaxis3={"title": "S&P 500", "overlaying": "y", "side": "right",
                "anchor": "free", "position": 0.92, "showgrid": False,
                "ticklabelposition": "inside", "tickfont": {"color": "#25845a"}})
    line.update_yaxes(title_text="CPI index", secondary_y=False)
    line.update_yaxes(title_text="Fed funds (%)", secondary_y=True)
    bars = go.Figure()
    bars.add_bar(x=dates, y=frame["cpi_mom_pct"], name="CPI change (%)")
    bars.add_bar(x=dates, y=frame["fedfunds_mom"], name="Fed funds change (pp)")
    bars.update_layout(title="Month-over-month changes", barmode="group")
    return (plot(line, output_type="div", include_plotlyjs=True),
            plot(bars, output_type="div", include_plotlyjs=False))
