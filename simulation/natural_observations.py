"""Historical natural geomagnetic activity: fixed observational dataset only."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from dash import dcc, html
import plotly.graph_objects as go
from plotly.subplots import make_subplots

DATA = Path(__file__).with_name("data") / "may2024_kp.json"


def load_observations():
    dataset = json.loads(DATA.read_text(encoding="utf-8"))
    if dataset["schema_version"] != 1:
        raise ValueError("Unsupported observations schema")
    days = dataset["days"]
    if [d["date"] for d in days] != ["2024-05-10", "2024-05-11", "2024-05-12"]:
        raise ValueError("Unexpected archive date range")
    for day in days:
        values = day["kp_thirds"]
        if len(values) != 8 or any(type(v) is not int or not 0 <= v <= 27 for v in values):
            raise ValueError("Invalid three-hour Kp records")
        if type(day["ap"]) is not int or not 0 <= day["ap"] <= 400:
            raise ValueError("Invalid daily Ap record")
    return dataset


def kp_label(thirds):
    """Preserve conventional Kp notation rather than invented decimal precision."""
    whole, remainder = divmod(thirds, 3)
    return (f"{whole}o" if remainder == 0 else
            f"{whole}+" if remainder == 1 else f"{whole+1}-")


def observations_figure(dataset):
    times, values, labels, intervals = [], [], [], []
    dates, daily_ap = [], []
    for day in dataset["days"]:
        start = datetime.fromisoformat(day["date"]).replace(tzinfo=timezone.utc)
        dates.append(start + timedelta(hours=12))
        daily_ap.append(day["ap"])
        for i, thirds in enumerate(day["kp_thirds"]):
            left = start + timedelta(hours=3*i)
            right = left + timedelta(hours=3)
            times.append(left + timedelta(minutes=90))
            values.append(thirds/3)
            labels.append(kp_label(thirds))
            intervals.append(f"{left:%d %b %H:%M} – {right:%d %b %H:%M} UTC")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.13,
                        subplot_titles=("Planetary Kp · three-hour intervals", "Published daily Ap"))
    fig.add_trace(go.Bar(x=times, y=values, width=3*3600*1000,
                         customdata=list(zip(intervals, labels)),
                         hovertemplate="%{customdata[0]}<br>Kp: %{customdata[1]}<extra></extra>",
                         name="Observed Kp", marker_color="#7ac8e9"), row=1, col=1)
    fig.add_trace(go.Bar(x=dates, y=daily_ap, width=24*3600*1000,
                         hovertemplate="%{x|%d %b %Y}<br>Daily Ap: %{y}<extra></extra>",
                         name="Published Ap", marker_color="#e8b866"), row=2, col=1)
    fig.update_yaxes(range=[0, 9.5], dtick=1, title_text="Kp index", row=1, col=1)
    fig.update_yaxes(title_text="Ap index", rangemode="tozero", row=2, col=1)
    fig.update_xaxes(title_text="UTC", row=2, col=1)
    fig.update_layout(template="plotly_dark", height=520, showlegend=False,
                      margin=dict(l=65, r=25, t=55, b=55), bargap=0.05)
    return fig


def observations_panel():
    dataset = load_observations()
    source = dataset["source"]
    rows = [html.Tr([html.Td(d["date"]), html.Td(kp_label(max(d["kp_thirds"]))),
                     html.Td(str(d["ap"])),
                     html.Td(html.A("Daily source table", href=d["transcription_url"],
                                    target="_blank", rel="noopener noreferrer"))])
            for d in dataset["days"]]
    return html.Details([
        html.Summary("Natural space weather · historical observations"),
        html.H3(dataset["title"]),
        html.P("10–12 May 2024 UTC. Geomagnetic activity associated with solar storms. "
               "The planetary indices summarize observations; they are not local field strengths, "
               "spatial maps or predictions."),
        dcc.Graph(id="natural-observations-graph", figure=observations_figure(dataset),
                  config={"displaylogo": False, "responsive": True}),
        html.Table([html.Thead(html.Tr([html.Th("Date (UTC)"), html.Th("Peak Kp"),
                                        html.Th("Daily Ap"), html.Th("Transcription source")])),
                    html.Tbody(rows)], className="science-table"),
        html.P(["Data: ", html.A(source["citation"], href=source["doi"], target="_blank",
                                rel="noopener noreferrer"), " · ",
                html.A(source["license"], href=source["license_url"], target="_blank",
                       rel="noopener noreferrer"), "."]),
        html.P(source["transcription"], className="hint"),
        html.P(html.A("NASA CCMC historical event context", href=source["event_context"],
                      target="_blank", rel="noopener noreferrer")),
        html.P("Independent archive; the globe's schematic layers are not driven by these values.",
               className="hint"),
    ], id="natural-observations", className="natural-observations")
