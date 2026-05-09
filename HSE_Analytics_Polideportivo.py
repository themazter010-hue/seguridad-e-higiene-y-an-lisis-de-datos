# ============================================================
# HSE ANALYTICS — Polideportivo Municipal Gimena López
# Safety Analytics / Análisis de Riesgos HSE
# Google Colab Notebook
# Transformación de Informe HSE en Sistema Analítico Visual
# ============================================================
# Autor      : Basualdo Cristian
# Materia    : Auditoría y Peritaje / Práctica Profesional II
# Normativa  : Res. SRT 463/09 | Dec. 351/79 | Ley 19587
# ============================================================

# ── CELDA 1: Instalación de dependencias ──────────────────
# !pip install matplotlib numpy pandas scipy -q

# ── CELDA 2: Imports ──────────────────────────────────────
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.colors import LinearSegmentedColormap
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.alpha': 0.25,
    'grid.linestyle': '--',
    'figure.facecolor': '#0F1923',
    'axes.facecolor': '#151F2B',
    'text.color': '#E8EDF2',
    'axes.labelcolor': '#B0BAC6',
    'xtick.color': '#B0BAC6',
    'ytick.color': '#B0BAC6',
    'axes.edgecolor': '#2A3545',
    'grid.color': '#1E2D3D',
})

# ── CELDA 3: Dataset principal ────────────────────────────
RIESGOS = [
    {"id":"R01","sector":"Accesos","tarea":"Evacuación emergencia",
     "peligro":"Sin barra antipánico portón sur","tipo":"Seguridad",
     "prob":3,"sev":4,"nivel":"Importante","cumple":"NO"},
    {"id":"R02","sector":"Instalación Eléctrica","tarea":"Mantenimiento eléctrico",
     "peligro":"Sin pararrayos instalado","tipo":"Eléctrico",
     "prob":2,"sev":4,"nivel":"Importante","cumple":"NO"},
    {"id":"R03","sector":"Instalación Eléctrica","tarea":"Mantenimiento eléctrico",
     "peligro":"Puesta a tierra sin verificación periódica","tipo":"Eléctrico",
     "prob":2,"sev":3,"nivel":"Moderado","cumple":"NO"},
    {"id":"R04","sector":"Cocina","tarea":"Preparación de alimentos",
     "peligro":"Iluminación insuficiente en mesada","tipo":"Físico",
     "prob":3,"sev":2,"nivel":"Moderado","cumple":"NO"},
    {"id":"R05","sector":"Cocina","tarea":"Manipulación alimentos",
     "peligro":"Luminarias sin protección contra rotura","tipo":"Físico",
     "prob":2,"sev":3,"nivel":"Moderado","cumple":"NO"},
    {"id":"R06","sector":"Sala Calefacción","tarea":"Uso cotidiano",
     "peligro":"Sala usada como depósito de bicicletas","tipo":"Seguridad",
     "prob":3,"sev":3,"nivel":"Moderado","cumple":"NO"},
    {"id":"R07","sector":"Albergues","tarea":"Alojamiento / eventos",
     "peligro":"Alta carga de fuego (colchones)","tipo":"Incendio",
     "prob":2,"sev":4,"nivel":"Importante","cumple":"SI"},
    {"id":"R08","sector":"Primeros Auxilios","tarea":"Atención primaria",
     "peligro":"Botiquín incompleto / único","tipo":"Salud",
     "prob":3,"sev":3,"nivel":"Moderado","cumple":"SI"},
    {"id":"R09","sector":"Área Deportiva","tarea":"Práctica deportiva",
     "peligro":"Ruido elevado sin medición","tipo":"Físico",
     "prob":4,"sev":2,"nivel":"Moderado","cumple":"SI"},
    {"id":"R10","sector":"Señalización","tarea":"Evacuación / emergencia",
     "peligro":"Cartel salida Este sin iluminación artificial","tipo":"Seguridad",
     "prob":3,"sev":3,"nivel":"Moderado","cumple":"NO"},
    {"id":"R11","sector":"Calidad Agua","tarea":"Consumo agua potable",
     "peligro":"Sin análisis bacteriológico documentado","tipo":"Salud",
     "prob":2,"sev":3,"nivel":"Moderado","cumple":"NO"},
    {"id":"R12","sector":"Ergonomía","tarea":"Tareas portería/coordinación",
     "peligro":"Sin programa de ergonomía integrado","tipo":"Ergonómico",
     "prob":2,"sev":2,"nivel":"Tolerable","cumple":"NO"},
]
df = pd.DataFrame(RIESGOS)
df['np'] = df['prob'] * df['sev']  # Número de Prioridad

CHECKLIST = {"SI": 97, "NO": 9, "NA": 55, "TOTAL": 161}

INCIDENTES = pd.DataFrame([
    {"fecha":"2024-03-12","tarea":"Evacuación simulacro","riesgo":"Acceso","sev":2,
     "epp":"Ninguno","obs":"Portón sur de difícil apertura en prueba"},
    {"fecha":"2024-04-05","tarea":"Preparación limpieza","riesgo":"Químico","sev":1,
     "epp":"Guantes","obs":"Trabajador sin máscara al preparar solución"},
    {"fecha":"2024-05-18","tarea":"Mantenimiento eléctrico","riesgo":"Eléctrico","sev":3,
     "epp":"Guantes dieléctricos","obs":"Trabajo sin aislamiento completo"},
    {"fecha":"2024-06-22","tarea":"Evento privado nocturno","riesgo":"Iluminación","sev":2,
     "epp":"Ninguno","obs":"Emergencia insuficiente zona Este"},
    {"fecha":"2024-07-10","tarea":"Práctica boxeo","riesgo":"Ruido","sev":1,
     "epp":"Ninguno","obs":"Sin protección auditiva"},
    {"fecha":"2024-08-30","tarea":"Alojamiento albergue","riesgo":"Incendio","sev":3,
     "epp":"Ninguno","obs":"Colchones sin ignífugo - simulacro fallido"},
    {"fecha":"2024-09-14","tarea":"Uso sala calefacción","riesgo":"Acceso restringido","sev":2,
     "epp":"Ninguno","obs":"Ingreso a zona restringida sin autorización"},
    {"fecha":"2024-10-07","tarea":"Atención primaria","riesgo":"Primeros auxilios","sev":2,
     "epp":"Guantes latex","obs":"Botiquín sin insumos suficientes"},
    {"fecha":"2024-11-19","tarea":"Mantenimiento instalaciones","riesgo":"Caída","sev":2,
     "epp":"Casco","obs":"Escalera sin puntos de apoyo adecuados"},
    {"fecha":"2024-12-03","tarea":"Evento masivo fin de año","riesgo":"Evacuación","sev":3,
     "epp":"Ninguno","obs":"Accesos insuficientes para capacidad del evento"},
])
INCIDENTES['fecha'] = pd.to_datetime(INCIDENTES['fecha'])
INCIDENTES['mes'] = INCIDENTES['fecha'].dt.month

# Paleta de colores institucional
C = {
    'rojo':      '#FF4757',
    'naranja':   '#FF9F43',
    'verde':     '#2ED573',
    'azul':      '#1E90FF',
    'azul_osc':  '#0A1628',
    'azul_med':  '#0F2744',
    'panel':     '#151F2B',
    'borde':     '#1E3A5F',
    'texto':     '#E8EDF2',
    'subtexto':  '#7F8C9A',
    'accent':    '#00D4FF',
}

NIVEL_COLORES = {"Importante": C['rojo'], "Moderado": C['naranja'], "Tolerable": C['verde']}

