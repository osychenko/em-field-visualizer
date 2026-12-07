"""Independent qualitative classroom illustrations.

Fixed schematic stages, no physical time, transport, conductivity values,
source strengths, atmospheric profiles, or radiation/EMP predictions.
"""
import plotly.graph_objects as go


def story(kind):
    if kind == "ionization":
        return [
            ("Neutral atom", "The atom has balanced positive and negative charge.",
             [(0,0,"positive core"),(.35,0,"bound electron")]),
            ("Energy supplied", "Energy may release a bound electron.",
             [(0,0,"positive core"),(.35,0,"bound electron")]),
            ("Ion and electron", "The positive ion and free electron together conserve charge.",
             [(0,0,"positive ion"),(2,0,"free electron")]),
        ]
    if kind == "separation":
        return [
            ("Balanced charges", "The schematic object has equal positive and negative charges.",
             [(x,y,s) for x in (-1.5,-.5,.5,1.5) for y,s in ((.35,"+"),(-.35,"−"))]),
            ("Polarized object", "In this classroom electrostatic example, charges redistribute without changing the total charge.",
             [(x,y,s) for x,s in ((-1.6,"−"),(1.6,"+")) for y in (-.6,-.2,.2,.6)]),
        ]
    if kind == "conductivity":
        return [
            ("Open circuit", "Mobile carriers remain present, but the open switch interrupts steady current.",
             [(x,0,"carrier") for x in (-1.5,-.5,.5,1.5)]),
            ("Closed circuit", "A connected source and closed conducting path permit current.",
             [(x,0,"carrier") for x in (-1.5,-.5,.5,1.5)]),
        ]
    raise ValueError("Unknown classroom illustration")


def _wrap(text):
    from textwrap import wrap
    return "<br>".join(wrap(text, width=58))


def build(kind):
    if kind == "conductivity":
        from circuit_visualization import build_circuit
        return build_circuit()
    stages=story(kind)
    fig=go.Figure()
    # Fixed backgrounds are visual context only.
    if kind == "ionization":
        fig.add_shape(type="circle",x0=-.8,x1=.8,y0=-.8,y1=.8,
                      line=dict(color="#64748b",dash="dot"))
    elif kind == "separation":
        fig.add_shape(type="rect",x0=-2,x1=2,y0=-.85,y1=.85,
                      line=dict(color="#64748b"),fillcolor="rgba(100,116,139,.12)")
    else:
        fig.add_shape(type="path",path="M -2,0 L -2,-1 L 2,-1 L 2,0",
                      line=dict(color="#94a3b8",width=3))
        fig.add_annotation(x=0,y=-1,text="Classroom circuit source",
                           showarrow=False,bgcolor="#172335",font=dict(color="#e2e8f0"))
    def traces(i):
        title,description,points=stages[i]
        colors=["#38bdf8" if s in ("bound electron","free electron","−","carrier")
                else "#fbbf24" for _,_,s in points]
        symbols=["−" if s in ("bound electron","free electron","−") else
                 "+" if s != "carrier" else "" for _,_,s in points]
        data=[go.Scatter(x=[x for x,_,_ in points],y=[y for _,y,_ in points],
            mode="markers+text",text=symbols,textposition="middle center",
            textfont=dict(color="#0f172a",size=15),
            marker=dict(size=30,color=colors),customdata=[s for _,_,s in points],
            hovertemplate="%{customdata}<extra></extra>",showlegend=False)]
        if kind=="conductivity":
            xs=[-2,-.25,None,.25,2] if i==0 else [-2,2]
            ys=[0,0,None,0,0] if i==0 else [0,0]
            data.append(go.Scatter(x=xs,y=ys,mode="lines",
                line=dict(color="#94a3b8",width=3),showlegend=False))
        data.append(go.Scatter(x=[0],y=[1.45],mode="text",text=[title],
            textfont=dict(size=21,color="#e2e8f0"),showlegend=False,hoverinfo="skip"))
        data.append(go.Scatter(x=[0],y=[-1.6],mode="text",
            text=[_wrap(description)],
            textfont=dict(size=12,color="#cbd5e1"),showlegend=False,hoverinfo="skip"))
        return data
    fig.add_traces(traces(0))
    fig.frames=[go.Frame(name=str(i),data=traces(i),traces=list(range(len(fig.data))))
                for i in range(len(stages))]
    stop=dict(mode="immediate",frame=dict(duration=0,redraw=True),transition=dict(duration=0))
    names={"ionization":"Gas ionization — single atom illustration",
           "separation":"Charge separation — electrostatic illustration",
           "conductivity":"Electrical conductivity — classroom circuit"}
    fig.update_layout(template="plotly_dark",title=dict(text=names[kind],x=.03),
        height=650,margin=dict(t=80,l=20,r=20,b=100),
        sliders=[dict(active=0,currentvalue=dict(prefix="Storyboard: "),
            steps=[dict(label=str(i+1),method="animate",args=[[str(i)],stop])
                   for i in range(len(stages))])])
    fig.update_xaxes(range=[-3.4,3.4],visible=False)
    fig.update_yaxes(range=[-2,2],visible=False)
    return fig
