import io
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
from helmert import calcular_helmert, transformar

st.set_page_config(page_title="Transformador de Coordenadas Helmert 2D", page_icon="🌐", layout="wide")
st.markdown("<style>.block-container{max-width:1200px;padding-top:1.4rem}h1,h2,h3{color:#574332}</style>",unsafe_allow_html=True)
st.title("🌐 Transformador de Coordenadas Helmert 2D")
st.caption("Módulo 01 · Helmert 2D · Versión web 1.2")
st.markdown("**Rodrigo Orellana Ramírez**  \nIngeniero Geomensor / Licenciado en Ingeniería Aplicada  \n📧 [rodrigo.orellana74@gmail.com](mailto:rodrigo.orellana74@gmail.com)")
st.caption("Si tienes consultas, comentarios o sugerencias para mejorar esta herramienta académica, puedes escribirme al correo indicado.")
st.info("Herramienta académica de semejanza plana S1 → S2. No reemplaza una transformación geodésica oficial de datum. Verifica proyección, unidades y calidad de controles.")
C=['Vertice','Norte S1','Este S1','Norte S2','Este S2']
T=['Vertice','Norte S1','Este S1']
ORIGINAL=pd.DataFrame([['PR-BP3',5749.507,19548.540,7405377.625,519365.953],['AUX4',4340.350,19698.944,7403969.684,519516.603]],columns=C)
# DATOS SIMULADOS, NO MEDICIONES REALES. Discrepancias deliberadas en S2.
DIDACTICO=pd.DataFrame([['D-01',1000.,1000.,501500.012,400500.004],['D-02',1000.,2000.,501499.985,401500.009],['D-03',2000.,1000.,502500.008,400499.989],['D-04',2000.,2000.,502499.995,401499.998]],columns=C)
if 'controles' not in st.session_state: st.session_state.controles=ORIGINAL.copy()
if 'nuevos' not in st.session_state: st.session_state.nuevos=pd.DataFrame([['P-01',5000.,19700.]],columns=T)

def leer_controles(df):
    if len(df)<2: raise ValueError('Se requieren al menos dos controles.')
    if df[C].isnull().any().any(): raise ValueError('Hay celdas incompletas.')
    if df.Vertice.astype(str).str.strip().eq('').any() or df.Vertice.duplicated().any(): raise ValueError('Los nombres de los vértices deben ser únicos y no vacíos.')
    nums=df[C[1:]].apply(pd.to_numeric,errors='raise').to_numpy(dtype=float)
    if not np.isfinite(nums).all(): raise ValueError('Las coordenadas deben ser números finitos.')
    return [(str(row.Vertice),*map(float,vals)) for row,vals in zip(df.itertuples(index=False),nums)]

def exportar(df):
    out=io.BytesIO()
    with pd.ExcelWriter(out,engine='openpyxl') as writer: df.to_excel(writer,index=False,sheet_name='Resultados Helmert 2D')
    return out.getvalue()

def cambiar_ejemplo(df):
    st.session_state.controles=df.copy()
    st.session_state.pop('control_editor',None)