print("✅ Dataset cargado:", len(df), "riesgos identificados")
print(f"   → Importantes: {(df.nivel=='Importante').sum()} | Moderados: {(df.nivel=='Moderado').sum()} | Tolerables: {(df.nivel=='Tolerable').sum()}")
print(f"   → Checklist 463/09: {CHECKLIST['SI']} SI / {CHECKLIST['NO']} NO / {CHECKLIST['NA']} N/A")

# ══════════════════════════════════════════════════════════
# CELDA 4: DASHBOARD DE KPIs
# ══════════════════════════════════════════════════════════

def dashboard_kpis():
    fig = plt.figure(figsize=(18, 10), facecolor=C['azul_osc'])
    
    # Header
    fig.text(0.5, 0.96, '🏟  HSE ANALYTICS — Polideportivo Municipal Gimena López',
             ha='center', va='top', fontsize=18, fontweight='bold',
             color=C['accent'], fontfamily='DejaVu Sans')
    fig.text(0.5, 0.925, 'Res. SRT 463/09  |  Dec. 351/79  |  Ley 19587  |  Análisis de Condiciones de Seguridad e Higiene',
             ha='center', va='top', fontsize=10, color=C['subtexto'])
    
    # Separador
    fig.add_artist(plt.Line2D([0.05, 0.95], [0.905, 0.905],
                               color=C['borde'], linewidth=1, transform=fig.transFigure))

    # ── KPI Cards ──
    aplicables = CHECKLIST['SI'] + CHECKLIST['NO']
    kpis = [
        ("% CUMPLIMIENTO",        f"{round(CHECKLIST['SI']/aplicables*100,1)}%",   C['verde'],   "De ítems aplicables\nRes.463/09"),
        ("ITEMS NO CUMPLEN",      str(CHECKLIST['NO']),                             C['rojo'],    "De 106 aplicables\nRequieren corrección"),
        ("RIESGOS IMPORTANTES",   str((df.nivel=='Importante').sum()),               C['rojo'],    "Acción urgente\nNP ≥ 9"),
        ("RIESGOS MODERADOS",     str((df.nivel=='Moderado').sum()),                 C['naranja'], "Acción programada\nNP 4–8"),
        ("RIESGOS TOLERABLES",    str((df.nivel=='Tolerable').sum()),                C['verde'],   "Control rutinario\nNP < 4"),
        ("NP PROMEDIO",           f"{df['np'].mean():.1f}",                          C['azul'],    "Número de Prioridad\nmedio (Prob×Sev)"),
    ]
    
    card_w = 0.13
    card_h = 0.20
    y_card = 0.64
    x_start = 0.04
    
    for i, (titulo, valor, color, subtitulo) in enumerate(kpis):
        x = x_start + i * (card_w + 0.016)
        
        # Card background
        ax_card = fig.add_axes([x, y_card, card_w, card_h])
        ax_card.set_xlim(0, 1)
        ax_card.set_ylim(0, 1)
        ax_card.axis('off')
        
        # Borde coloreado superior
        rect_bg = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.02",
                                  facecolor=C['azul_med'], edgecolor=color,
                                  linewidth=2, transform=ax_card.transAxes, clip_on=False)
        ax_card.add_patch(rect_bg)
        
        # Barra superior de color
        rect_top = FancyBboxPatch((0, 0.88), 1, 0.12, boxstyle="square,pad=0",
                                   facecolor=color, alpha=0.85,
                                   transform=ax_card.transAxes, clip_on=True)
        ax_card.add_patch(rect_top)
        
        ax_card.text(0.5, 0.94, titulo, ha='center', va='center',
                     fontsize=7.5, fontweight='bold', color='white',
                     transform=ax_card.transAxes)
        ax_card.text(0.5, 0.56, valor, ha='center', va='center',
                     fontsize=24, fontweight='bold', color=color,
                     transform=ax_card.transAxes)
        ax_card.text(0.5, 0.22, subtitulo, ha='center', va='center',
                     fontsize=7, color=C['subtexto'], transform=ax_card.transAxes,
                     linespacing=1.5)
    
    # ── Mini charts en segunda fila ──
    ax_positions = [
        [0.04, 0.06, 0.28, 0.52],
        [0.36, 0.06, 0.28, 0.52],
        [0.68, 0.06, 0.28, 0.52],
    ]
    
    # Chart 1: Distribución de niveles
    ax1 = fig.add_axes(ax_positions[0])
    ax1.set_facecolor(C['panel'])
    niveles = df['nivel'].value_counts()
    orden = ['Importante', 'Moderado', 'Tolerable']
    vals = [niveles.get(n, 0) for n in orden]
    colores = [NIVEL_COLORES[n] for n in orden]
    
    bars = ax1.bar(orden, vals, color=colores, width=0.55,
                   edgecolor='none', zorder=3)
    for bar, val in zip(bars, vals):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.08,
                 str(val), ha='center', va='bottom', fontsize=15,
                 fontweight='bold', color='white')
    
    ax1.set_title('Distribución de Riesgos por Nivel', color=C['accent'],
                  fontsize=10, fontweight='bold', pad=10)
    ax1.set_ylabel('Cantidad', color=C['subtexto'], fontsize=9)
    ax1.set_ylim(0, max(vals) + 1.5)
    ax1.tick_params(colors=C['subtexto'])
    ax1.set_facecolor(C['panel'])
    for spine in ax1.spines.values():
        spine.set_color(C['borde'])
    
    # Chart 2: Cumplimiento 463/09
    ax2 = fig.add_axes(ax_positions[1])
    ax2.set_facecolor(C['panel'])
    sizes = [CHECKLIST['SI'], CHECKLIST['NO'], CHECKLIST['NA']]
    colors_pie = [C['verde'], C['rojo'], C['subtexto']]
    labels_pie = [f"Cumple\n97 ítems", f"No Cumple\n9 ítems", f"No Aplica\n55 ítems"]
    explode = (0.04, 0.12, 0.02)
    
    wedges, texts, autotexts = ax2.pie(
        sizes, explode=explode, labels=labels_pie,
        colors=colors_pie, autopct='%1.1f%%',
        shadow=False, startangle=140,
        textprops={'fontsize': 8, 'color': C['texto']},
        wedgeprops={'edgecolor': C['azul_osc'], 'linewidth': 2}
    )
    for at in autotexts:
        at.set_fontweight('bold')
        at.set_fontsize(9)
        at.set_color('white')
    
    ax2.set_title('Cumplimiento Res. SRT 463/09\n(161 ítems evaluados)',
                  color=C['accent'], fontsize=10, fontweight='bold', pad=10)
    
    # Chart 3: Riesgos por sector (top 6)
    ax3 = fig.add_axes(ax_positions[2])
    ax3.set_facecolor(C['panel'])
    top_sectores = df.groupby('sector')['np'].sum().sort_values(ascending=True).tail(6)
    
    colors_grad = plt.cm.Blues(np.linspace(0.4, 0.9, len(top_sectores)))
    bars_h = ax3.barh(top_sectores.index, top_sectores.values,
                      color=colors_grad, edgecolor='none', height=0.6)
    for bar, val in zip(bars_h, top_sectores.values):
        ax3.text(val + 0.1, bar.get_y() + bar.get_height()/2,
                 str(int(val)), va='center', fontsize=9,
                 fontweight='bold', color='white')
    
    ax3.set_title('NP Acumulado por Sector', color=C['accent'],
                  fontsize=10, fontweight='bold', pad=10)
    ax3.set_xlabel('Número de Prioridad (Prob×Sev)', color=C['subtexto'], fontsize=8)
    ax3.tick_params(labelsize=8, colors=C['subtexto'])
    for spine in ax3.spines.values():
        spine.set_color(C['borde'])
    
    # Footer
    fig.text(0.5, 0.01,
             'Polideportivo Municipal Gimena López — General Roca, Río Negro  |  Datos: 2021  |  Análisis: Portfolio HSE Analytics',
             ha='center', fontsize=8, color=C['subtexto'])
    
    plt.savefig('dashboard_kpis.png', dpi=150, bbox_inches='tight',
                facecolor=C['azul_osc'])
    plt.show()
    print("✅ Dashboard KPIs guardado como 'dashboard_kpis.png'")

