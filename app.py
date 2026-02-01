import streamlit as st
import streamlit.components.v1 as components
import logic
import os
import base64

# ---------------------------------------------------------
# CONFIGURACIÓN E INYECCIÓN DE ESTILOS
# ---------------------------------------------------------
st.set_page_config(
    page_title="3D Creator Studio",
    page_icon="🧊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# Cargamos Style.css
css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
if os.path.exists(css_path):
    local_css(css_path)

# Inicialización de estado
if 'current_page' not in st.session_state:
    st.session_state.current_page = "HOME" # HOME, WORKSPACE, SETTINGS, ABOUT

if 'active_project_id' not in st.session_state:
    st.session_state.active_project_id = None

# Asegurar carpetas
logic.ensure_runs_folder()

# ---------------------------------------------------------
# COMPONENTES AUXILIARES
# ---------------------------------------------------------

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def render_3d_viewer(model_path):
    """Renderiza el componente <model-viewer> con el archivo local codificado."""
    if not os.path.exists(model_path):
        st.error("Archivo de modelo no encontrado.")
        return

    b64_data = get_base64_of_bin_file(model_path)
    model_uri = f"data:application/octet-stream;base64,{b64_data}"

    html_code = f"""
    <script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/3.4.0/model-viewer.min.js"></script>
    <style>
        model-viewer {{
            width: 100%;
            height: 500px;
            background-color: #0E1117; 
            border: 1px solid #383B42;
            border-radius: 8px;
        }}
    </style>
    <model-viewer 
        src="{model_uri}" 
        alt="Modelo 3D Generado" 
        auto-rotate 
        camera-controls 
        shadow-intensity="1">
    </model-viewer>
    """
    components.html(html_code, height=520)

# ---------------------------------------------------------
# UI: SIDEBAR (COMMAND CENTER)
# ---------------------------------------------------------
def render_sidebar():
    with st.sidebar:
        # BRANDING
        if st.button("🧊 3D Creator Studio\nv2.0 • Pro Studio", use_container_width=True):
             st.session_state.current_page = "HOME"
             st.session_state.active_project_id = None
             st.rerun()

        st.markdown("---")
        
        # MENU GLOBAL
        st.caption("MENÚ PRINCIPAL")
        if st.button("🏠 Home", use_container_width=True):
            st.session_state.current_page = "HOME"
            st.rerun()
             
        if st.button("⚙️ Ajustes Globales", use_container_width=True):
            st.session_state.current_page = "SETTINGS"
            st.rerun()
            
        if st.button("ℹ️ Acerca de", use_container_width=True):
            st.session_state.current_page = "ABOUT"
            st.rerun()

        st.markdown("---")

        # GESTIÓN DE PROYECTOS
        st.caption("ESPACIO DE TRABAJO")
        
        # Crear Proyecto
        with st.expander("➕ NUEVO PROYECTO", expanded=False):
            new_name = st.text_input("Nombre de proyecto:", placeholder="Ej: Gibson Les Paul")
            if st.button("CREAR PROYECTO", use_container_width=True):
                if new_name:
                    pid = logic.create_project(new_name)
                    st.session_state.active_project_id = pid
                    st.session_state.current_page = "WORKSPACE"
                    st.toast(f"Proyecto creado: {new_name}", icon="✅")
                    st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Lista de Proyectos
        projects = logic.list_projects()
        
        for pid in projects:
            meta = logic.get_project_meta(pid)
            display_name = meta.get("display_name", pid)
            status = logic.get_project_status(pid)
            
            # Icono visual del status
            status_color = "#9CA3AF" # Default gris
            if status == "DONE": status_color = "#10B981"
            elif status == "BUSY": status_color = "#F59E0B"
            elif status == "ERROR": status_color = "#EF4444"
            
            # Simple list view with selection button
            col_a, col_b = st.columns([0.1, 0.9])
            with col_a:
                 st.markdown(f'<div style="background-color:{status_color}; width:8px; height:8px; border-radius:50%; margin-top:10px;"></div>', unsafe_allow_html=True)
            with col_b:
                btn_type = "primary" if st.session_state.active_project_id == pid else "secondary"
                # Label limpio
                if st.button(f"{display_name}", key=f"sel_{pid}", use_container_width=True, type=btn_type):
                    st.session_state.active_project_id = pid
                    st.session_state.current_page = "WORKSPACE"
                    st.rerun()

        st.markdown("---")
        



# ---------------------------------------------------------
# UI: PIPELINE VISUALIZACIÓN
# ---------------------------------------------------------

# ---------------------------------------------------------
# UI: HERO SECTION (PORTADA)
# ---------------------------------------------------------
def render_hero():
    st.markdown("""
    <div style="text-align: center; margin-top: 2rem; margin-bottom: 3rem;">
        <h1 style="font-size: 3.5rem; margin-bottom: 0.5rem;">3D Creator Studio</h1>
        <p style="font-size: 1.2rem; color: #888;">De imágenes a modelos 3D — listo para imprimir</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background: #1E1E1E; padding: 20px; border-radius: 10px; border: 1px solid #333; height: 100%;">
            <h3 style="margin-top: 0;">1) Sube fotos</h3>
            <p style="color: #aaa; font-size: 0.9rem;">Importa tus imágenes de referencia. Soporta PNG, JPG y WebP.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div style="background: #1E1E1E; padding: 20px; border-radius: 10px; border: 1px solid #333; height: 100%;">
            <h3 style="margin-top: 0;">2) Genera 3D</h3>
            <p style="color: #aaa; font-size: 0.9rem;">Motor de IA avanzado para crear geometrías detalladas en minutos.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown("""
        <div style="background: #1E1E1E; padding: 20px; border-radius: 10px; border: 1px solid #333; height: 100%;">
            <h3 style="margin-top: 0;">3) Edita y Exporta</h3>
            <p style="color: #aaa; font-size: 0.9rem;">Ajusta con prompts y descarga en GLB, OBJ o STL.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Center button
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        if st.button("✨ Crear Nuevo Proyecto Ahora", type="primary", use_container_width=True):
             st.session_state.active_project_id = None
             # Focus sidebar logic simulated by just expanding
             st.toast("Usa el panel lateral para crear un nuevo proyecto", icon="👈")


# ---------------------------------------------------------
# UI: PIPELINE VISUALIZACIÓN
# ---------------------------------------------------------
def render_pipeline_header(status):
    # Definir pasos y su estado activo basado en el status del proyecto
    # Simple logic map
    step1_class = "active"
    step2_class = "active" if status in ['BUSY', 'DONE'] else ""
    step3_class = "active" if status == 'DONE' else ""
    
    st.markdown(f"""
    <div class="pipeline-container">
        <div class="step-item {step1_class}">
            <div class="step-icon">📂</div>
            <div>INGESTA</div>
        </div>
        <div class="step-line"></div>
        <div class="step-item {step2_class}">
            <div class="step-icon">⚡</div>
            <div>PROCESAMIENTO</div>
        </div>
        <div class="step-line"></div>
        <div class="step-item {step3_class}">
            <div class="step-icon">🧊</div>
            <div>MODELO 3D</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# UI: MAIN STAGE
# ---------------------------------------------------------
# ---------------------------------------------------------
# UI: EDITOR 3D STAGE
# ---------------------------------------------------------
def render_editor_stage(pid):
    st.markdown("### 🛠️ EDITOR 3D (PROMPT-BASED)")
    
    # 1. Pipeline Visualizer (4 Steps)
    st.markdown("""
    <div class="pipeline-container" style="margin-bottom: 2rem;">
        <div class="step-item active"><div class="step-icon">📸</div><small>Source</small></div>
        <div class="step-line"></div>
        <div class="step-item active"><div class="step-icon">🧊</div><small>3D Base</small></div>
        <div class="step-line"></div>
        <div class="step-item active"><div class="step-icon">✏️</div><small>Edit</small></div>
        <div class="step-line"></div>
        <div class="step-item"><div class="step-icon">💾</div><small>Export</small></div>
    </div>
    """, unsafe_allow_html=True)

    # 2. Check for Base Model
    model_path = logic.get_output_model_path(pid)
    
    col_viewer, col_editor = st.columns([1.2, 1])

    with col_viewer:
        st.caption("VISOR DE MODELO")
        if model_path:
            render_3d_viewer(model_path)
            size_mb = os.path.getsize(model_path) / (1024 * 1024)
            st.info(f"Modelo cargado: {os.path.basename(model_path)} ({size_mb:.2f} MB)")
        else:
            st.markdown("""
            <div style="border: 2px dashed #444; height: 400px; display: flex; flex-direction:column; align-items: center; justify-content: center; border-radius: 8px; background: #1a1c24;">
                <h3 style="color: #666;">⛔ NO HAY MODELO BASE</h3>
                <p style="color: #888;">Genera un modelo 3D primero en la pestaña "Generación".</p>
            </div>
            """, unsafe_allow_html=True)

    with col_editor:
        st.caption("EDITOR DE PROMPTS (MOCK)")
        
        # Edit Form
        edit_prompt = st.text_area("Describe tus cambios:", placeholder="Ej: Haz la textura más oscura y desgastada, añade grietas...", height=150)
        
        if st.button("✨ APLICAR EDICIÓN (MOCK)", type="primary", use_container_width=True, disabled=(not model_path)):
            if edit_prompt:
                logic.append_edit_prompt(pid, edit_prompt)
                st.toast("Edición aplicada (Mock)", icon="🎨")
                st.rerun()
            else:
                st.warning("Escribe un prompt primero.")

        st.markdown("---")
        
        # History
        st.caption("HISTORIAL DE CAMBIOS")
        history = logic.read_edit_history(pid)
        
        if history:
            if st.button("🗑️ Reset Historial", type="secondary", use_container_width=True):
                logic.clear_edit_history(pid)
                st.rerun()
                
            for entry in history[:5]: # Mostrar max 5
                with st.expander(f"{entry['timestamp'][11:16]} - {entry['status']}", expanded=True):
                    st.write(entry['prompt'])
        else:
            st.caption("Sin cambios aplicados.")

# ---------------------------------------------------------
# UI: MAIN STAGE
# ---------------------------------------------------------
def render_settings_tab():
    st.markdown("### ⚙️ AJUSTES Y PREFERENCIAS")
    
    # 1. API Keys
    st.subheader("🔑 API Keys")
    st.caption("Configura tus llaves de acceso para los servicios de generación.")
    
    with st.container(border=True):
        c1, c2 = st.columns([3, 1])
        with c1:
            t_key = st.text_input("Tripo API Key", type="password", key="tripo_input", placeholder="sk-...")
        with c2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Guardar", use_container_width=True):
                if t_key:
                    st.session_state["tripo_api_key"] = t_key
                    st.toast("Key guardada en sesión", icon="✅")
            
            if "tripo_api_key" in st.session_state:
                st.success("API Key activa en sesión ✅")
                if st.button("Borrar Key"):
                    del st.session_state["tripo_api_key"]
                    st.rerun()
            else:
                st.info("No se ha configurado ninguna API Key en esta sesión.")
    
    st.markdown("### 💳 Créditos Tripo")
    if "tripo_api_key" in st.session_state:
        balance, err = logic.tripo_get_balance_safe(st.session_state)
        if err:
            st.warning(err)
        else:
            st.success("Cuenta conectada ✅")
            st.json(balance)
    else:
        st.info("Pega tu API Key para ver créditos.")

    st.markdown("---")

    # 2. Preferencias (Mock)
    st.subheader("🎛️ Preferencias de Generación")
    
    c_qual, c_fmt = st.columns(2)
    with c_qual:
        st.selectbox("Calidad de Textura", ["Draft (Rápido)", "Balanced", "High Fidelity (Lento)"], index=1)
    with c_fmt:
        st.selectbox("Formato Principal", ["GLB (Recomendado)", "OBJ", "FBX"], index=0)
        
    st.info("Estas preferencias se aplicarán a todas las nuevas tareas de generación.")
        
def render_about_tab():
    st.markdown("""
    ### ℹ️ ACERCA DE
    **3D Creator Studio** v2.0
    
    Esta plataforma permite a creadores y diseñadores transformar imágenes 2D en activos 3D listos para producción utilizando inteligencia artificial generativa de vanguardia.
    
    **Características:**
    - Ingesta de múltiples imágenes de referencia.
    - Generación de geometría y textura PBR.
    - Edición asistida por prompts.
    - Exportación a formatos estándar (GLB, OBJ, STL).
    
    **Stack:**
    - Python + Streamlit
    - IA: Tripo (API)
    
    Hecho por Alvaro.
    """)

# ---------------------------------------------------------
# UI: WORKSPACE STAGE
# ---------------------------------------------------------
def render_workspace():
    pid = st.session_state.active_project_id
    
    if not pid:
        st.session_state.current_page = "HOME"
        st.rerun()
        return

    meta = logic.get_project_meta(pid)
    display_name = meta.get("display_name", pid)

    # Header del Proyecto
    c1, c2 = st.columns([3, 1])
    with c1:
        st.title(f"{display_name}")
        st.caption(f"ID: {pid}")
    
    with c2:
        # Mini dashboard actions
        with st.popover("⚙️ Gestión"):
            st.markdown(f"**Proyecto**: {display_name}")
            # Duplicated logic but acceptable context
            if st.checkbox("Confirmo borrado permanente", key="del_confirm_ws"):
                 if st.button("🗑️ Borrar este proyecto", type="primary", key="btn_del_ws"):
                     if logic.delete_project(pid):
                         st.session_state.active_project_id = None
                         st.session_state.current_page = "HOME"
                         st.toast("Proyecto borrado correctamente")
                         st.rerun()
    
    # NAVIGATION TABS
    tabs = st.tabs(["📂 INGESTA", "⚡ GENERACIÓN", "🎨 EDITOR & EXPORT"])
    
    tab_ingest, tab_gen, tab_edit = tabs

    # --- TAB 1: INGESTA ---
    with tab_ingest:
        st.markdown("### 1. ASSETS DE REFERENCIA")
        col_input, col_grid = st.columns([1, 2])
        
        with col_input:
            st.caption("SUBIR IMÁGENES")
            uploaded = st.file_uploader("", type=['jpg','png','webp'], accept_multiple_files=True, label_visibility="collapsed")
            if uploaded:
                if st.button("GUARDAR EN BBDD", use_container_width=True):
                    n = logic.save_images(pid, uploaded)
                    st.toast(f"{n} imágenes añadidas", icon="💾")
                    st.rerun()
        
        with col_grid:
            images = logic.get_project_images(pid)
            if images:
                # Grid 4 columnas
                cols = st.columns(4)
                primary_img = logic.get_primary_image(pid) or (os.path.basename(images[0]) if images else None)
                
                for i, img_path in enumerate(images):
                    fname = os.path.basename(img_path)
                    with cols[i % 4]:
                        is_primary = (fname == primary_img)
                        # border_style = "2px solid #00D4FF" if is_primary else "1px solid #383B42"
                        
                        st.image(img_path, use_container_width=True)
                        
                        c_a, c_b = st.columns(2)
                        with c_a:
                            if st.button("★", key=f"star_{fname}", help="Definir como Principal", use_container_width=True):
                                logic.set_primary_image(pid, fname)
                                st.rerun()
                        with c_b:
                            if st.button("🗑️", key=f"del_{fname}", help="Borrar Imagen", use_container_width=True):
                                logic.delete_project_image(pid, fname)
                                st.rerun()
            else:
                st.info("No hay imágenes. Sube referencias para empezar.")

    # --- TAB 2: GENERACION ---
    with tab_gen:
        status = logic.get_project_status(pid)
        render_pipeline_header(status)
        
        st.markdown("---")
        col_engine, col_result = st.columns([1, 1])

        with col_engine:
            st.markdown("### 2. MOTOR DE GENERACIÓN")
            st.caption("CONTROLES DEL PIPELINE")
            
            # Muestra estado actual
            task_info = logic.get_task_json(pid)
            current_status = task_info.get("status", "IDLE") if task_info else "IDLE"
            
            st.markdown(f"**STATUS:** `{current_status}`")
            
            if current_status in ["IDLE", "FAILED", "UNKNOWN"]:
                if st.button("🚀 INICIAR SECUENCIA DE GENERACIÓN", use_container_width=True):
                    try:
                        tid = logic.create_meshy_task(pid)
                        st.toast(f"Tarea iniciada: {tid}", icon="🚀")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error de inicialización: {e}")
            
            elif current_status in ["PENDING", "IN_PROGRESS"]:
                st.warning("Procesando en la nube...")
                if st.button("🔄 SINCRONIZAR ESTADO", use_container_width=True):
                    new_info = logic.get_meshy_task_status(pid)
                    if new_info['status'] != current_status:
                         st.toast("Estado actualizado", icon="📡")
                         st.rerun()
    
            elif current_status == "SUCCEEDED":
                 st.success("GENERACIÓN COMPLETADA EXITO")
                 if st.button("REINICIAR PROCESO (Coste Créditos)", type="secondary"):
                     pass
        
        with col_result:
            st.markdown("### 3. VISOR PRELIMINAR")
            
            if current_status == "SUCCEEDED":
                local_glb = os.path.join("runs", pid, "output", "model.glb")
                
                if not os.path.exists(local_glb):
                    if st.button("📥 DESCARGAR MODELO DE LA NUBE"):
                        path = logic.download_meshy_result(pid)
                        if path:
                            st.rerun()
                        else:
                            st.error("Fallo en descarga")
                
                if os.path.exists(local_glb):
                    render_3d_viewer(local_glb)
                    with open(local_glb, "rb") as f:
                        st.download_button("EXPORTAR .GLB", f, file_name=f"{pid}.glb", mime="model/gltf-binary", use_container_width=True)
            else:
                st.markdown("""
                <div style="border: 1px dashed #383B42; height: 300px; display: flex; align-items: center; justify-content: center; border-radius: 8px;">
                    <span style="color: #555;">ESPERANDO OUTPUT 3D...</span>
                </div>
                """, unsafe_allow_html=True)

    # --- TAB 3: EDITOR 3D (Refined) ---
    with tab_edit:
        st.markdown("### 🛠️ EDITOR 3D & EXPORTACIÓN")
        model_path = logic.get_output_model_path(pid)
        
        c_view, c_tools = st.columns([1.5, 1])
        
        with c_view:
            if model_path:
                render_3d_viewer(model_path)
            else:
                st.image("https://placehold.co/600x400/1a1c24/888888?text=No+Model+Generated", caption="Genera el modelo primero", use_container_width=True)

        with c_tools:
            st.subheader("Edición por IA")
            p = st.text_area("Instrucciones de edición:", height=100, placeholder="Ej: Haz la textura más de madera vieja...")
            
            # Editor extra assets
            extra_files = st.file_uploader("Subir imágenes extra para edición", type=['png','jpg','webp'], accept_multiple_files=True, key="edit_upload")
            
            if st.button("Aplicar Cambios (Mock)", use_container_width=True):
                 if p:
                     # Save extra images if any
                     extra_names = logic.save_edit_images(pid, extra_files)
                     logic.append_edit_prompt(pid, p, extra_images=extra_names)
                     st.toast("Cambio aplicado (Simulado)", icon="🎨")
            
            st.markdown("### 📦 Exportar")
            if model_path:
                 with open(model_path, "rb") as f:
                     st.download_button("💾 Descargar .GLB", data=f, file_name=f"{pid}.glb", mime="model/gltf-binary", use_container_width=True)
            else:
                 st.button("💾 Descargar .GLB", disabled=True, use_container_width=True, help="Genera un modelo primero")
            
            st.button("💾 Descargar .OBJ", disabled=True, use_container_width=True, help="Próximamente")
            st.button("💾 Descargar .STL (Conversión local - Próximamente)", disabled=True, use_container_width=True)

def render_main_stage():
    # ROUTER PRINCIPAL
    page = st.session_state.current_page
    
    if page == "HOME":
        render_hero()
    elif page == "SETTINGS":
        render_settings_tab()
    elif page == "ABOUT":
        render_about_tab()
    elif page == "WORKSPACE":
        render_workspace()
    else:
        render_hero()

# ---------------------------------------------------------
# MAIN ENTRY
# ---------------------------------------------------------
render_sidebar()
render_main_stage()