p1,p2,p3,p4=st.tabs(['📐 Transformación','📊 Análisis del ajuste','🎓 Laboratorio académico','📚 Manual y ayuda'])
with p1:
    st.subheader('1. Determinación de parámetros')
    controles=st.data_editor(st.session_state.controles,key='control_editor',num_rows='dynamic',hide_index=True,use_container_width=True)
    x,y=st.columns(2)
    with x:
        if st.button('Cargar ejemplo original (2 puntos)',use_container_width=True): cambiar_ejemplo(ORIGINAL);st.rerun()
    with y:
        if st.button('Cargar ejemplo didáctico (4 puntos simulados)',use_container_width=True): cambiar_ejemplo(DIDACTICO);st.rerun()
    if set(controles.Vertice.astype(str))==set(DIDACTICO.Vertice):
        st.warning('Ejemplo sintético con discrepancias centimétricas introducidas deliberadamente. No corresponde a observaciones reales.')
    try:
        puntos=leer_controles(controles); r=calcular_helmert(puntos)
        st.success(f'Parámetros calculados con {len(puntos)} puntos comunes.')
        st.markdown('#### Parámetros de transformación')
        tabla=pd.DataFrame([('Traslación Norte N₀',f"{r['No']:.6f}",'m'),('Traslación Este E₀',f"{r['Eo']:.6f}",'m'),('Coeficiente a',f"{r['a']:.12f}",''),('Coeficiente b',f"{r['b']:.12f}",''),('Factor de escala k',f"{r['k']:.12f}",''),('Diferencia de escala',f"{r['ppm']:.3f}",'ppm'),('Rotación',f"{r['angulo']:.10f}",'grados')],columns=['Parámetro','Valor','Unidad'])
        st.dataframe(tabla,hide_index=True,use_container_width=True)
        g=abs(r['angulo']);d=int(g);m=int((g-d)*60);sec=((g-d)*60-m)*60
        st.caption(f"Rotación GMS: {'−' if r['angulo']<0 else '+'}{d}° {m:02d}′ {sec:08.5f}″")
        st.subheader('2. Transformar puntos')
        archivo=st.file_uploader('Importar Excel con encabezados: Vertice | Norte | Este',type=['xlsx'])
        if archivo is not None:
            try:
                imp=pd.read_excel(archivo,engine='openpyxl')
                if list(imp.columns)!=['Vertice','Norte','Este']: raise ValueError('Encabezados requeridos: Vertice, Norte, Este.')
                if st.button('Aplicar archivo Excel'):
                    st.session_state.nuevos=imp.set_axis(T,axis=1)
                    st.session_state.pop('nuevo_editor',None)
                    st.rerun()
            except Exception as ex: st.error(str(ex))
        nuevos=st.data_editor(st.session_state.nuevos,key='nuevo_editor',num_rows='dynamic',hide_index=True,use_container_width=True)
        if len(nuevos):
            try:
                if nuevos[T].isnull().any().any(): raise ValueError('Completa las filas.')
                xy=nuevos[T[1:]].apply(pd.to_numeric,errors='raise').to_numpy(dtype=float)
                if not np.isfinite(xy).all(): raise ValueError('Valores no finitos.')
                salida=nuevos.copy(); vals=[transformar(n,e,r) for n,e in xy]
                salida['Norte S2']=[v[0] for v in vals];salida['Este S2']=[v[1] for v in vals]
                st.dataframe(salida,hide_index=True,use_container_width=True)
                st.download_button('⬇️ Descargar resultados Excel',exportar(salida),file_name='resultados_helmert_2d.xlsx',mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            except Exception as ex: st.warning(f'Revisa puntos a transformar: {ex}')
    except Exception as ex: st.warning(f'Revisa los controles: {ex}')
with p2:
    st.subheader('Análisis de residuos y geometría')
    try:
        puntos=leer_controles(controles);r=calcular_helmert(puntos)
        st.write(f"**Grados de libertad:** {r['gl']}")
        if r['gl']==0: st.warning('Dos puntos: sistema exactamente determinado, sin redundancia para evaluar el ajuste.')
        else:
            st.metric('Sigma cero (pesos unitarios)',f"{r['sigma0']:.6f} m")
            v=r['residuos'].reshape(-1,2)
            df=pd.DataFrame({'Vértice':[q[0] for q in puntos],'vN (m)':v[:,0],'vE (m)':v[:,1],'Módulo (m)':np.linalg.norm(v,axis=1)})
            st.dataframe(df,hide_index=True,use_container_width=True)
            st.bar_chart(df.set_index('Vértice')[['vN (m)','vE (m)']])
            mayor=df.loc[df['Módulo (m)'].idxmax()]
            st.info(f"Mayor residuo: {mayor['Vértice']} ({mayor['Módulo (m)']:.5f} m). No demuestra por sí solo que el control sea incorrecto.")
        st.markdown('#### Distribución espacial de controles en S1')
        ubic=pd.DataFrame({'Este S1':[q[2] for q in puntos],'Norte S1':[q[1] for q in puntos]})
        st.scatter_chart(ubic,x='Este S1',y='Norte S1',size=100)
        st.caption('Revisa distribución geométrica y calidad de coordenadas antes de extrapolar la transformación.')
    except Exception as ex: st.warning(str(ex))
with p3:
    st.subheader('Laboratorio de aprendizaje')
    st.markdown('**Experimento 1:** compara el ejemplo original (2 controles, gl = 0) con el didáctico simulado (4 controles, gl = 4). Observa sigma cero y residuos.')
    st.markdown('**Experimento 2:** con los cuatro controles simulados, aumenta Norte S2 de D-04 en 0,05 m. Compara el ajuste y vuelve a cargar el ejemplo.')
    st.markdown('**Experimento 3:** elimina D-03 y compara la solución con tres y cuatro puntos. ¿Qué cambia en los grados de libertad?')
    st.caption('Datos sintéticos: transformación teórica sin rotación ni escala, con traslaciones N₀ = 500 500 m y E₀ = 399 500 m; se añadieron pequeñas discrepancias intencionales.')
    st.markdown('### Modelo matemático')
    st.latex(r'N_2=N_0+aN_1-bE_1')
    st.latex(r'E_2=E_0+bN_1+aE_1')
    st.markdown('### Desarrollo del cálculo paso a paso')
    st.caption('El desarrollo se actualiza con los puntos comunes ingresados en la pestaña Transformación. Se utiliza el mismo ajuste de mínimos cuadrados del motor matemático.')
    try:
        puntos_lab = leer_controles(controles)
        resultado_lab = calcular_helmert(puntos_lab)
        n_lab = len(puntos_lab)
        st.markdown('#### Paso 1. Coordenadas de los puntos comunes')
        st.dataframe(pd.DataFrame(puntos_lab, columns=C), hide_index=True, use_container_width=True)
        st.markdown('#### Paso 2. Ecuaciones de observación')
        st.latex(r'N_2=N_0+aN_1-bE_1')
        st.latex(r'E_2=E_0+bN_1+aE_1')
        st.write('Incógnitas: X = [N₀, E₀, a, b]ᵀ. Cada punto aporta dos ecuaciones.')
        A_lab, L_lab = [], []
        for nombre, n1, e1, n2, e2 in puntos_lab:
            A_lab.extend(([1., 0., n1, -e1], [0., 1., e1, n1]))
            L_lab.extend((n2, e2))
        A_lab = np.array(A_lab, dtype=float)
        L_lab = np.array(L_lab, dtype=float)
        with st.expander('Ver matriz de diseño A y vector de observaciones L', expanded=True):
            st.dataframe(pd.DataFrame(A_lab, columns=['N₀', 'E₀', 'a', 'b']), hide_index=True, use_container_width=True)
            st.dataframe(pd.DataFrame({'Observación L (m)': L_lab}), hide_index=True, use_container_width=True)
        st.markdown('#### Paso 3. Estimación por mínimos cuadrados')
        st.latex(r'\hat X=\operatorname*{arg\,min}_X\|AX-L\|^2')
        st.write('Se resuelve numéricamente mediante `numpy.linalg.lstsq`, como en `helmert.py`, sin invertir explícitamente AᵀA.')
        st.dataframe(pd.DataFrame({'Parámetro':['N₀ (m)', 'E₀ (m)', 'a', 'b'],
                                   'Resultado':[f"{resultado_lab['No']:.9f}", f"{resultado_lab['Eo']:.9f}", f"{resultado_lab['a']:.12f}", f"{resultado_lab['b']:.12f}"]}),
                     hide_index=True, use_container_width=True)
        st.markdown('#### Paso 4. Escala y rotación')
        st.latex(r'k=\sqrt{a^2+b^2}\qquad\theta=\operatorname{atan2}(b,a)\qquad ppm=(k-1)\times10^6')
        st.write(f"Escala k = **{resultado_lab['k']:.12f}**; rotación = **{resultado_lab['angulo']:.10f}°**; diferencia de escala = **{resultado_lab['ppm']:.3f} ppm**.")
        st.markdown('#### Paso 5. Sustitución y comprobación punto por punto')
        filas_lab=[]
        for nombre, n1, e1, n2, e2 in puntos_lab:
            n_calc, e_calc = transformar(n1, e1, resultado_lab)
            filas_lab.append({'Vértice':nombre, 'N₂ observado (m)':n2, 'N₂ calculado (m)':n_calc,
                             'vN = calc. − obs. (m)':n_calc-n2, 'E₂ observado (m)':e2,
                             'E₂ calculado (m)':e_calc, 'vE = calc. − obs. (m)':e_calc-e2})
        st.dataframe(pd.DataFrame(filas_lab).style.format(precision=6), hide_index=True, use_container_width=True)
        with st.expander('Ver sustitución numérica para cada vértice'):
            for nombre, n1, e1, n2, e2 in puntos_lab:
                n_calc, e_calc = transformar(n1, e1, resultado_lab)
                st.markdown(f'**{nombre}**')
                st.code(f"N₂ = {resultado_lab['No']:.9f} + ({resultado_lab['a']:.12f} × {n1:.3f}) − ({resultado_lab['b']:.12f} × {e1:.3f}) = {n_calc:.6f} m\n"
                        f"E₂ = {resultado_lab['Eo']:.9f} + ({resultado_lab['b']:.12f} × {n1:.3f}) + ({resultado_lab['a']:.12f} × {e1:.3f}) = {e_calc:.6f} m", language='text')
        st.markdown('#### Paso 6. Residuos y grados de libertad')
        st.latex(r'v=A\hat X-L\qquad gl=2n-4')
        st.write(f"Puntos comunes: **{n_lab}**; observaciones: **{2*n_lab}**; incógnitas: **4**; grados de libertad: **{resultado_lab['gl']}**.")
        if resultado_lab['gl'] > 0:
            st.latex(r'\hat\sigma_0=\sqrt{\frac{v^Tv}{2n-4}}')
            st.write(f"vᵀv = **{resultado_lab['vtv']:.10f} m²**; sigma cero = **{resultado_lab['sigma0']:.6f} m** (pesos unitarios).")
        else:
            st.info('Con dos puntos comunes, gl = 0: la transformación está exactamente determinada. No hay redundancia para estimar sigma cero ni evaluar la calidad del ajuste a partir de los residuos.')
        st.caption('Las cifras mostradas están redondeadas para lectura; el programa calcula con precisión numérica completa. Verifica siempre unidades, proyección y calidad de los controles.')
    except Exception as ex:
        st.warning(f'No se puede mostrar el desarrollo hasta corregir los controles: {ex}')
    st.markdown('### Lista de verificación técnica')
    for texto in ['Identifiqué los sistemas, proyecciones y unidades','Verifiqué la correspondencia física de los vértices','Revisé la distribución de controles','Interpreté residuos y grados de libertad']:
        st.checkbox(texto)
with p4:
    st.subheader('Manual de usuario Helmert 2D V1.08')
    manual=Path(__file__).with_name('Manual_de_Usuario_Helmert_2D_V1.08_editable.pdf')
    if manual.exists(): st.download_button('📄 Descargar manual PDF',manual.read_bytes(),file_name=manual.name,mime='application/pdf')
    else: st.warning('Sube el PDF original a la misma carpeta que app.py para habilitar la descarga.')
    st.write('Flujo: puntos comunes → parámetros → puntos S1 → transformación → revisión → Excel.')
    st.caption('El manual original describe la aplicación de escritorio; los controles de la versión web pueden variar.')