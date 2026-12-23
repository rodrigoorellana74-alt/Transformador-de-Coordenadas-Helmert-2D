import io
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
from helmert import calcular_helmert, transformar

st.set_page_config(page_title="Laboratorio Virtual de Geomensura", page_icon="🌐", layout="wide")
st.markdown("""<style>
.block-container {padding-top:1.6rem; max-width:1250px}
h1,h2,h3 {color:#574332}
[data-testid="stMetric"] {background:#f4f0e8; padding:12px; border-radius:10px}
</style>""", unsafe_allow_html=True)
st.title("🌐 Laboratorio Virtual de Geomensura")
st.markdown("**Herramienta profesional + espacio de aprendizaje interactivo** · Versión web 1.1")
st.caption("Módulo 01 · Transformación Helmert 2D · Uso académico · Rodrigo Orellana Ramírez, Ingeniero Geomensor")
st.info("Esta herramienta ajusta una semejanza plana entre S1 y S2. No constituye por sí sola una transformación oficial de datum. Comprueba sistemas de referencia, unidades y calidad de controles.")

CONTROL_COLS = ["Vertice", "Norte S1", "Este S1", "Norte S2", "Este S2"]
NEW_COLS = ["Vertice", "Norte S1", "Este S1"]
EJEMPLO = pd.DataFrame([
    ["PR-BP3", 5749.507, 19548.540, 7405377.625, 519365.953],
    ["AUX4", 4340.350, 19698.944, 7403969.684, 519516.603]], columns=CONTROL_COLS)

def tabla_vacia(cols):
    return pd.DataFrame(columns=cols)

if 'controles' not in st.session_state:
    st.session_state.controles = EJEMPLO.copy()
if 'nuevos' not in st.session_state:
    st.session_state.nuevos = pd.DataFrame([['P-01', 5000.0, 19700.0]], columns=NEW_COLS)

def puntos_control(df):
    if len(df) < 2:
        raise ValueError("Ingresa al menos dos puntos comunes.")
    if df[CONTROL_COLS].isnull().any().any():
        raise ValueError("Completa todas las coordenadas de los controles.")
    if df['Vertice'].astype(str).str.strip().eq('').any() or df['Vertice'].duplicated().any():
        raise ValueError("Cada control debe tener un nombre único y no vacío.")
    nums = df[CONTROL_COLS[1:]].apply(pd.to_numeric, errors='raise')
    if not np.isfinite(nums.to_numpy(dtype=float)).all():
        raise ValueError("Las coordenadas deben ser números finitos.")
    return [(str(row['Vertice']), *[float(row[c]) for c in CONTROL_COLS[1:]]) for _, row in df.iterrows()]

