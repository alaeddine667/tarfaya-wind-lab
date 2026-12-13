"""Tarfaya Wind Lab : laboratoire interactif de ressource et de production éoliennes."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy.stats import weibull_min

from windlab.physics import Turbine, air_density_kg_m3, power_mw
from windlab.production import production_summary, simulate_production, synthetic_wind_series
from windlab.scenarios import compare_scenarios

st.set_page_config(page_title="Laboratoire éolien de Tarfaya", page_icon="◉", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown("""
<style>
.stApp { background: #081219; color: #e9f0f2; font-family: 'Aptos', 'Segoe UI', sans-serif; }
[data-testid="stSidebar"] { background: #0d1b23; border-right: 1px solid #1b3039; }
[data-testid="stMetric"] { background: #0e2028; border: 1px solid #203741; padding: 18px 20px; border-radius: 10px; }
[data-testid="stMetricLabel"] { color: #8ca8b1; }
[data-testid="stMetricValue"] { color: #e9f4f5; font-family: 'DM Mono', monospace; }
h1,h2,h3 { letter-spacing: -0.035em; }
.eyebrow { color:#45d7ba; font: 500 11px 'DM Mono',monospace; letter-spacing:.15em; text-transform:uppercase; }
.data-banner { background:#251f12; border:1px solid #68512a; border-left:3px solid #eab84e; padding:12px 16px; border-radius:6px; color:#f0dba7; margin:10px 0 20px; font-size:13px; }
.small-note { color:#90a7ad; font-size:12px; }
div[data-testid="stPlotlyChart"] { border: 1px solid #203741; border-radius: 10px; overflow: hidden; }
button[kind="primary"] { background:#1cb99c; border-color:#1cb99c; }
.stAppDeployButton, [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { display:none !important; }
[data-testid="stElementToolbar"] { display:none !important; }
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown('<div class="eyebrow">Laboratoire d’ingénierie</div>', unsafe_allow_html=True)
st.sidebar.title("TARFAYA / ÉOLIEN")
page = st.sidebar.radio("Modules", ["Vue d’ensemble", "Laboratoire du vent", "Physique de l’éolienne", "Simulateur de production", "ET SI… ?", "Analyse des pertes"], label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.markdown('<div class="eyebrow">Modèle de référence · modifiable</div>', unsafe_allow_html=True)
capacity = st.sidebar.number_input("Puissance nominale de la turbine (MW)", 0.1, 20.0, 3.0, 0.1)
cut_in = st.sidebar.number_input("Vitesse de démarrage (m/s)", 0.0, 15.0, 3.0, 0.5)
rated_speed = st.sidebar.number_input("Vitesse nominale (m/s)", 1.0, 30.0, 12.0, 0.5)
cut_out = st.sidebar.number_input("Vitesse de coupure (m/s)", 2.0, 50.0, 25.0, 0.5)
count = st.sidebar.number_input("Nombre de turbines du parc", 1, 500, 100, 1)
temperature = st.sidebar.slider("Température ambiante (°C)", -10, 45, 15)
pressure_kpa = st.sidebar.slider("Pression atmosphérique (kPa)", 80, 110, 101)
availability = st.sidebar.slider("Disponibilité des turbines (%)", 50, 100, 97)
electrical = st.sidebar.slider("Rendement électrique (%)", 80, 100, 97)
seed = st.sidebar.number_input("Graine de la série synthétique", 0, 9999, 17)

try:
    turbine = Turbine(capacity, cut_in, rated_speed, cut_out)
    turbine.validate()
except ValueError as exc:
    st.sidebar.error(str(exc))
    st.stop()

data = synthetic_wind_series(seed=int(seed))
rho = air_density_kg_m3(temperature, pressure_kpa * 1000)
sim = simulate_production(data, turbine, int(count), availability / 100,
                          electrical / 100, temperature, pressure_kpa * 1000)
metrics = production_summary(sim, turbine, int(count))
chart_template = "plotly_dark"
green = "#40d8b8"
MOIS_COURTS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]

def nombre_fr(value: float, decimals: int = 1) -> str:
    """Formate un nombre selon les conventions typographiques françaises."""
    return f"{value:,.{decimals}f}".replace(",", "\u202f").replace(".", ",")

def heading(kicker: str, title: str, description: str):
    st.markdown(f'<div class="eyebrow">{kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    st.caption(description)

def provenance():
    st.markdown('<div class="data-banner"><b>DONNÉES SYNTHÉTIQUES DE DÉMONSTRATION</b> &nbsp; Cette série reproductible ne correspond ni à des mesures météorologiques de Tarfaya ni à la production réelle du parc. Tous les scénarios sont hypothétiques.</div>', unsafe_allow_html=True)

def kpis():
    cols = st.columns(4)
    cols[0].metric("Puissance installée", f"{nombre_fr(metrics['installed_capacity_mw'], 0)} MW")
    cols[1].metric("Énergie annuelle", f"{nombre_fr(metrics['annual_energy_gwh'])} GWh")
    cols[2].metric("Facteur de charge", f"{nombre_fr(metrics['capacity_factor_pct'])}%")
    cols[3].metric("Vitesse moyenne du vent", f"{nombre_fr(metrics['average_wind_speed_ms'])} m/s")

def chart(fig, **kwargs):
    """Affiche les graphiques Plotly avec les formats régionaux français."""
    fig.update_layout(separators=",\u202f")
    st.plotly_chart(fig, config={"locale": "fr", "displayModeBar": False, "separators": ",\u202f"}, width="stretch", **kwargs)

def axe_temps_fr(fig, index):
    """Force des repères temporels français sur un axe daté Plotly."""
    periodes = pd.PeriodIndex(pd.to_datetime(index), freq="M").unique()
    valeurs = [periode.start_time for periode in periodes]
    libelles = [f"{MOIS_COURTS[periode.month - 1]} {periode.year}" for periode in periodes]
    fig.update_xaxes(tickmode="array", tickvals=valeurs, ticktext=libelles)
    return fig

if page == "Vue d’ensemble":
    heading("LABORATOIRE ÉOLIEN DE TARFAYA  /  01", "La performance du parc, simulée.", "Un laboratoire d’ingénierie pour caractériser le vent, modéliser les turbines et simuler la production.")
    provenance()
    kpis()
    left, right = st.columns([1.55, 1])
    with left:
        st.subheader("Profil de production")
        chart_data = sim.resample("D").net_energy_mwh.sum().to_frame("Énergie journalière")
        fig = px.area(chart_data, y="Énergie journalière", color_discrete_sequence=[green], template=chart_template)
        fig.update_layout(height=320, margin=dict(l=10,r=20,t=10,b=10), xaxis_title="", yaxis_title="MWh / jour", showlegend=False)
        axe_temps_fr(fig, chart_data.index)
        chart(fig)
    with right:
        st.subheader("Enveloppe de fonctionnement")
        st.markdown(f"Turbine nominale : **{nombre_fr(capacity)} MW** &nbsp; · &nbsp; **{count}** machines")
        st.markdown(f"Démarrage **{nombre_fr(cut_in)}** &nbsp; / &nbsp; nominale **{nombre_fr(rated_speed)}** &nbsp; / &nbsp; coupure **{nombre_fr(cut_out)} m/s**")
        st.markdown(f"Masse volumique de l’air **{nombre_fr(rho, 3)} kg/m³** &nbsp; · &nbsp; disponibilité **{availability}%**")
        st.info("Modifiez les hypothèses dans la barre latérale. Les résultats sont recalculés à partir du même modèle physique.")
    st.markdown("<div class='small-note'>Modèle : courbe de référence · correction par la masse volumique de l’air sec · sans modèle de sillage · ressource horaire synthétique</div>", unsafe_allow_html=True)

elif page == "Laboratoire du vent":
    heading("LABORATOIRE DE LA RESSOURCE  /  02", "Caractériser la ressource en vent.", "Distributions, directions et saisonnalité calculées à partir de la série horaire synthétique fournie.")
    provenance()
    a, b = st.columns(2)
    with a:
        st.subheader("Distribution de la vitesse du vent")
        fig = px.histogram(data, x="wind_speed_ms", nbins=36, histnorm="probability density", color_discrete_sequence=[green], template=chart_template)
        fig.update_layout(height=330, xaxis_title="Vitesse du vent (m/s)", yaxis_title="Densité de probabilité", showlegend=False)
        chart(fig)
    with b:
        st.subheader("Direction du vent · rose des fréquences")
        direction_bins = (data.direction_deg // 15 * 15).astype(int)
        counts = direction_bins.value_counts().sort_index()
        fig = go.Figure(go.Barpolar(r=counts.values / len(data) * 100, theta=counts.index + 7.5,
                                    width=[14] * len(counts), marker_color=green, opacity=.82))
        fig.update_layout(template=chart_template, height=330, showlegend=False, polar=dict(angularaxis=dict(direction="clockwise", rotation=90), radialaxis=dict(title="% des heures")))
        chart(fig)
    speeds = data.wind_speed_ms.to_numpy()
    shape, _, scale = weibull_min.fit(speeds, floc=0)
    c1,c2,c3 = st.columns(3)
    c1.metric("Paramètre de forme de Weibull · k", nombre_fr(shape, 2))
    c2.metric("Paramètre d’échelle de Weibull · λ", f"{nombre_fr(scale, 2)} m/s")
    c3.metric("Nombre d’heures", f"{len(data):,}")
    months = sim.resample("MS").agg(mean_wind=("wind_speed_ms","mean"), energy=("net_energy_mwh","sum"))
    months.index = [MOIS_COURTS[date.month - 1] for date in months.index]
    m1,m2 = st.columns(2)
    with m1:
        st.subheader("Vitesse moyenne mensuelle du vent")
        f=px.bar(months, y="mean_wind", color_discrete_sequence=[green], template=chart_template)
        f.update_layout(height=300, xaxis_title="", yaxis_title="m/s"); chart(f)
    with m2:
        st.subheader("Énergie nette mensuelle")
        f=px.bar(months, y="energy", color_discrete_sequence=["#eab84e"], template=chart_template)
        f.update_layout(height=300, xaxis_title="", yaxis_title="MWh", yaxis_tickformat=",.0f"); chart(f)
    seasonal = sim.assign(month=sim.index.month).groupby(sim.index.month.map(
        lambda month: "Hiver" if month in (12, 1, 2) else "Printemps" if month in (3, 4, 5) else "Été" if month in (6, 7, 8) else "Automne"
    )).agg(mean_wind=("wind_speed_ms", "mean"), energy=("net_energy_mwh", "sum")).reindex(["Hiver", "Printemps", "Été", "Automne"])
    st.subheader("Comparaison saisonnière")
    f=px.bar(seasonal, y="energy", color_discrete_sequence=[green], template=chart_template)
    f.update_layout(height=280, xaxis_title="Saison", yaxis_title="Énergie nette (MWh)", yaxis_tickformat=",.0f")
    chart(f)
    tableau_saisons = seasonal.rename(columns={"mean_wind":"Vitesse moyenne du vent (m/s)","energy":"Énergie nette (MWh)"})
    for colonne in tableau_saisons.columns:
        tableau_saisons[colonne] = tableau_saisons[colonne].map(lambda valeur: nombre_fr(valeur, 2))
    st.dataframe(tableau_saisons,width="stretch")
    st.caption("Les paramètres de Weibull sont ajustés à l’échantillon synthétique avec SciPy. Ils ne constituent pas une estimation du site.")

elif page == "Physique de l’éolienne":
    heading("PHYSIQUE DE L’ÉOLIENNE  /  03", "Du vent à la puissance.", "Courbe de référence consultable, limites de fonctionnement modifiables et correction de densité fondée sur le gaz parfait.")
    provenance()
    speeds = np.linspace(0, max(30, cut_out + 2), 250)
    base_curve = power_mw(speeds, turbine)
    corrected = power_mw(speeds, turbine, rho)
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=speeds,y=base_curve,mode="lines",name="Densité de référence · 1,225 kg/m³",line=dict(color="#86a0a8",dash="dash")))
    fig.add_trace(go.Scatter(x=speeds,y=corrected,mode="lines",name=f"Corrigée · {rho:.3f} kg/m³",line=dict(color=green,width=3),fill="tozeroy",fillcolor="rgba(64,216,184,.10)"))
    fig.update_layout(template=chart_template,height=420,xaxis_title="Vitesse du vent (m/s)",yaxis_title="Puissance de la turbine (MW)",legend=dict(orientation="h",y=1.12),margin=dict(l=15,r=15,t=50,b=15))
    chart(fig)
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Démarrage",f"{nombre_fr(cut_in)} m/s");c2.metric("Vitesse nominale",f"{nombre_fr(rated_speed)} m/s");c3.metric("Coupure",f"{nombre_fr(cut_out)} m/s");c4.metric("Masse volumique de l’air",f"{nombre_fr(rho, 3)} kg/m³")
    st.markdown("**Hypothèses de la courbe :** interpolation cubique entre les vitesses de démarrage et nominale, plateau à la puissance nominale jusqu’à la vitesse de coupure, puis puissance nulle. La densité corrige la puissance sous le régime nominal ; la puissance reste plafonnée à sa valeur nominale.")
    st.code("P(v) = P_nom × clip((v³ − v_dem³) / (v_nom³ − v_dem³), 0, 1) × ρ / ρ_ref\nρ = p / (R_air × T)", language="text")

elif page == "Simulateur de production":
    heading("SIMULATEUR DE PRODUCTION  /  04", "Suivre l’énergie dans le temps.", "Les calculs horaires sont agrégés pour afficher les productions journalière, mensuelle et annuelle.")
    provenance()
    kpis()
    resolution=st.selectbox("Pas de temps",["Horaire","Journalier","Mensuel"])
    freq={"Horaire":"h","Journalier":"D","Mensuel":"MS"}[resolution]
    plot=sim.resample(freq).agg(power=("net_farm_power_mw","mean"),energy=("net_energy_mwh","sum"))
    tabs=st.tabs(["Puissance du parc","Production d’énergie","Tableau récapitulatif"])
    with tabs[0]:
        f=px.line(plot,y="power",color_discrete_sequence=[green],template=chart_template)
        f.update_layout(height=400,xaxis_title="",yaxis_title="Puissance nette moyenne (MW)");axe_temps_fr(f, plot.index);chart(f)
    with tabs[1]:
        f=px.bar(plot,y="energy",color_discrete_sequence=["#eab84e"],template=chart_template)
        f.update_layout(height=400,xaxis_title="",yaxis_title=f"Énergie ({'MWh' if resolution != 'Mensuel' else 'MWh/mois'})");axe_temps_fr(f, plot.index);chart(f)
    with tabs[2]:
        summary=plot.copy();summary.index=summary.index.strftime("%d/%m/%Y %H:%M UTC")
        summary["power"] = summary["power"].map(lambda valeur: nombre_fr(valeur, 2))
        summary["energy"] = summary["energy"].map(lambda valeur: nombre_fr(valeur, 2))
        st.dataframe(summary.rename(columns={"power":"Puissance nette moyenne (MW)","energy":"Énergie nette (MWh)"}),width="stretch")
    st.caption("Le calcul suppose qu’une ligne d’entrée représente une heure. La série fournie couvre une année fixe de 8 760 heures.")

elif page == "ET SI… ?":
    heading("SCÉNARIOS « ET SI… ? »  /  05", "Modifiez les conditions.", "Testez un point de fonctionnement instantané ou comparez un scénario hypothétique sur toute l’année synthétique.")
    provenance()
    instant, historical=st.tabs(["Essai instantané sur une turbine","Scénario sur la série temporelle"])
    with instant:
        st.markdown("#### Point de fonctionnement de la turbine")
        left,right=st.columns([.8,1.2])
        with left:
            v=st.slider("Vitesse du vent (m/s)",0.0,35.0,9.0,.1,key="instant_v")
            temp=st.slider("Température de l’air (°C)",-10,45,15,key="instant_temp")
            turbines=st.slider("Turbines en fonctionnement",0,int(count),int(count),key="instant_n")
            av=st.slider("Disponibilité (%)",0,100,97,key="instant_av")
        with right:
            instant_rho=air_density_kg_m3(temp,pressure_kpa*1000)
            per=power_mw(v,turbine,instant_rho)
            farm=per*turbines*av/100*electrical/100
            st.metric("Puissance de la turbine",f"{nombre_fr(per, 3)} MW",help="Puissance issue de la courbe, corrigée selon la masse volumique de l’air")
            st.metric("Puissance nette du parc",f"{nombre_fr(farm, 2)} MW")
            st.caption(f"Point de fonctionnement hypothétique · masse volumique {nombre_fr(instant_rho, 3)} kg/m³ · interactions de sillage non modélisées")
            f=go.Figure(go.Indicator(mode="gauge+number",value=per,number={"suffix":" MW"},gauge={"axis":{"range":[0,capacity]},"bar":{"color":green},"steps":[{"range":[0,capacity*.75],"color":"#172b34"},{"range":[capacity*.75,capacity],"color":"#293b3b"}]}))
            f.update_layout(template=chart_template,height=210,margin=dict(l=25,r=25,t=15,b=15));chart(f)
    with historical:
        st.markdown("#### Appliquer une hypothèse à toute l’année")
        st.caption("La référence est la série synthétique de démonstration. Les réglages ci-dessous définissent un scénario hypothétique.")
        c1,c2,c3=st.columns(3)
        with c1: wind_delta=st.slider("Variation de la vitesse du vent (m/s)",-5.0,5.0,0.0,.1,key="hist_wind")
        with c2: scenario_av=st.slider("Disponibilité du scénario (%)",50,100,97,key="hist_av")
        with c3: scenario_count=st.slider("Turbines en fonctionnement",1,int(count),int(count),key="hist_count")
        scenario_temp=st.slider("Température du scénario (°C)",-10,45,int(temperature),key="hist_temp")
        compared,delta=compare_scenarios(data,turbine,int(count),availability/100,scenario_av/100,scenario_temp,wind_delta,scenario_count,electrical/100,pressure_kpa*1000)
        x1,x2,x3=st.columns(3)
        x1.metric("Énergie de référence",f"{nombre_fr(delta['baseline_energy_gwh'])} GWh")
        x2.metric("Énergie du scénario",f"{nombre_fr(delta['scenario_energy_gwh'])} GWh",f"{nombre_fr(delta['delta_energy_mwh'], 0)} MWh")
        x3.metric("Variation de production",f"{nombre_fr(delta['delta_pct'])}%")
        compared=compared.rename(columns={"Baseline (synthetic demonstration)":"Référence (démonstration synthétique)","Hypothetical scenario":"Scénario hypothétique"})
        f=px.line(compared.resample("D").mean(),template=chart_template,color_discrete_map={"Référence (démonstration synthétique)":"#8ca8b1","Scénario hypothétique":green})
        f.update_layout(height=390,xaxis_title="",yaxis_title="Puissance moyenne journalière (MW)",legend=dict(orientation="h",y=1.12));axe_temps_fr(f, compared.index);chart(f)
        st.info("Comparaison contrefactuelle uniquement. La variation du vent s’applique uniformément à la série ; les interactions entre turbines et les effets de sillage ne sont pas modélisés.")

else:
    heading("PERFORMANCE ET PERTES  /  06", "Analyser les pertes de production.", "Distinguez le potentiel brut des pertes de disponibilité et électriques. Les pertes de sillage nécessitent des données de site supplémentaires et ne sont pas estimées.")
    provenance()
    gross=float(sim.gross_farm_power_mw.sum())
    avail_energy=float(sim.available_power_mw.sum())
    net=float(sim.net_energy_mwh.sum())
    avail_loss=gross-avail_energy
    electrical_loss=avail_energy-net
    total_loss=gross-net
    l,r=st.columns([1,1])
    with l:
        st.subheader("Cascade des pertes · énergie annuelle")
        labels=["Potentiel brut","Pertes de disponibilité","Pertes électriques","Énergie nette"]
        vals=[gross/1000,-avail_loss/1000,-electrical_loss/1000,net/1000]
        fig=go.Figure(go.Waterfall(measure=["absolute","relative","relative","total"],x=labels,y=vals,
                      connector={"line":{"color":"#536a72"}},increasing={"marker":{"color":green}},decreasing={"marker":{"color":"#eab84e"}},totals={"marker":{"color":"#63b0d9"}}))
        fig.update_layout(template=chart_template,height=370,yaxis_title="GWh",showlegend=False);chart(fig)
    with r:
        st.subheader("Bilan annuel des pertes")
        st.metric("Potentiel brut",f"{nombre_fr(gross/1000)} GWh")
        st.metric("Pertes de disponibilité",f"{nombre_fr(avail_loss/1000)} GWh",f"{nombre_fr(avail_loss/gross*100)}% du potentiel brut" if gross else None)
        st.metric("Pertes électriques",f"{nombre_fr(electrical_loss/1000)} GWh",f"{nombre_fr(electrical_loss/avail_energy*100)}% de l’énergie disponible" if avail_energy else None)
        st.metric("Pertes totales de production",f"{nombre_fr(total_loss/1000)} GWh",f"{nombre_fr(total_loss/gross*100)}% du potentiel brut" if gross else None)
    st.warning("Les pertes de sillage ne sont pas incluses. Une estimation justifiée nécessite les coordonnées des turbines, la hauteur du moyeu, le diamètre du rotor, la courbe de poussée, les distributions de vitesse et de direction du vent, ainsi qu’un modèle de sillage déclaré.")
    st.subheader("Sensibilité à la disponibilité")
    loss_curve=[]
    for a in np.linspace(.75,1.0,11):
        loss_curve.append({"Disponibilité (%)":a*100,"Énergie nette (GWh)":float(simulate_production(data,turbine,int(count),a,electrical/100,temperature,pressure_kpa*1000).net_energy_mwh.sum()/1000)})
    fig=px.line(pd.DataFrame(loss_curve),x="Disponibilité (%)",y="Énergie nette (GWh)",markers=True,color_discrete_sequence=[green],template=chart_template)
    fig.update_layout(height=300);chart(fig)

st.sidebar.divider()
st.sidebar.caption("LABORATOIRE ÉOLIEN DE TARFAYA · VERSION 01\nDonnées synthétiques · hypothèses de référence modifiables")