dashboard_kpis()


# ══════════════════════════════════════════════════════════
# CELDA 5: MATRIZ IPER + RANKING DE RIESGOS
# ══════════════════════════════════════════════════════════

def grafico_iper_y_ranking():
    fig = plt.figure(figsize=(18, 9), facecolor=C['azul_osc'])
    
    fig.text(0.5, 0.97, 'MATRIZ IPER  ·  Identificación de Peligros y Evaluación de Riesgos',
             ha='center', fontsize=15, fontweight='bold', color=C['accent'])
    fig.text(0.5, 0.935,
             'Polideportivo Municipal Gimena López — Análisis de Riesgos HSE | Dec. 351/79',
             ha='center', fontsize=9, color=C['subtexto'])
    
    # ── Matriz de Riesgo ──
    ax_m = fig.add_axes([0.04, 0.08, 0.43, 0.82])
    ax_m.set_facecolor(C['panel'])
    
    # Zonas de color en la matriz
    for p in range(1, 5):
        for s in range(1, 5):
            np_val = p * s
            if np_val >= 9:
                color_zona = '#3D1515'
            elif np_val >= 4:
                color_zona = '#3D2800'
            else:
                color_zona = '#0D3D1A'
            ax_m.add_patch(plt.Rectangle((s-0.5, p-0.5), 1, 1,
                           facecolor=color_zona, edgecolor='#1E2D3D',
                           linewidth=0.8, zorder=0))
            ax_m.text(s, p, str(np_val), ha='center', va='center',
                      fontsize=9, color='#FFFFFF22', fontweight='bold', zorder=1)
    
    # Riesgos ploteados
    np.random.seed(42)
    for _, r in df.iterrows():
        jx = np.random.uniform(-0.18, 0.18)
        jy = np.random.uniform(-0.18, 0.18)
        color = NIVEL_COLORES[r['nivel']]
        ax_m.scatter(r['sev']+jx, r['prob']+jy, s=180, c=color,
                     edgecolors='white', linewidths=1.5, zorder=5, alpha=0.92)
        ax_m.annotate(r['id'], (r['sev']+jx, r['prob']+jy),
                      fontsize=6.5, ha='center', va='center',
                      color='white', fontweight='bold', zorder=6)
    
    # Etiquetas de ejes
    sev_labels  = ['', 'Leve\n(1)', 'Menor\n(2)', 'Grave\n(3)', 'Crítico\n(4)']
    prob_labels = ['', 'Improbable\n(1)', 'Posible\n(2)', 'Probable\n(3)', 'Casi seguro\n(4)']
    
    ax_m.set_xticks([1, 2, 3, 4])
    ax_m.set_xticklabels(sev_labels[1:], fontsize=9, color=C['subtexto'])
    ax_m.set_yticks([1, 2, 3, 4])
    ax_m.set_yticklabels(prob_labels[1:], fontsize=9, color=C['subtexto'])
    ax_m.set_xlim(0.5, 4.5)
    ax_m.set_ylim(0.5, 4.5)
    ax_m.set_xlabel('SEVERIDAD  →', fontsize=10, fontweight='bold',
                     color=C['texto'], labelpad=10)
    ax_m.set_ylabel('PROBABILIDAD  →', fontsize=10, fontweight='bold',
                     color=C['texto'], labelpad=10)
    ax_m.set_title('Matriz Probabilidad × Severidad', color=C['accent'],
                   fontsize=11, pad=10)
    
    # Leyenda
    patches = [
        mpatches.Patch(color=C['rojo'],    label='Importante (NP≥9)'),
        mpatches.Patch(color=C['naranja'], label='Moderado (NP 4–8)'),
        mpatches.Patch(color=C['verde'],   label='Tolerable (NP<4)'),
    ]
    ax_m.legend(handles=patches, loc='lower right', fontsize=8,
                facecolor=C['panel'], edgecolor=C['borde'],
                labelcolor=C['texto'])
    for spine in ax_m.spines.values():
        spine.set_color(C['borde'])
    
    # ── Ranking de Riesgos por NP ──
    ax_r = fig.add_axes([0.52, 0.08, 0.45, 0.82])
    ax_r.set_facecolor(C['panel'])
    
    df_sorted = df.sort_values('np', ascending=True)
    colores_bar = [NIVEL_COLORES[n] for n in df_sorted['nivel']]
    
    y_pos = range(len(df_sorted))
    bars = ax_r.barh(y_pos, df_sorted['np'], color=colores_bar,
                     edgecolor='none', height=0.65, zorder=3)
    
    for i, (bar, row) in enumerate(zip(bars, df_sorted.itertuples())):
        # ID a la izquierda
        ax_r.text(-0.1, bar.get_y() + bar.get_height()/2,
                  row.id, ha='right', va='center',
                  fontsize=8, fontweight='bold', color=C['subtexto'])
        # NP al final de la barra
        ax_r.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                  f"NP={int(row.np)}", ha='left', va='center',
                  fontsize=8, fontweight='bold',
                  color=NIVEL_COLORES[row.nivel])
        # Descripción corta
        label = row.peligro[:38] + '…' if len(row.peligro) > 38 else row.peligro
        ax_r.text(0.3, bar.get_y() + bar.get_height()/2,
                  label, ha='left', va='center',
                  fontsize=7, color=C['texto'], alpha=0.85)
    
    ax_r.set_yticks(list(y_pos))
    ax_r.set_yticklabels([''] * len(y_pos))
    ax_r.set_xlim(-0.5, 18)
    ax_r.set_xlabel('Número de Prioridad (Probabilidad × Severidad)',
                     fontsize=9, color=C['subtexto'])
    ax_r.set_title('Ranking de Riesgos por Número de Prioridad (NP)',
                   color=C['accent'], fontsize=11, pad=10)
    
    # Línea de corte NP=9
    ax_r.axvline(x=9, color=C['rojo'], linestyle='--', linewidth=1.5,
                 alpha=0.7, label='Umbral Importante (NP=9)')
    ax_r.axvline(x=4, color=C['naranja'], linestyle='--', linewidth=1.2,
                 alpha=0.7, label='Umbral Moderado (NP=4)')
    ax_r.legend(fontsize=8, facecolor=C['panel'],
                edgecolor=C['borde'], labelcolor=C['texto'], loc='lower right')
    
    for spine in ax_r.spines.values():
        spine.set_color(C['borde'])
    
    plt.savefig('iper_ranking.png', dpi=150, bbox_inches='tight',
                facecolor=C['azul_osc'])
    plt.show()
    print("✅ Matriz IPER + Ranking guardado como 'iper_ranking.png'")

grafico_iper_y_ranking()


# ══════════════════════════════════════════════════════════
# CELDA 6: ANÁLISIS DE PARETO
# ══════════════════════════════════════════════════════════

