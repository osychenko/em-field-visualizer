"""Read-only dashboard for the four independent educational report types."""
import base64
import binascii
import json
import math
from pathlib import Path

from dash import Input, Output, State, dcc, html
import plotly.graph_objects as go
from plotly.subplots import make_subplots

REPORTS = {
    "synthetic_poisson_detector": ("Synthetic detector statistics", "detector-experiment.json"),
    "visible_light_references": ("Visible-light references", "optics-reference.json"),
    "nasa_charms_fused_silica_visible_table4": ("Published optical comparison", "optical-reference.json"),
    "synthetic_visible_spectrometer_uncertainty": ("Synthetic optical uncertainty", "optical-uncertainty.json"),
}
MAX_BYTES = 256 * 1024
RESULTS = Path(__file__).resolve().parent.parent / "results"


def parse_report(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Report exceeds 256 KiB")
    def invalid(value):
        raise ValueError("Non-finite JSON value")
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("Duplicate JSON key")
            obj[key] = value
        return obj
    try:
        report = json.loads(raw, parse_constant=invalid, object_pairs_hook=unique)
        if not isinstance(report, dict) or type(report.get("schema_version")) is not int or report["schema_version"] != 1:
            raise ValueError("Unsupported report schema")
        if report.get("experiment_id") not in REPORTS:
            raise ValueError("Unsupported experiment")
        def walk(value, depth=0):
            if depth > 12:
                raise ValueError("Report nesting too deep")
            if isinstance(value, dict):
                if len(value) > 100:
                    raise ValueError("Too many object fields")
                for key, item in value.items():
                    if len(key) > 200:
                        raise ValueError("Object key too long")
                    walk(item, depth+1)
            elif isinstance(value, list):
                if len(value) > 512:
                    raise ValueError("Too many array items")
                for item in value:
                    walk(item, depth+1)
            elif isinstance(value, str) and len(value) > 4096:
                raise ValueError("Text field too long")
            elif type(value) in (int, float) and not math.isfinite(value):
                raise ValueError("Non-finite number")
        walk(report)
        for key in ("configuration", "environment", "quantity_units", "result", "validation", "performance"):
            if not isinstance(report.get(key), dict):
                raise ValueError("Missing or invalid " + key)
        validation = report["validation"]
        checks = validation["checks"]
        if not isinstance(checks, list) or not 1 <= len(checks) <= 32:
            raise ValueError("Invalid validation checks")
        for check in checks:
            if not isinstance(check, dict) or type(check.get("passed")) is not bool or not isinstance(check.get("name"), str) or not isinstance(check.get("criterion"), str):
                raise ValueError("Invalid validation check")
        if type(validation.get("passed")) is not bool or validation["passed"] != all(c["passed"] for c in checks):
            raise ValueError("Inconsistent reported validation status")
        # Validate plot inputs before allowing the report to reach the UI.
        build_figure(report)
        return report
    except (KeyError, TypeError, OverflowError, RecursionError, UnicodeError) as exc:
        raise ValueError("Invalid report structure") from exc


def decode_upload(contents):
    if not isinstance(contents, str) or len(contents) > 4*((MAX_BYTES+2)//3)+256:
        raise ValueError("Upload exceeds 256 KiB")
    try:
        header, encoded = contents.split(",", 1)
        if not header.startswith("data:") or not header.endswith(";base64"):
            raise ValueError("Expected a JSON file upload")
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Invalid encoded upload") from exc
    return parse_report(raw)


def local_report(experiment):
    if experiment not in REPORTS:
        raise ValueError("Unknown experiment")
    path = RESULTS / REPORTS[experiment][1]
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES+1)
    report = parse_report(raw)
    if report["experiment_id"] != experiment:
        raise ValueError("Unexpected report type in selected file")
    return report


def series(rows, key, *, nullable=False, minimum=None):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 128:
        raise ValueError("Invalid plot row count")
    result = []
    for row in rows:
        value = row[key]
        if value is None and nullable:
            result.append(None)
            continue
        if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > 1e15:
            raise ValueError("Invalid numeric plot value")
        if minimum is not None and value < minimum:
            raise ValueError("Plot value below permitted minimum")
        result.append(value)
    return result


def build_figure(report):
    kind, result = report["experiment_id"], report["result"]
    def plot(rows, x, ys, *, minimum=None):
        fig = go.Figure()
        for key, label in ys:
            fig.add_scatter(x=series(rows, x, minimum=minimum),
                            y=series(rows, key, nullable=(key == "fano_factor")),
                            name=label, mode="lines+markers")
        return fig
    if kind == "synthetic_poisson_detector":
        rows = result["cases"]
        fig = make_subplots(rows=1, cols=2, subplot_titles=("Mean count", "Fano factor"))
        x = series(rows, "expected_counts_per_gate", minimum=0)
        if x != [1,4,16,64]:
            raise ValueError("Unexpected synthetic cases")
        fig.add_scatter(x=x, y=x, name="Expected", mode="lines", row=1, col=1)
        fig.add_scatter(x=x, y=series(rows,"observed_mean",minimum=0), name="Observed", mode="markers", row=1, col=1)
        fig.add_scatter(x=x, y=[1]*len(x), name="Ideal Fano factor", row=1, col=2)
        fig.add_scatter(x=x, y=series(rows,"fano_factor",nullable=True), name="Observed Fano factor", mode="markers", row=1, col=2)
        fig.update_xaxes(title_text="Expected synthetic counts per gate")
    elif kind == "visible_light_references":
        fig = make_subplots(rows=1, cols=3, subplot_titles=("Visible photon energy","Ideal polarizer","Midpoint error"))
        for col, key, x, y, label in ((1,"photons","wavelength_nm","energy_ev","Energy (eV)"),
                                     (2,"polarizer","angle_deg","relative_intensity","Relative intensity"),
                                     (3,"quadrature","subintervals","absolute_error","Absolute error")):
            rows = result[key]
            fig.add_scatter(x=series(rows,x,minimum=0),y=series(rows,y,minimum=0),name=label,mode="lines+markers",row=1,col=col)
            fig.update_yaxes(title_text=label,row=1,col=col)
        for col, label in enumerate(("Wavelength (nm)","Angle (degrees)","Subintervals"),1):
            fig.update_xaxes(title_text=label,row=1,col=col)
        fig.update_xaxes(type="log",row=1,col=3)
        fig.update_yaxes(type="log",row=1,col=3)
    elif kind == "nasa_charms_fused_silica_visible_table4":
        rows = result["rows"]
        x = series(rows,"wavelength_nm",minimum=0)
        fig = make_subplots(rows=1,cols=2,subplot_titles=("Published comparison","Residual"))
        for key,label in (("measured_index","Measured"),("published_reference_index","Published reference")):
            fig.add_scatter(x=x,y=series(rows,key),name=label,mode="lines+markers",row=1,col=1)
        fig.add_scatter(x=x,y=[1e6*v for v in series(rows,"residual")],name="Residual",mode="markers",row=1,col=2)
        fig.update_xaxes(title_text="Wavelength (nm)")
        fig.update_yaxes(title_text="Refractive index",row=1,col=1)
        fig.update_yaxes(title_text="Residual (×10⁻⁶)",row=1,col=2)
    elif kind == "synthetic_visible_spectrometer_uncertainty":
        hist = result["histogram"]
        edges = hist["error_bin_edges_nm"]
        counts = hist["counts"]
        if not isinstance(edges,list) or not isinstance(counts,list) or len(edges)!=61 or len(counts)!=60:
            raise ValueError("Unexpected histogram shape")
        if any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>10 for x in edges) or any(b<=a for a,b in zip(edges,edges[1:])):
            raise ValueError("Invalid histogram edges")
        if any(type(c) is not int or not 0<=c<=131072 for c in counts):
            raise ValueError("Invalid histogram counts")
        fig = make_subplots(rows=1,cols=3,subplot_titles=("Wavelength errors","Mean standard error","Simpson error"))
        fig.add_bar(x=[(a+b)/2 for a,b in zip(edges,edges[1:])],y=counts,name="Synthetic samples",row=1,col=1)
        for col,key,x,y in ((2,"monte_carlo","samples","mean_standard_error_nm"),(3,"quadrature","subintervals","absolute_error")):
            rows=result[key]
            fig.add_scatter(x=series(rows,x,minimum=1),y=series(rows,y,minimum=0),mode="lines+markers",name=y.replace("_"," "),row=1,col=col)
            fig.update_xaxes(type="log",row=1,col=col)
            fig.update_yaxes(type="log",row=1,col=col)
        for col,label in enumerate(("Error (nm)","Samples","Subintervals"),1):
            fig.update_xaxes(title_text=label,row=1,col=col)
        fig.update_yaxes(title_text="Count",row=1,col=1)
        fig.update_yaxes(title_text="Standard error (nm)",row=1,col=2)
        fig.update_yaxes(title_text="Absolute error",row=1,col=3)
    else:
        raise ValueError("Unsupported experiment")
    fig.update_layout(template="plotly_dark",height=440,margin=dict(l=50,r=25,t=55,b=55),legend=dict(orientation="h",y=-.25))
    return fig