def excel_bytes(df):
    b = io.BytesIO()
    with pd.ExcelWriter(b, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Resultados Helmert 2D')
    return b.getvalue()

t1,t2,t3,t4=st.tabs(["📐 Transformación", "📊 Análisis del ajuste", "🎓 Laboratorio académico", "📚 Manual y ayuda"])
with t1:
    st.subheader("1. Determinación de parámetros")
    st.caption("Ingresa coordenadas de vértices comunes en ambos sistemas. Puedes editar, agregar o eliminar filas.")
    controles=st.data_editor(st.session_state.controles, num_rows='dynamic', hide_index=True, use_container_width=True, key='editor_control')
    if st.button("Cargar ejemplo original", key='ejemplo'):
        st.session_state.controles=EJEMPLO.copy()
        st.rerun()
    try:
        puntos=puntos_control(controles)
        p=calcular_helmert(puntos)
        st.success(f"Parámetros calculados con {len(puntos)} puntos comunes.")
        st.markdown("#### Parámetros de transformación")
        tabla_parametros = pd.DataFrame([
            ("Traslación Norte (N₀)", f"{p['No']:.6f}", "m"),
            ("Traslación Este (E₀)", f"{p['Eo']:.6f}", "m"),
            ("Coeficiente a", f"{p['a']:.12f}", "adimensional"),
            ("Coeficiente b", f"{p['b']:.12f}", "adimensional"),
            ("Factor de escala k", f"{p['k']:.12f}", "adimensional"),
            ("Diferencia de escala", f"{p['ppm']:.3f}", "ppm"),
            ("Rotación", f"{p['angulo']:.10f}", "grados")],
            columns=["Parámetro", "Valor", "Unidad"])
        st.dataframe(tabla_parametros, hide_index=True, use_container_width=True)
        grados = abs(p['angulo']); gg=int(grados); mm=int((grados-gg)*60); ss=((grados-gg)*60-mm)*60
        st.caption(f"Rotación GMS: {'−' if p['angulo'] < 0 else '+'}{gg}° {mm:02d}′ {ss:08.5f}″")
        st.subheader("2. Transformar puntos")
        uploaded=st.file_uploader("Importar puntos desde Excel (.xlsx)", type='xlsx')
        if uploaded is not None:
            try:
                imp=pd.read_excel(uploaded, engine='openpyxl')
                if list(imp.columns[:3]) != ['Vertice','Norte','Este']:
                    raise ValueError('La primera hoja debe comenzar con: Vertice | Norte | Este.')
                imp=imp.iloc[:,:3].copy()
                imp.columns=NEW_COLS
                st.session_state.nuevos=imp
                st.caption('Archivo leído. Para sustituir la tabla, pulsa «Aplicar importación».')
                if st.button('Aplicar importación', key='aplicar_importacion'):
                    st.session_state.pop('editor_nuevos', None)
                    st.rerun()
            except Exception as e:
                st.error(f"No se pudo importar: {e}")
        nuevos=st.data_editor(st.session_state.nuevos, num_rows='dynamic', hide_index=True, use_container_width=True, key='editor_nuevos')
        if len(nuevos):
            try:
                if nuevos[NEW_COLS].isnull().any().any():
                    raise ValueError('Completa todas las celdas de los puntos a transformar.')
                nums=nuevos[NEW_COLS[1:]].apply(pd.to_numeric, errors='raise').to_numpy(dtype=float)
                if not np.isfinite(nums).all():
                    raise ValueError('Solo se admiten coordenadas finitas.')
                salida=nuevos.copy()
                transformados=[transformar(n,e,p) for n,e in nums]
                salida['Norte S2']=[v[0] for v in transformados]
                salida['Este S2']=[v[1] for v in transformados]
                st.dataframe(salida.style.format({c:'{:.4f}' for c in salida.columns if c != 'Vertice'}), hide_index=True, use_container_width=True)
                st.download_button('⬇️ Descargar resultados Excel', excel_bytes(salida), file_name='resultados_helmert_2d.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            except Exception as e:
                st.warning(f"Revisa los puntos a transformar: {e}")
        else:
            st.caption('Agrega al menos un punto para transformarlo.')
    except Exception as e:
        st.warning(f"Revisa los controles: {e}")

with t2:
    st.subheader("Residuos del ajuste")
    try:
        puntos=puntos_control(controles)
        p=calcular_helmert(puntos)
        st.write(f"**Grados de libertad:** {p['gl']}")
        if p['gl']==0:
            st.warning('Con dos puntos el sistema queda exactamente determinado. No existe redundancia para evaluar estadísticamente el ajuste.')
        else:
            st.metric('Sigma cero (modelo de pesos unitarios)', f"{p['sigma0']:.6f} m")
            residuos=p['residuos'].reshape(-1,2)
            df=pd.DataFrame({'Vértice':[x[0] for x in puntos], 'vN (m)':residuos[:,0], 'vE (m)':residuos[:,1], 'Módulo (m)':np.linalg.norm(residuos,axis=1)})
            st.dataframe(df, hide_index=True, use_container_width=True)
            st.bar_chart(df.set_index('Vértice')[['vN (m)','vE (m)']])
            peor=df.loc[df['Módulo (m)'].idxmax()]
            st.info(f"Mayor residuo planimétrico: {peor['Vértice']} ({peor['Módulo (m)']:.5f} m). Revisar identificación, precisión y distribución antes de descartar un control.")
            st.caption('Residuo = coordenada calculada − observada. Un residuo elevado exige revisión, pero no demuestra por sí solo que el control sea erróneo.')
        st.markdown("#### Distribución espacial de controles en S1")
        controles_graf = pd.DataFrame([{'Vértice':q[0], 'Este S1':q[2], 'Norte S1':q[1]} for q in puntos])
        st.scatter_chart(controles_graf, x='Este S1', y='Norte S1', size=100)
        st.caption('Gráfico en coordenadas planas S1. La dispersión geométrica es relevante para interpretar la extrapolación del modelo.')
    except Exception as e:
        st.info(f"Completa controles válidos en la primera pestaña: {e}")

with t3:
    st.subheader('Aprender experimentando')
    st.markdown('**Experimento 1:** utiliza los dos controles del ejemplo. Observa que los grados de libertad son cero. Agrega un tercer punto común medido de forma independiente y compara los residuos.')
    st.markdown('**Experimento 2:** modifica ligeramente una coordenada de destino y observa cómo cambian los parámetros y residuos.')
    st.markdown('**Experimento 3:** compara la solución usando controles cercanos entre sí frente a controles distribuidos alrededor del área de trabajo.')
    st.markdown('**Preguntas de reflexión:** ¿por qué dos controles no permiten detectar inconsistencias internas? ¿Qué efecto tiene una mala distribución geométrica de los puntos?')
    st.markdown('### Lista de comprobación antes de usar resultados')
    st.checkbox('He identificado datum, proyección y unidades de S1 y S2')
    st.checkbox('He comprobado la correspondencia de los vértices comunes')
    st.checkbox('He revisado la distribución geométrica de los controles')
    st.checkbox('He interpretado residuos y grados de libertad')
    st.markdown('### Modelo de semejanza 2D')
    st.latex(r'N_2=N_0+aN_1-bE_1')
    st.latex(r'E_2=E_0+bN_1+aE_1')
    st.latex(r'a=k\cos\theta,\quad b=k\sin\theta')
    st.caption('Se estiman N₀, E₀, a y b por mínimos cuadrados ordinarios. Para proyectos reales, revisa unidades, precisión, proyección, datum y época cuando corresponda.')

with t4:
    st.subheader('Manual de usuario original · Versión 1.08')
    manual=Path(__file__).with_name('Manual_de_Usuario_Helmert_2D_V1.08_editable.pdf')
    if manual.exists():
        st.download_button('📄 Descargar manual PDF', manual.read_bytes(), file_name=manual.name, mime='application/pdf')
    else:
        st.warning('Para habilitar la descarga, sube el PDF a la misma carpeta que app.py.')
    st.markdown('**Flujo de trabajo:** puntos comunes → calcular parámetros → incorporar puntos S1 → transformar → revisar → exportar.')
    st.markdown('**Excel de entrada:** primera hoja con encabezados exactos `Vertice`, `Norte`, `Este`, y coordenadas numéricas desde la segunda fila.')
    st.markdown('**Nota:** el manual V1.08 documenta la aplicación de escritorio. Esta interfaz web puede diferir en botones y disposición.')
    st.caption('Autor: Rodrigo Orellana Ramírez · Contacto: rodrigo.orellana@ingeodat.cl')