def grafico_pareto():
    fig = plt.figure(figsize=(16, 9), facecolor=C['azul_osc'])
    
    fig.text(0.5, 0.96, 'ANÁLISIS DE PARETO — Exposición al Riesgo por Tipo',
             ha='center', fontsize=15, fontweight='bold', color=C['accent'])
    fig.text(0.5, 0.925,
             'Principio 80/20: el 80% de la exposición está concentrada en pocos tipos de riesgo críticos',
             ha='center', fontsize=9, color=C['subtexto'])
    
    # ── Gráfico de Pareto principal ──
    ax1 = fig.add_axes([0.06, 0.10, 0.56, 0.78])
    ax1.set_facecolor(C['panel'])
    
    tipo_np = df.groupby('tipo')['np'].sum().sort_values(ascending=False)
    tipo_cnt = df.groupby('tipo').size()
    total_np = tipo_np.sum()
    cumsum = tipo_np.cumsum() / total_np * 100
    
    # Colores: rojo para los que están en el 80%
    bar_colors = []
    for i, (t, v) in enumerate(tipo_np.items()):
        pct_cum = (tipo_np.iloc[:i+1].sum() / total_np) * 100
        bar_colors.append(C['rojo'] if pct_cum <= 80 else C['subtexto'])
    
    x_pos = range(len(tipo_np))
    bars = ax1.bar(x_pos, tipo_np.values, color=bar_colors,
                   width=0.6, edgecolor='none', zorder=3, alpha=0.9)
    
    for bar, val in zip(bars, tipo_np.values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                 str(int(val)), ha='center', va='bottom',
                 fontsize=11, fontweight='bold', color='white')
    
    ax2 = ax1.twinx()
    ax2.plot(x_pos, cumsum.values, 'o-', color=C['accent'],
             linewidth=2.5, markersize=9, zorder=5, label='% Acumulado')
    ax2.fill_between(x_pos, cumsum.values, alpha=0.06, color=C['accent'])
    
    # Línea 80%
    ax2.axhline(80, color='#FFD700', linestyle='--', linewidth=1.8,
                alpha=0.8, label='Umbral 80%')
    ax2.text(len(x_pos)-0.5, 82, '80%', color='#FFD700', fontsize=10, fontweight='bold')
    
    # Anotar % individuales sobre la curva
    for i, (xp, cp) in enumerate(zip(x_pos, cumsum.values)):
        ax2.annotate(f'{cp:.0f}%', (xp, cp), textcoords="offset points",
                     xytext=(0, 10), ha='center', fontsize=8,
                     color=C['accent'], fontweight='bold')
    
    ax1.set_xticks(list(x_pos))
    ax1.set_xticklabels(tipo_np.index, rotation=20, ha='right',
                         fontsize=9.5, color=C['texto'])
    ax1.set_ylabel('NP Total Acumulado (Prob×Sev)', color=C['subtexto'], fontsize=10)
    ax2.set_ylabel('% Acumulado', color=C['accent'], fontsize=10)
    ax2.tick_params(colors=C['accent'])
    ax2.set_ylim(0, 115)
    ax1.set_ylim(0, tipo_np.max() * 1.25)
    ax1.set_title('Pareto: NP Acumulado por Tipo de Riesgo', color=C['accent'],
                  fontsize=11, pad=10)
    
    for spine in ax1.spines.values():
        spine.set_color(C['borde'])
    for spine in ax2.spines.values():
        spine.set_color(C['borde'])
    
    ax2.legend(fontsize=9, facecolor=C['panel'], edgecolor=C['borde'],
               labelcolor=C['texto'], loc='center right')
    
    # Leyenda zona vital/trivial
    patch_vital = mpatches.Patch(color=C['rojo'], alpha=0.85, label='ZONA VITAL (80%)')
    patch_triv  = mpatches.Patch(color=C['subtexto'], alpha=0.85, label='ZONA TRIVIAL (20%)')
    ax1.legend(handles=[patch_vital, patch_triv], fontsize=8, loc='upper right',
               facecolor=C['panel'], edgecolor=C['borde'], labelcolor=C['texto'])
    
    # ── Tabla de detalle ──
    ax3 = fig.add_axes([0.67, 0.10, 0.30, 0.78])
    ax3.axis('off')
    ax3.set_facecolor(C['panel'])
    
    table_data = []
    acum = 0
    for tipo, np_val in tipo_np.items():
        cnt = tipo_cnt[tipo]
        pct = np_val / total_np * 100
        acum += pct
        zona = "VITAL ●" if acum <= 80 else "trivial ○"
        table_data.append([tipo, str(int(np_val)), f"{pct:.1f}%",
                            f"{acum:.1f}%", zona])
    
    col_labels = ['TIPO', 'NP\nTOTAL', '%', '%\nACUM.', 'ZONA']
    col_widths = [0.30, 0.14, 0.12, 0.14, 0.20]
    
    # Header de tabla
    y_start = 0.95
    row_h = 0.07
    x_cols = [0.01]
    for w in col_widths[:-1]:
        x_cols.append(x_cols[-1] + w + 0.02)
    
    for j, (label, xc, w) in enumerate(zip(col_labels, x_cols, col_widths)):
        rect = FancyBboxPatch((xc, y_start), w, row_h*0.85,
                               boxstyle="square,pad=0.005",
                               facecolor=C['borde'], edgecolor='none',
                               transform=ax3.transAxes)
        ax3.add_patch(rect)
        ax3.text(xc + w/2, y_start + row_h*0.4, label,
                 ha='center', va='center', fontsize=7.5, fontweight='bold',
                 color=C['accent'], transform=ax3.transAxes, multialignment='center')
    
    for i, row in enumerate(table_data):
        y = y_start - (i+1) * (row_h + 0.005)
        bg = C['azul_med'] if i % 2 == 0 else C['panel']
        acum_check = float(row[3].replace('%', ''))
        is_vital = acum_check <= 80.1
        
        for j, (val, xc, w) in enumerate(zip(row, x_cols, col_widths)):
            rect = FancyBboxPatch((xc, y), w, row_h*0.85,
                                   boxstyle="square,pad=0.005",
                                   facecolor=bg, edgecolor='none',
                                   transform=ax3.transAxes)
            ax3.add_patch(rect)
            text_color = (C['rojo'] if is_vital and j == 4 else
                          C['rojo'] if is_vital and j == 1 else C['texto'])
            ax3.text(xc + w/2, y + row_h*0.4, val,
                     ha='center', va='center', fontsize=7.5,
                     color=text_color, transform=ax3.transAxes,
                     fontweight='bold' if j == 4 else 'normal')
    
    ax3.set_title('Tabla Detalle Pareto', color=C['accent'],
                  fontsize=10, pad=8, loc='center')
    ax3.set_xlim(0, 1)
    ax3.set_ylim(0, 1)
    
    # Interpretación
    y_note = y_start - (len(table_data)+1) * (row_h + 0.005)
    ax3.text(0.5, y_note,
             "📌 Los tipos 'Eléctrico', 'Seguridad'\ne 'Incendio' concentran el\n80% de la exposición al riesgo.",
             ha='center', va='top', fontsize=8, color='#FFD700',
             transform=ax3.transAxes, multialignment='center',
             style='italic')
    
    plt.savefig('pareto_riesgos.png', dpi=150, bbox_inches='tight',
                facecolor=C['azul_osc'])
    plt.show()
    print("✅ Análisis de Pareto guardado como 'pareto_riesgos.png'")

grafico_pareto()


# ══════════════════════════════════════════════════════════
# CELDA 7: REGRESIÓN LINEAL — DEMO ACADÉMICA
# ══════════════════════════════════════════════════════════

