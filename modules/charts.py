"""Interactive Plotly charts. Every value comes from the user's sequence."""

import plotly.graph_objects as go

from modules.analysis import Composition
from modules.config import BASE_COLOURS
from modules.orf import ORF

# GC is the figure of interest, so it gets the accent colour and AT stays quiet.
# Single bases use BASE_COLOURS, so these two must not look like any base.
GC_COLOUR = "#22D3EE"
AT_COLOUR = "#64748B"
N_COLOUR = "#33445c"
ORF_COLOUR = "#2DD4BF"
PANEL = "#101E30"
GRID = "#1E3048"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"


def _style(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=16, t=16, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=14, color=TEXT),
        hoverlabel=dict(bgcolor=PANEL, bordercolor=GRID, font=dict(color=TEXT)),
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", font=dict(color=MUTED)),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=MUTED), automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=MUTED), automargin=True)
    return fig


def nucleotide_chart(comp: Composition) -> go.Figure:
    names = {"A": "Adenine", "T": "Thymine", "G": "Guanine", "C": "Cytosine", "N": "Ambiguous"}
    counts = comp.counts
    fig = go.Figure(
        go.Bar(
            x=[f"{names[b]} ({b})" for b in counts],
            y=list(counts.values()),
            marker=dict(color=[BASE_COLOURS[b] for b in counts], cornerradius=4),
            text=[f"{v:,}" for v in counts.values()],
            textposition="outside",
            cliponaxis=False,
            customdata=[100 * v / comp.length for v in counts.values()],
            hovertemplate="%{x}<br>%{y:,} bases<br>%{customdata:.2f}% of sequence<extra></extra>",
            width=0.55,
        )
    )
    fig.update_yaxes(title=dict(text="Bases", font=dict(color=MUTED)), rangemode="tozero")
    # Leave room above the tallest bar for its label.
    fig.update_yaxes(range=[0, max(counts.values()) * 1.15])
    fig.update_xaxes(showgrid=False)
    return _style(fig, 320)


def gc_at_chart(comp: Composition) -> go.Figure:
    parts = [
        ("G + C", comp.gc_percent, GC_COLOUR, "#04202a"),
        ("A + T", comp.at_percent, AT_COLOUR, "#ffffff"),
    ]
    if comp.n:
        parts.append(("N", comp.n_percent, N_COLOUR, "#ffffff"))
    fig = go.Figure()
    for name, value, colour, text_colour in parts:
        fig.add_bar(
            x=[value], y=[""], name=name, orientation="h",
            marker=dict(color=colour, line=dict(color=PANEL, width=2)),
            text=[f"{value:.1f}%"] if value >= 8 else None,
            textposition="inside", insidetextanchor="middle",
            textfont=dict(color=text_colour, size=16),
            hovertemplate=f"{name}: %{{x:.2f}}%<extra></extra>",
            width=0.6,
        )
    fig.update_layout(barmode="stack", legend_traceorder="normal")
    fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=False)
    return _style(fig, 190)


def orf_map(orfs: list[ORF], sequence_length: int) -> go.Figure:
    """Show where each ORF lies along the sequence, one row per frame."""
    fig = go.Figure(
        go.Bar(
            base=[o.start - 1 for o in orfs],
            x=[o.length_nt for o in orfs],
            y=[f"Frame {o.frame}" for o in orfs],
            orientation="h",
            width=0.45,
            marker=dict(color=ORF_COLOUR, line=dict(color=PANEL, width=1), cornerradius=3),
            customdata=[[o.start, o.end, o.length_nt, o.length_aa] for o in orfs],
            hovertemplate=(
                "%{y}<br>Position %{customdata[0]:,} to %{customdata[1]:,}"
                "<br>%{customdata[2]:,} bases, %{customdata[3]:,} amino acids<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(
        range=[0, sequence_length],
        title=dict(text="Position in sequence (bases)", font=dict(color=MUTED)),
    )
    fig.update_yaxes(
        categoryorder="array", categoryarray=["Frame 3", "Frame 2", "Frame 1"],
        range=[-0.5, 2.5], showgrid=False,
    )
    return _style(fig, 230)
