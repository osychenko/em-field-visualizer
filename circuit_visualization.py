"""Schematic DC circuit with illustrative electron drift; no calibrated time."""
import plotly.graph_objects as go

CLOSED_FRAMES = 24


def carrier_positions(frame):
    if frame == 0:
        return [-1.5,-.65,.65,1.5]
    return [-1.8+((i*.9+(frame-1)*.9/CLOSED_FRAMES)%3.6) for i in range(4)]


def build_circuit():
    fig=go.Figure()
    # Source on the bottom wire, positive terminal at right.
    wire=dict(color="#a9bacc",width=3)
    fig.add_shape(type="path",path="M -2,0 L -2,-1.2 L -.15,-1.2",line=wire)
    fig.add_shape(type="path",path="M .15,-1.2 L 2,-1.2 L 2,-.85 L 1.86,-.76 L 2.14,-.65 L 1.86,-.54 L 2.14,-.43 L 2,-.34 L 2,0",line=wire)
    fig.add_shape(type="line",x0=-.15,x1=-.15,y0=-1.34,y1=-1.06,line=wire)
    fig.add_shape(type="line",x0=.15,x1=.15,y0=-1.46,y1=-.94,line=wire)
    fig.add_annotation(x=-.35,y=-1.44,text="−",showarrow=False,font=dict(size=17))
    fig.add_annotation(x=.35,y=-1.44,text="+",showarrow=False,font=dict(size=17))
    fig.add_annotation(x=0,y=-1.7,text="DC voltage source",showarrow=False)
    fig.add_annotation(x=2.2,y=-.6,text="Resistor",showarrow=False,xanchor="left")
    fig.add_shape(type="line",x0=-2,x1=-.25,y0=0,y1=0,line=wire)
    fig.add_shape(type="line",x0=.25,x1=2,y0=0,y1=0,line=wire)
    fig.add_annotation(x=0,y=.65,text="Switch",showarrow=False)

    def traces(frame):
        closed=frame>0
        # The open switch is drawn as a tilted blade; the contact stays visible.
        switch=go.Scatter(x=[-.25,.25],y=[0,0 if closed else .35],
            mode="lines",line=dict(color="#fbbf24",width=4),showlegend=False)
        contacts=go.Scatter(x=[-.25,.25],y=[0,0],mode="markers",
            marker=dict(size=9,color="#fbbf24"),showlegend=False)
        carriers=go.Scatter(x=carrier_positions(frame),y=[0]*4,mode="markers+text",
            text=["−"]*4,textposition="middle center",textfont=dict(color="#081a2b",size=13),
            marker=dict(size=19,color="#38bdf8"),name="Electrons",
            hovertemplate="Illustrative mobile electron<extra></extra>")
        arrows=go.Scatter(x=[-1.6,1.6] if closed else [],y=[.28,.28] if closed else [],
            mode="markers",marker=dict(symbol="triangle-right",size=12,color="#38bdf8"),
            name="Electron drift")
        current=go.Scatter(x=[-1.6,1.6] if closed else [],y=[-.28,-.28] if closed else [],
            mode="markers",marker=dict(symbol="triangle-left",size=12,color="#fbbf24"),
            name="Conventional current")
        label=go.Scatter(x=[0],y=[1.05],mode="text",showlegend=False,
            text=["Closed circuit · drift illustrated" if closed else "Open circuit · no steady current"],
            textfont=dict(size=18,color="#e2e8f0"),hoverinfo="skip")
        return [switch,contacts,carriers,arrows,current,label]

    fig.add_traces(traces(0))
    fig.frames=[go.Frame(name=str(i),data=traces(i),traces=list(range(6)))
                for i in range(CLOSED_FRAMES+1)]
    stop=dict(mode="immediate",frame=dict(duration=0,redraw=True),transition=dict(duration=0))
    play=dict(mode="immediate",frame=dict(duration=90,redraw=True),transition=dict(duration=0))
    fig.update_layout(template="plotly_dark",height=650,
        title=dict(text="Electrical conductivity | DC classroom circuit<br><sup>Illustrative drift, not physical time or current magnitude</sup>",x=.03),
        margin=dict(t=90,l=20,r=20,b=110),legend=dict(orientation="h",y=-.12),
        updatemenus=[dict(type="buttons",x=.02,y=-.035,buttons=[
            dict(label="Open switch",method="animate",args=[["0"],stop]),
            dict(label="Close & show drift",method="animate",args=[[str(i) for i in range(1,CLOSED_FRAMES+1)],play]),
            dict(label="Pause",method="animate",args=[[None],stop])])])
    fig.update_xaxes(range=[-3.1,3.1],visible=False)
    fig.update_yaxes(range=[-2,1.5],visible=False,scaleanchor="x",scaleratio=1)
    return fig