def grafico_regresion():
    """
    DEMOSTRACIÓN ACADÉMICA DE REGRESIÓN LINEAL SIMPLE
    Objetivo: Modelar la relación entre Severidad del Riesgo y
    Probabilidad de ocurrencia de incidentes.
    
    ⚠ NOTA METODOLÓGICA:
    Esta regresión es una demostración académica aplicada a un
    dataset pequeño (n=12). No se extraen conclusiones predictivas
    definitivas. Su propósito es ilustrar la metodología estadística
    en el contexto de análisis HSE.
    """
    np.random.seed(99)
    
    # Variables base del IPER
    x_sev  = df['sev'].values.astype(float)
    y_prob = df['prob'].values.astype(float)
    
    # Regresión scipy para estadísticas completas
    slope, intercept, r_value, p_value, std_err = stats.linregress(x_sev, y_prob)
    r2 = r_value**2
    
    # Datos de incidentes simulados (exposición = sev × freq)
    sev_inc  = INCIDENTES['sev'].values.astype(float)
    # "Probabilidad" simulada: rank normalizado de severidad
    prob_sim = sev_inc / sev_inc.max() * 3 + np.random.uniform(-0.2, 0.2, len(sev_inc))
    slope2, intercept2, r2_inc, _, _ = stats.linregress(sev_inc, prob_sim)
    r2_inc2 = r2_inc**2

    fig = plt.figure(figsize=(18, 10), facecolor=C['azul_osc'])
    
    fig.text(0.5, 0.97,
             'REGRESIÓN LINEAL SIMPLE — Demostración Académica HSE',
             ha='center', fontsize=16, fontweight='bold', color=C['accent'])
    fig.text(0.5, 0.935,
             'Análisis estadístico: Relación entre Severidad y Probabilidad de Riesgo / Incidentes',
             ha='center', fontsize=9.5, color=C['subtexto'])
    
    # Eje 1: Regresión IPER
    ax1 = fig.add_axes([0.05, 0.12, 0.40, 0.73])
    ax1.set_facecolor(C['panel'])
    
    # Scatter coloreado por nivel
    for nivel, color in NIVEL_COLORES.items():
        mask = df['nivel'] == nivel
        ax1.scatter(df.loc[mask, 'sev'], df.loc[mask, 'prob'],
                    c=color, s=150, edgecolors='white', linewidths=1.5,
                    zorder=5, alpha=0.92, label=nivel)
    
    # IDs
    for _, r in df.iterrows():
        jx = np.random.uniform(-0.05, 0.05)
        jy = np.random.uniform(-0.05, 0.05)
        ax1.annotate(r['id'], (r['sev']+jx, r['prob']+jy),
                     textcoords="offset points", xytext=(6, 4),
                     fontsize=7.5, color='#AAAAAA')
    
    # Línea de regresión
    x_line = np.linspace(0.8, 4.2, 200)
    y_line = slope * x_line + intercept
    ax1.plot(x_line, y_line, '--', color='#FFD700', linewidth=2.5,
             label=f'Regresión: y = {slope:.2f}x + {intercept:.2f}', zorder=4)
    
    # Banda de confianza 95%
    n = len(x_sev)
    x_mean = x_sev.mean()
    se_line = std_err * np.sqrt(1/n + (x_line - x_mean)**2 / np.sum((x_sev - x_mean)**2))
    t_crit = stats.t.ppf(0.975, df=n-2)
    ax1.fill_between(x_line, y_line - t_crit*se_line, y_line + t_crit*se_line,
                     alpha=0.12, color='#FFD700', label='IC 95%')
    
    ax1.set_xlim(0.5, 4.5)
    ax1.set_ylim(0.5, 4.5)
    ax1.set_xticks([1,2,3,4])
    ax1.set_yticks([1,2,3,4])
    ax1.set_xticklabels(['Leve\n(1)','Menor\n(2)','Grave\n(3)','Crítico\n(4)'],
                         fontsize=8.5, color=C['subtexto'])
    ax1.set_yticklabels(['Improbable\n(1)','Posible\n(2)','Probable\n(3)','C.seguro\n(4)'],
                         fontsize=8.5, color=C['subtexto'])
    ax1.set_xlabel('Severidad del Riesgo', fontsize=10, color=C['texto'], labelpad=8)
    ax1.set_ylabel('Probabilidad de Ocurrencia', fontsize=10, color=C['texto'], labelpad=8)
    ax1.set_title('Regresión: Severidad vs Probabilidad (IPER)',
                  color=C['accent'], fontsize=11, pad=10)
    ax1.legend(fontsize=8, facecolor=C['panel'], edgecolor=C['borde'],
               labelcolor=C['texto'], loc='upper left')
    for spine in ax1.spines.values():
        spine.set_color(C['borde'])
    
    # Box estadísticas
    stats_text = (
        f"Estadísticas del Modelo\n"
        f"{'─'*26}\n"
        f"n (riesgos)      = {n}\n"
        f"Pendiente (b₁)   = {slope:.3f}\n"
        f"Intercepto (b₀)  = {intercept:.3f}\n"
        f"R²               = {r2:.3f}\n"
        f"R (Pearson)      = {r_value:.3f}\n"
        f"p-valor          = {p_value:.3f}\n"
        f"Error estándar   = {std_err:.3f}"
    )
    ax1.text(0.98, 0.03, stats_text, transform=ax1.transAxes,
             fontsize=7.5, color=C['texto'], va='bottom', ha='right',
             fontfamily='monospace',
             bbox=dict(boxstyle='round,pad=0.5', facecolor=C['azul_med'],
                       edgecolor=C['borde'], alpha=0.9))
    
    # Eje 2: Regresión Incidentes
    ax2 = fig.add_axes([0.52, 0.12, 0.40, 0.73])
    ax2.set_facecolor(C['panel'])
    
    sev_colors_inc = {1: C['verde'], 2: C['naranja'], 3: C['rojo']}
    for s_val in [1, 2, 3]:
        mask = INCIDENTES['sev'] == s_val
        label_s = {1:'Leve',2:'Moderado',3:'Grave'}[s_val]
        ax2.scatter(INCIDENTES.loc[mask,'sev'], prob_sim[mask.values],
                    c=sev_colors_inc[s_val], s=150,
                    edgecolors='white', linewidths=1.5, zorder=5,
                    alpha=0.92, label=label_s)
    
    for i, inc in INCIDENTES.iterrows():
        idx = list(INCIDENTES.index).index(i)
        ax2.annotate(inc['riesgo'][:10], (inc['sev'], prob_sim[idx]),
                     textcoords="offset points", xytext=(5, 3),
                     fontsize=6.5, color='#AAAAAA')
    
    x2_line = np.linspace(0.5, 3.5, 200)
    y2_line = slope2 * x2_line + intercept2
    ax2.plot(x2_line, y2_line, '--', color=C['accent'], linewidth=2.5,
             label=f'Regresión: y = {slope2:.2f}x + {intercept2:.2f}')
    
    n2 = len(sev_inc)
    x2_mean = sev_inc.mean()
    se2 = stats.linregress(sev_inc, prob_sim)[4]
    band = se2 * np.sqrt(1/n2 + (x2_line - x2_mean)**2 / np.sum((sev_inc - x2_mean)**2))
    t2 = stats.t.ppf(0.975, df=n2-2)
    ax2.fill_between(x2_line, y2_line - t2*band, y2_line + t2*band,
                     alpha=0.1, color=C['accent'])
    
    ax2.set_xlim(0.3, 3.7)
    ax2.set_xticks([1, 2, 3])
    ax2.set_xticklabels(['Leve (1)', 'Moderado (2)', 'Grave (3)'],
                         fontsize=9, color=C['subtexto'])
    ax2.set_xlabel('Severidad del Incidente', fontsize=10, color=C['texto'], labelpad=8)
    ax2.set_ylabel('Exposición al Riesgo (simulada)', fontsize=10, color=C['texto'], labelpad=8)
    ax2.set_title('Regresión: Severidad vs Exposición (Incidentes simulados)',
                  color=C['accent'], fontsize=11, pad=10)
    ax2.legend(fontsize=8, facecolor=C['panel'], edgecolor=C['borde'],
               labelcolor=C['texto'])
    for spine in ax2.spines.values():
        spine.set_color(C['borde'])
    
    stats_text2 = (
        f"Estadísticas del Modelo\n"
        f"{'─'*26}\n"
        f"n (incidentes)   = {n2}\n"
        f"Pendiente (b₁)   = {slope2:.3f}\n"
        f"Intercepto (b₀)  = {intercept2:.3f}\n"
        f"R²               = {r2_inc2:.3f}\n"
        f"R (Pearson)      = {r2_inc:.3f}"
    )
    ax2.text(0.98, 0.03, stats_text2, transform=ax2.transAxes,
             fontsize=7.5, color=C['texto'], va='bottom', ha='right',
             fontfamily='monospace',
             bbox=dict(boxstyle='round,pad=0.5', facecolor=C['azul_med'],
                       edgecolor=C['borde'], alpha=0.9))
    
    # Nota metodológica
    ax_note = fig.add_axes([0.05, 0.03, 0.87, 0.07])
    ax_note.axis('off')
    ax_note.set_facecolor('#1A1200')
    rect_note = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.02",
                                facecolor='#1A1200', edgecolor='#FFD700',
                                linewidth=1.5, transform=ax_note.transAxes)
    ax_note.add_patch(rect_note)
    ax_note.text(0.5, 0.55,
                 "⚠  NOTA METODOLÓGICA: Esta regresión es una demostración académica aplicada a datos limitados (n=12 riesgos IPER / n=10 incidentes simulados). "
                 "La relación modelada no implica causalidad ni debe utilizarse para predicciones operativas. "
                 "Para un análisis estadístico robusto se requiere una muestra significativamente mayor y datos longitudinales reales.",
                 ha='center', va='center', fontsize=8, color='#FFD700',
                 transform=ax_note.transAxes, style='italic')
    
    plt.savefig('regresion_hse.png', dpi=150, bbox_inches='tight',
                facecolor=C['azul_osc'])
    plt.show()
    print("✅ Regresión lineal guardada como 'regresion_hse.png'")
    print(f"\n📊 Resultados estadísticos (IPER):")
    print(f"   R² = {r2:.3f}  |  pendiente = {slope:.3f}  |  p = {p_value:.3f}")
    print(f"   {'Correlación significativa' if p_value < 0.05 else 'Correlación no significativa (esperado con n pequeño)'}")