def scientific_workspace():
    return html.Section([
        html.H2("Scientific experiments"),
        html.P("View precomputed, independent educational reports. No simulation runs from this page."),
        html.Div([
            dcc.RadioItems(id="science-kind", options=[{"label":name,"value":key} for key,(name,_) in REPORTS.items()],
                           value="synthetic_poisson_detector",className="science-options"),
            html.Button("Load local report",id="science-load",n_clicks=0),
            dcc.Upload(id="science-upload",children=html.Div("Upload experiment JSON (up to 256 KiB)"),
                       accept=".json,application/json",multiple=False,max_size=MAX_BYTES,className="science-upload"),
            html.P(id="science-status",role="status")
        ],className="science-controls"),
        html.Div(id="science-report"),
        html.Button("Download loaded JSON",id="science-save",n_clicks=0,disabled=True),
        dcc.Download(id="science-download"),
        dcc.Store(id="science-data",storage_type="memory"),
    ],id="science-workspace",className="stage",style={"display":"none"})


def report_components(report):
    checks=report["validation"]["checks"]
    def panel(title, value):
        return html.Details([html.Summary(title),html.Pre(json.dumps(value,indent=2,ensure_ascii=False))])
    return [
        html.H3(REPORTS[report["experiment_id"]][0]),
        html.P("Reported validation: " + ("PASS" if report["validation"]["passed"] else "FAIL") +
               " — uploaded report claims, not independently recomputed.",className="hint"),
        dcc.Graph(figure=build_figure(report),config={"displaylogo":False}),
        html.H3("Recorded validation checks"),
        html.Table([html.Thead(html.Tr([html.Th("Check"),html.Th("Status"),html.Th("Criterion")])),
                    html.Tbody([html.Tr([html.Td(c["name"]),html.Td("PASS" if c["passed"] else "FAIL"),html.Td(c["criterion"])]) for c in checks])],
                   className="science-table"),
        panel("Configuration and units",{"configuration":report["configuration"],"units":report["quantity_units"]}),
        panel("Environment and performance",{"environment":report["environment"],"performance":report["performance"]}),
        panel("Source, conditions and assumptions",{k:report[k] for k in ("scope","source","conditions","uncertainty") if k in report}),
    ]