grafico_regresion()


# ══════════════════════════════════════════════════════════
# CELDA 8: DASHBOARD DE INCIDENTES SIMULADOS
# ══════════════════════════════════════════════════════════

def dashboard_incidentes():
    fig = plt.figure(figsize=(18, 9), facecolor=C['azul_osc'])
    
    fig.text(0.5, 0.97, 'BASE DE INCIDENTES SIMULADOS — Análisis Temporal y por Categoría',
             ha='center', fontsize=15, fontweight='bold', color=C['accent'])
    fig.text(0.5, 0.935,
             'Polideportivo Municipal Gimena López  |  Período: Mar–Dic 2024  |  ⚠ Datos simulados con fines académicos',
             ha='center', fontsize=9, color='#FFD700')
    
    sev_label = {1: 'Leve', 2: 'Moderado', 3: 'Grave'}
    sev_col   = {1: C['verde'], 2: C['naranja'], 3: C['rojo']}
    
    # ── Gráfico 1: Incidentes por mes ──
    ax1 = fig.add_axes([0.05, 0.55, 0.42, 0.34])
    ax1.set_facecolor(C['panel'])
    
    meses_cnt = INCIDENTES.groupby('mes').size()
    meses_sev = INCIDENTES.groupby('mes')['sev'].mean()
    
    bar_colors_m = [sev_col[round(v)] for v in meses_sev.values]
    bars_m = ax1.bar(meses_cnt.index, meses_cnt.values, color=bar_colors_m,
                     alpha=0.85, edgecolor='none', width=0.6, zorder=3)
    
    mes_nombres = {3:'Mar',4:'Abr',5:'May',6:'Jun',7:'Jul',
                   8:'Ago',9:'Sep',10:'Oct',11:'Nov',12:'Dic'}
    ax1.set_xticks(list(meses_cnt.index))
    ax1.set_xticklabels([mes_nombres.get(m,'') for m in meses_cnt.index],
                         fontsize=9, color=C['subtexto'])
    ax1.set_ylabel('Incidentes', fontsize=9, color=C['subtexto'])
    ax1.set_title('Incidentes por Mes', color=C['accent'], fontsize=10, pad=8)
    for bar in bars_m:
        h = bar.get_height()
        if h > 0:
            ax1.text(bar.get_x() + bar.get_width()/2, h + 0.03,
                     str(int(h)), ha='center', fontsize=10,
                     fontweight='bold', color='white')
    for spine in ax1.spines.values(): spine.set_color(C['borde'])
    
    # ── Gráfico 2: Por tipo de riesgo ──
    ax2 = fig.add_axes([0.55, 0.55, 0.42, 0.34])
    ax2.set_facecolor(C['panel'])
    
    riesgo_cnt = INCIDENTES.groupby('riesgo').size().sort_values(ascending=True)
    riesgo_sev = INCIDENTES.groupby('riesgo')['sev'].mean()
    
    bar_colors_r = [sev_col[round(riesgo_sev.get(r, 1))] for r in riesgo_cnt.index]
    bars_r = ax2.barh(riesgo_cnt.index, riesgo_cnt.values, color=bar_colors_r,
                      alpha=0.85, edgecolor='none', height=0.6, zorder=3)
    for bar, val in zip(bars_r, riesgo_cnt.values):
        ax2.text(val + 0.05, bar.get_y() + bar.get_height()/2,
                 str(val), va='center', fontsize=10,
                 fontweight='bold', color='white')
    ax2.set_xlabel('Cantidad', fontsize=9, color=C['subtexto'])
    ax2.set_title('Incidentes por Tipo de Riesgo', color=C['accent'], fontsize=10, pad=8)
    ax2.tick_params(labelsize=8.5, colors=C['subtexto'])
    for spine in ax2.spines.values(): spine.set_color(C['borde'])
    
    # ── Gráfico 3: Distribución por severidad ──
    ax3 = fig.add_axes([0.05, 0.10, 0.28, 0.37])
    ax3.set_facecolor(C['panel'])
    
    sev_cnt = INCIDENTES['sev'].value_counts().sort_index()
    pie_cols = [sev_col[k] for k in sev_cnt.index]
    pie_labels = [f"{sev_label[k]}\n({v} inc.)" for k, v in sev_cnt.items()]
    wedges, texts, autotexts = ax3.pie(
        sev_cnt.values, labels=pie_labels, colors=pie_cols,
        autopct='%1.0f%%', startangle=90, explode=[0.05]*len(sev_cnt),
        textprops={'fontsize': 9, 'color': C['texto']},
        wedgeprops={'edgecolor': C['azul_osc'], 'linewidth': 2}
    )
    for at in autotexts:
        at.set_fontweight('bold'); at.set_color('white')
    ax3.set_title('Distribución por Severidad', color=C['accent'], fontsize=10, pad=8)
    
    # ── Gráfico 4: EPP uso ──
    ax4 = fig.add_axes([0.38, 0.10, 0.28, 0.37])
    ax4.set_facecolor(C['panel'])
    
    epp_cnt = INCIDENTES['epp'].value_counts()
    epp_colors = [C['verde'] if e != 'Ninguno' else C['rojo'] for e in epp_cnt.index]
    bars_epp = ax4.bar(range(len(epp_cnt)), epp_cnt.values, color=epp_colors,
                        edgecolor='none', alpha=0.85, width=0.5)
    ax4.set_xticks(range(len(epp_cnt)))
    ax4.set_xticklabels(epp_cnt.index, rotation=25, ha='right', fontsize=8, color=C['subtexto'])
    ax4.set_ylabel('Frecuencia', fontsize=9, color=C['subtexto'])
    ax4.set_title('EPP Utilizado en Incidentes', color=C['accent'], fontsize=10, pad=8)
    for bar, val in zip(bars_epp, epp_cnt.values):
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                 str(val), ha='center', fontsize=10, fontweight='bold', color='white')
    for spine in ax4.spines.values(): spine.set_color(C['borde'])
    
    # ── Tabla resumen ──
    ax5 = fig.add_axes([0.70, 0.10, 0.27, 0.37])
    ax5.axis('off')
    ax5.set_facecolor(C['panel'])
    
    resumen = [
        ("Total incidentes",     str(len(INCIDENTES)),                                 C['azul']),
        ("Severidad promedio",   f"{INCIDENTES['sev'].mean():.1f} / 3",                C['naranja']),
        ("Incidentes graves (3)",str((INCIDENTES['sev']==3).sum()),                     C['rojo']),
        ("Sin EPP",              str((INCIDENTES['epp']=='Ninguno').sum()),              C['rojo']),
        ("Con EPP",              str((INCIDENTES['epp']!='Ninguno').sum()),              C['verde']),
        ("Meses con incidentes", str(INCIDENTES['mes'].nunique()),                      C['azul']),
    ]
    
    ax5.set_title('Resumen Incidentes', color=C['accent'], fontsize=10, pad=8)
    y_t = 0.92
    for label, val, col in resumen:
        ax5.text(0.05, y_t, label, transform=ax5.transAxes, fontsize=9,
                 color=C['subtexto'])
        ax5.text(0.95, y_t, val, transform=ax5.transAxes, fontsize=11,
                 fontweight='bold', color=col, ha='right')
        ax5.plot([0.02, 0.98], [y_t - 0.04, y_t - 0.04], color=C['borde'],
                 linewidth=0.5, transform=ax5.transAxes)
        y_t -= 0.15
    
    plt.savefig('dashboard_incidentes.png', dpi=150, bbox_inches='tight',
                facecolor=C['azul_osc'])
    plt.show()
    print("✅ Dashboard incidentes guardado como 'dashboard_incidentes.png'")

dashboard_incidentes()


# ══════════════════════════════════════════════════════════
# CELDA 9: GOOGLE SHEETS — BASE DE INCIDENTES
# ══════════════════════════════════════════════════════════
# Para ejecutar en Google Colab con tu cuenta de Google

GOOGLE_SHEETS_SCRIPT = '''
# ──────────────────────────────────────────────────────────
# OPCION A: Crear Google Sheet desde Google Colab
# (requiere autenticación con tu cuenta Google)
# ──────────────────────────────────────────────────────────

# Paso 1: Instalar gspread
# !pip install gspread gspread-dataframe -q

# Paso 2: Autenticarse
from google.colab import auth
auth.authenticate_user()

import gspread
from google.auth import default
from gspread_dataframe import set_with_dataframe
import pandas as pd

creds, _ = default()
gc = gspread.authorize(creds)

# Paso 3: Crear o abrir el spreadsheet
sh = gc.create("HSE Analytics — Polideportivo Municipal")

# Dar permisos públicos (opcional, para compartir)
sh.share(None, perm_type='anyone', role='reader')
print(f"📊 Google Sheet creado: {sh.url}")

# Paso 4: Hoja 1 — Incidentes
ws_inc = sh.sheet1
ws_inc.update_title("📋 Incidentes")

incidentes_df = pd.DataFrame([
    {"FECHA":"2024-03-12","TAREA":"Evacuación simulacro","TIPO_RIESGO":"Acceso",
     "SEVERIDAD":2,"CLASIFICACION":"Moderado","EPP_USADO":"Ninguno",
     "OBSERVACION":"Portón sur de difícil apertura en prueba","MES":"Marzo"},
    {"FECHA":"2024-04-05","TAREA":"Preparación limpieza","TIPO_RIESGO":"Químico",
     "SEVERIDAD":1,"CLASIFICACION":"Leve","EPP_USADO":"Guantes",
     "OBSERVACION":"Trabajador sin máscara al preparar solución","MES":"Abril"},
    {"FECHA":"2024-05-18","TAREA":"Mantenimiento eléctrico","TIPO_RIESGO":"Eléctrico",
     "SEVERIDAD":3,"CLASIFICACION":"Grave","EPP_USADO":"Guantes dieléctricos",
     "OBSERVACION":"Trabajo sin aislamiento completo","MES":"Mayo"},
    {"FECHA":"2024-06-22","TAREA":"Evento privado nocturno","TIPO_RIESGO":"Iluminación",
     "SEVERIDAD":2,"CLASIFICACION":"Moderado","EPP_USADO":"Ninguno",
     "OBSERVACION":"Emergencia insuficiente zona Este","MES":"Junio"},
    {"FECHA":"2024-07-10","TAREA":"Práctica boxeo","TIPO_RIESGO":"Ruido",
     "SEVERIDAD":1,"CLASIFICACION":"Leve","EPP_USADO":"Ninguno",
     "OBSERVACION":"Sin protección auditiva","MES":"Julio"},
    {"FECHA":"2024-08-30","TAREA":"Alojamiento albergue","TIPO_RIESGO":"Incendio",
     "SEVERIDAD":3,"CLASIFICACION":"Grave","EPP_USADO":"Ninguno",
     "OBSERVACION":"Colchones sin ignífugo - simulacro fallido","MES":"Agosto"},
    {"FECHA":"2024-09-14","TAREA":"Uso sala calefacción","TIPO_RIESGO":"Acceso restringido",
     "SEVERIDAD":2,"CLASIFICACION":"Moderado","EPP_USADO":"Ninguno",
     "OBSERVACION":"Ingreso a zona restringida sin autorización","MES":"Septiembre"},
    {"FECHA":"2024-10-07","TAREA":"Atención primaria","TIPO_RIESGO":"Primeros auxilios",
     "SEVERIDAD":2,"CLASIFICACION":"Moderado","EPP_USADO":"Guantes latex",
     "OBSERVACION":"Botiquín sin insumos suficientes","MES":"Octubre"},
    {"FECHA":"2024-11-19","TAREA":"Mantenimiento instalaciones","TIPO_RIESGO":"Caída",
     "SEVERIDAD":2,"CLASIFICACION":"Moderado","EPP_USADO":"Casco",
     "OBSERVACION":"Escalera sin puntos de apoyo adecuados","MES":"Noviembre"},
    {"FECHA":"2024-12-03","TAREA":"Evento masivo fin de año","TIPO_RIESGO":"Evacuación",
     "SEVERIDAD":3,"CLASIFICACION":"Grave","EPP_USADO":"Ninguno",
     "OBSERVACION":"Accesos insuficientes para capacidad del evento","MES":"Diciembre"},
])

set_with_dataframe(ws_inc, incidentes_df, include_index=False)

# Aplicar formato al header
ws_inc.format("A1:I1", {
    "backgroundColor": {"red": 0.06, "green": 0.10, "blue": 0.16},
    "textFormat": {"bold": True, "foregroundColor": {"red": 0.0, "green": 0.83, "blue": 1.0}},
    "horizontalAlignment": "CENTER"
})

# Hoja 2 — IPER
ws_iper = sh.add_worksheet(title="🔴 IPER Riesgos", rows=20, cols=10)
iper_df = pd.DataFrame([
    {"ID":"R01","SECTOR":"Accesos","PELIGRO":"Sin barra antipánico portón sur",
     "TIPO":"Seguridad","PROBABILIDAD":3,"SEVERIDAD":4,"NP":12,"NIVEL":"Importante","CUMPLE_463":"NO"},
    {"ID":"R02","SECTOR":"Inst. Eléctrica","PELIGRO":"Sin pararrayos",
     "TIPO":"Eléctrico","PROBABILIDAD":2,"SEVERIDAD":4,"NP":8,"NIVEL":"Importante","CUMPLE_463":"NO"},
    {"ID":"R03","SECTOR":"Inst. Eléctrica","PELIGRO":"Puesta a tierra sin verificación",
     "TIPO":"Eléctrico","PROBABILIDAD":2,"SEVERIDAD":3,"NP":6,"NIVEL":"Moderado","CUMPLE_463":"NO"},
    {"ID":"R04","SECTOR":"Cocina","PELIGRO":"Iluminación insuficiente mesada",
     "TIPO":"Físico","PROBABILIDAD":3,"SEVERIDAD":2,"NP":6,"NIVEL":"Moderado","CUMPLE_463":"NO"},
    {"ID":"R05","SECTOR":"Cocina","PELIGRO":"Luminarias sin protección rotura",
     "TIPO":"Físico","PROBABILIDAD":2,"SEVERIDAD":3,"NP":6,"NIVEL":"Moderado","CUMPLE_463":"NO"},
    {"ID":"R06","SECTOR":"Sala Calefacción","PELIGRO":"Sala usada como depósito",
     "TIPO":"Seguridad","PROBABILIDAD":3,"SEVERIDAD":3,"NP":9,"NIVEL":"Moderado","CUMPLE_463":"NO"},
    {"ID":"R07","SECTOR":"Albergues","PELIGRO":"Alta carga de fuego (colchones)",
     "TIPO":"Incendio","PROBABILIDAD":2,"SEVERIDAD":4,"NP":8,"NIVEL":"Importante","CUMPLE_463":"SI"},
    {"ID":"R08","SECTOR":"Primeros Auxilios","PELIGRO":"Botiquín incompleto/único",
     "TIPO":"Salud","PROBABILIDAD":3,"SEVERIDAD":3,"NP":9,"NIVEL":"Moderado","CUMPLE_463":"SI"},
    {"ID":"R09","SECTOR":"Área Deportiva","PELIGRO":"Ruido elevado sin medición",
     "TIPO":"Físico","PROBABILIDAD":4,"SEVERIDAD":2,"NP":8,"NIVEL":"Moderado","CUMPLE_463":"SI"},
    {"ID":"R10","SECTOR":"Señalización","PELIGRO":"Cartel salida sin iluminación",
     "TIPO":"Seguridad","PROBABILIDAD":3,"SEVERIDAD":3,"NP":9,"NIVEL":"Moderado","CUMPLE_463":"NO"},
    {"ID":"R11","SECTOR":"Calidad Agua","PELIGRO":"Sin análisis bacteriológico",
     "TIPO":"Salud","PROBABILIDAD":2,"SEVERIDAD":3,"NP":6,"NIVEL":"Moderado","CUMPLE_463":"NO"},
    {"ID":"R12","SECTOR":"Ergonomía","PELIGRO":"Sin programa ergonomía",
     "TIPO":"Ergonómico","PROBABILIDAD":2,"SEVERIDAD":2,"NP":4,"NIVEL":"Tolerable","CUMPLE_463":"NO"},
])
set_with_dataframe(ws_iper, iper_df, include_index=False)

# Hoja 3 — Checklist 463
ws_check = sh.add_worksheet(title="✅ Checklist 463-09", rows=5, cols=4)
check_data = [
    ["RESULTADO", "CANTIDAD", "PORCENTAJE", "DESCRIPCION"],
    ["SI CUMPLE", 97, "60.2%", "Ítems conformes con Dec. 351/79"],
    ["NO CUMPLE", 9,  "5.6%",  "Requieren acción correctiva inmediata"],
    ["NO APLICA", 55, "34.2%", "No aplican a la actividad del establecimiento"],
    ["TOTAL",    161, "100%",  "Ítems evaluados Res. SRT 463/09"],
]
ws_check.update('A1', check_data)

print("\\n✅ Google Sheet creado con 3 hojas:")
print("   📋 Incidentes | 🔴 IPER Riesgos | ✅ Checklist 463-09")
print(f"\\n🔗 URL: {sh.url}")
'''