def register_scientific(app):
    from dash import ctx
    @app.callback(Output("science-data","data"),Output("science-status","children"),
                  Input("science-load","n_clicks"),Input("science-upload","contents"),
                  State("science-kind","value"),prevent_initial_call=True)
    def load(clicks, contents, kind):
        try:
            report = decode_upload(contents) if ctx.triggered_id == "science-upload" else local_report(kind)
            return report, "Loaded " + REPORTS[report["experiment_id"]][0]
        except FileNotFoundError:
            return None, "Local report not found. Generate it with the CLI or upload its JSON."
        except (ValueError,OSError) as exc:
            return None, "Could not load report: " + str(exc)

    @app.callback(Output("science-report","children"),Output("science-save","disabled"),
                  Input("science-data","data"))
    def display(report):
        if report is None:
            return html.P("Select a local report or upload a supported JSON file."), True
        try:
            checked=parse_report(json.dumps(report,allow_nan=False).encode())
            return report_components(checked),False
        except (ValueError,TypeError):
            return html.P("Invalid stored report."),True

    @app.callback(Output("science-download","data"),Input("science-save","n_clicks"),
                  State("science-data","data"),prevent_initial_call=True)
    def download(clicks,report):
        if report is None:
            return None
        try:
            checked=parse_report(json.dumps(report,allow_nan=False).encode())
            return dict(content=json.dumps(checked,indent=2)+"\n",
                        filename=REPORTS[checked["experiment_id"]][1],type="application/json")
        except (ValueError,TypeError):
            return None