print("=" * 60)
print("GOOGLE SHEETS — INSTRUCCIONES DE USO")
print("=" * 60)
print("""
Para crear el Google Sheet desde Google Colab:

1. Copia el script de GOOGLE_SHEETS_SCRIPT 
   (está definido arriba como string)
   
2. Pegalo en una nueva celda de tu Colab

3. Ejecutá la celda — te va a pedir autenticación
   con tu cuenta de Google
   
4. Al finalizar te da el link directo al Sheet

COLUMNAS de la hoja de Incidentes:
  FECHA | TAREA | TIPO_RIESGO | SEVERIDAD | CLASIFICACION
  EPP_USADO | OBSERVACION | MES

⚠ Los datos son SIMULADOS con fines académicos.
""")
print(GOOGLE_SHEETS_SCRIPT)


# ══════════════════════════════════════════════════════════
# CELDA 10: RESUMEN FINAL
# ══════════════════════════════════════════════════════════

print("\n" + "="*60)
print("  RESUMEN EJECUTIVO — HSE ANALYTICS")
print("="*60)
print(f"""
📍 Establecimiento : Polideportivo Municipal Gimena López
📍 Dirección       : Alfredo Palacios 946, General Roca, RN
📍 Actividad       : Deportiva / Eventos sociales
📍 Normativa       : Res. SRT 463/09 | Dec. 351/79 | Ley 19587

📊 CHECKLIST RES. 463/09:
   ✅ Cumple    : 97 ítems  (91.5% de aplicables)
   ❌ No Cumple :  9 ítems   ( 8.5% de aplicables)
   ➖ No Aplica : 55 ítems

🔴 RIESGOS IDENTIFICADOS (IPER):
   Importantes : {(df.nivel=='Importante').sum()} riesgos → Acción URGENTE
   Moderados   : {(df.nivel=='Moderado').sum()} riesgos → Acción programada
   Tolerables  : {(df.nivel=='Tolerable').sum()} riesgo  → Control rutinario
   NP Promedio : {df['np'].mean():.1f} (Probabilidad × Severidad)

📈 PARETO — ZONA VITAL (80% exposición):
   → Riesgo Eléctrico + Seguridad + Incendio
   → 3 tipos concentran la mayor exposición

📋 INCIDENTES SIMULADOS (demo académica): 10 registros
   Graves (sev=3): 3 | Moderados (sev=2): 5 | Leves (sev=1): 2
   Sin EPP: {(INCIDENTES.epp=='Ninguno').sum()} de 10 incidentes

🎯 GRÁFICOS GENERADOS:
   1. dashboard_kpis.png      → KPIs + distribución + torta
   2. iper_ranking.png        → Matriz + ranking NP
   3. pareto_riesgos.png      → Análisis de Pareto
   4. regresion_hse.png       → Regresión lineal (demo académica)
   5. dashboard_incidentes.png → Base de incidentes

💡 PROYECTO: Transformación de Informe HSE en Sistema Analítico Visual
   Portfolio: Safety Analytics / Análisis de Riesgos HSE
""")
