# logic.py
# ---------------------------------------------------------
# ESTE ARCHIVO ES EL "CEREBRO" O LA "LÓGICA"
# ---------------------------------------------------------
# Aquí escribiremos funciones de Python puro.
# Este archivo NO sabe nada sobre colores, botones o páginas web.
# Solo recibe datos, calcula algo y devuelve una respuesta.

import os
import shutil
import shutil
import json
import requests
import base64
import mimetypes
import time
from datetime import datetime
from PIL import Image, ImageOps

# Destino de Guardado
RUNS_DIR = "runs"

def ensure_runs_folder():
    """Asegura que la carpeta runs/ exista."""
    if not os.path.exists(RUNS_DIR):
        os.makedirs(RUNS_DIR)

def create_project(name_prefix):
    """
    Crea una nueva carpeta de proyecto dentro de runs/.
    Formato: YYYYMMDD_HHMMSS_name_prefix
    Retorna el ID del proyecto (nombre de la carpeta).
    """
    ensure_runs_folder()
    
    # Limpiamos el nombre de caracteres raros simples
    safe_name = "".join([c for c in name_prefix if c.isalnum() or c in (' ', '_', '-')]).strip()
    safe_name = safe_name.replace(" ", "_")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_id = f"{timestamp}_{safe_name}"
    
    # Metadata Inicial
    meta = {
        "display_name": name_prefix,
        "created_at": datetime.now().isoformat()
    }
    
    # Rutas completas
    project_path = os.path.join(RUNS_DIR, project_id)
    images_path = os.path.join(project_path, "images")
    output_path = os.path.join(project_path, "output")
    
    # Creamos carpetas
    os.makedirs(images_path, exist_ok=True)
    os.makedirs(output_path, exist_ok=True)
    
    # Guardar metadata
    set_project_meta(project_id, meta)
    
    return project_id

def get_project_meta_path(project_id):
    return os.path.join(RUNS_DIR, project_id, "project.json")

def set_project_meta(project_id, meta):
    """Guarda metadatos del proyecto (nombre visible, fecha, etc)."""
    with open(get_project_meta_path(project_id), "w") as f:
        json.dump(meta, f, indent=4)

def get_project_meta(project_id):
    """Recupera metadatos. Si no existe project.json, infiere del ID."""
    path = get_project_meta_path(project_id)
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except:
            pass
            
    # Fallback si no hay metadata (proyectos viejos)
    parts = project_id.split('_', 2)
    display_name = parts[-1] if len(parts) > 2 else project_id
    return {
        "display_name": display_name,
        "created_at": ""
    }

def list_projects():
    """
    Devuelve una lista de los proyectos existentes (nombres de carpetas en runs/).
    Ordenados del más reciente al más antiguo.    
    """
    ensure_runs_folder()
    projects = [p for p in os.listdir(RUNS_DIR) if os.path.isdir(os.path.join(RUNS_DIR, p))]
    # Orden inverso (más nuevo primero)
    projects.sort(reverse=True)
    projects.sort(reverse=True)
    return projects

def delete_project(project_id):
    """
    Elimina permanentemente la carpeta del proyecto.
    """
    project_path = os.path.join(RUNS_DIR, project_id)
    if os.path.exists(project_path) and os.path.isdir(project_path):
        try:
            shutil.rmtree(project_path)
            return True
        except Exception as e:
            print(f"Error borrando proyecto {project_id}: {e}")
            return False
    return False

def save_images(project_id, uploaded_files):
    """
    Guarda las imágenes subidas en la carpeta images/ del proyecto.
    uploaded_files es una lista de objetos UploadedFile de Streamlit.
    """
    if not uploaded_files:
        return 0
        
    images_dir = os.path.join(RUNS_DIR, project_id, "images")
    
    count = 0
    for uploaded_file in uploaded_files:
        # Creamos la ruta completa archivo
        file_path = os.path.join(images_dir, uploaded_file.name)
        
        # Escribimos los bytes
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        count += 1
        
    return count

def get_project_images(project_id):
    """
    Devuelve una lista de rutas de imágenes guardadas en el proyecto.
    """
    images_dir = os.path.join(RUNS_DIR, project_id, "images")
    if not os.path.exists(images_dir):
        return []
        
    # Extensiones permitidas simple
    valid_exts = ('.png', '.jpg', '.jpeg', '.webp')
    
    images = []
    for f in os.listdir(images_dir):
        if f.lower().endswith(valid_exts):
            images.append(os.path.join(images_dir, f))
            
    return sorted(images)

def get_meshy_api_key():
    """Recupera la API Key de las variables de entorno."""
    api_key = os.getenv("MESHY_API_KEY")
    if not api_key:
        raise ValueError("Error: La variable de entorno MESHY_API_KEY no está definida.")
    return api_key

    
def create_meshy_task(project_id):
    api_key = get_meshy_api_key()
    images = get_project_images(project_id)

    if not images:
        raise ValueError("No hay imágenes en el proyecto para generar 3D.")

    first_image_path = images[0]

    # Endpoint oficial
    url = "https://api.meshy.ai/openapi/v1/image-to-3d"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    # Convertir imagen local -> Data URI base64
    mime_type, _ = mimetypes.guess_type(first_image_path)
    if mime_type is None:
        mime_type = "image/png"

    with open(first_image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")

    image_data_uri = f"data:{mime_type};base64,{b64}"

    payload = {
        "image_url": image_data_uri,
        "enable_pbr": True,
        "should_remesh": True,
        "should_texture": True,
        "save_pre_remeshed_model": True,
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=120)

        if response.status_code != 200:
            raise ValueError(f"Error Meshy API ({response.status_code}): {response.text}")

        result_json = response.json()
        task_id = result_json.get("result")

        if not task_id:
            raise ValueError(f"Respuesta sin task_id: {result_json}")

        task_info = {
            "task_id": task_id,
            "status": "PENDING",
            "created_at": datetime.now().isoformat(),
            "mode": "image-to-3d",
            "source_image": os.path.basename(first_image_path),
        }

        save_task_json(project_id, task_info)
        return task_id

    except requests.exceptions.RequestException as e:
        raise ValueError(f"Error de conexión con Meshy: {e}")

def save_task_json(project_id, task_info):
    """Guarda la información de la tarea en un JSON en output/."""
    output_dir = os.path.join(RUNS_DIR, project_id, "output")
    task_file = os.path.join(output_dir, "task.json")
    with open(task_file, "w") as f:
        json.dump(task_info, f, indent=4)

def get_task_json(project_id):
    """Lee el JSON de la tarea si existe."""
    output_dir = os.path.join(RUNS_DIR, project_id, "output")
    task_file = os.path.join(output_dir, "task.json")
    if os.path.exists(task_file):
        with open(task_file, "r") as f:
            return json.load(f)
    return None

def get_meshy_task_status(project_id):
    """Consulta el estado de la tarea en Meshy y actualiza el JSON."""
    task_info = get_task_json(project_id)
    if not task_info:
        return None
    
    task_id = task_info.get("task_id")
    if not task_id:
        return task_info # Sin ID no podemos consultar
        
    api_key = get_meshy_api_key()
    headers = {
        "Authorization": f"Bearer {api_key}"
    }
    
    # Endpoint de consulta (Polling)
    # Usualmente GET https://api.meshy.ai/v1/image-to-3d/{task_id}
    url = f"https://api.meshy.ai/openapi/v1/image-to-3d/{task_id}"

    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        # Actualizamos nuestro JSON local con la data de la API
        if "status" in data:
            task_info["status"] = data["status"]
        if "model_urls" in data:
            task_info["model_urls"] = data["model_urls"]
            
        save_task_json(project_id, task_info)
        return task_info
        
    except Exception as e:
        print(f"Error checking status: {e}")
        return task_info

def download_meshy_result(project_id):
    """Descarga el modelo 3D (glb) si está listo."""
    task_info = get_task_json(project_id)
    if not task_info or task_info.get("status") != "SUCCEEDED":
        return None
        
    model_urls = task_info.get("model_urls", {})
    glb_url = model_urls.get("glb")
    
    if not glb_url:
        return None
        
    # Descargamos
    try:
        r = requests.get(glb_url)
        r.raise_for_status()
        
        output_dir = os.path.join(RUNS_DIR, project_id, "output")
        local_filename = os.path.join(output_dir, "model.glb")
        
        with open(local_filename, "wb") as f:
            f.write(r.content)
            
        return local_filename
    except Exception as e:
        print(f"Error descargando modelo: {e}")
        return None

def obtener_mensaje_bienvenida(nombre):
    """
    Esta función es lógica pura (mantenida de la versión anterior).
    """
    if not nombre:
        return "Hola, extraño. ¡Bienvenido al mundo de la IA!"
    return f"Hola, {nombre}. ¡Vamos a crear algo increíble!"

def delete_project_image(project_id, filename):
    """Borra una imagen del proyecto y actualiza primary si es necesario."""
    image_path = os.path.join(RUNS_DIR, project_id, "images", filename)
    if os.path.exists(image_path):
        try:
            os.remove(image_path)
            
            # Check if it was primary
            primary = get_primary_image(project_id)
            if primary == filename:
                # Reset primary
                set_primary_image(project_id, None)
                # Try to set another one as primary if exists
                images = get_project_images(project_id)
                if images:
                    new_primary = os.path.basename(images[0])
                    set_primary_image(project_id, new_primary)
            
            return True
        except Exception as e:
            print(f"Error deleting image: {e}")
            return False
    return False

def set_primary_image(project_id, filename):
    """Establece la imagen principal guardando un JSON."""
    output_dir = os.path.join(RUNS_DIR, project_id, "output")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    data = {"primary_image": filename}
    json_path = os.path.join(output_dir, "primary_image.json")
    
    with open(json_path, "w") as f:
        json.dump(data, f, indent=4)
        
def get_primary_image(project_id):
    """Devuelve el nombre de archivo de la imagen principal o None."""
    json_path = os.path.join(RUNS_DIR, project_id, "output", "primary_image.json")
    if os.path.exists(json_path):
        try:
            with open(json_path, "r") as f:
                data = json.load(f)
                return data.get("primary_image")
        except:
            return None

def process_primary_image(project_id):
    """
    Toma la imagen principal, la convierte a blanco y negro
    y la guarda en output/processed.png.
    Retorna la ruta del archivo procesado o None si falla.
    """
    primary_name = get_primary_image(project_id)
    if not primary_name:
        return None
        
    # Rutas
    input_path = os.path.join(RUNS_DIR, project_id, "images", primary_name)
    output_dir = os.path.join(RUNS_DIR, project_id, "output")
    output_path = os.path.join(output_dir, "processed.png")
    
    if not os.path.exists(input_path):
        return None
        
    try:
        with Image.open(input_path) as img:
            # Convertir a escala de grises
            gray_img = ImageOps.grayscale(img)
            gray_img.save(output_path)
        return output_path
    except Exception as e:
        print(f"Error procesando imagen: {e}")
        return None
    return None


def get_project_status(project_id):
    """
    Determina el estado simple del proyecto para la UI:
    Returns: 'READY', 'BUSY', 'DONE', 'ERROR'
    """
    task_info = get_task_json(project_id)
    if not task_info:
        return 'READY'
    
    status = task_info.get("status", "").upper()
    
    if status in ["PENDING", "IN_PROGRESS"]:
        return 'BUSY'
    elif status == "SUCCEEDED":
        return 'DONE'
    elif status == "FAILED":
        return 'ERROR'
    
    return 'READY'

def get_output_model_path(project_id):
    """
    Devuelve la ruta absoluta al modelo generado (glb, obj, stl) si existe.
    Prioridad: glb > obj > stl. Retorna None si no hay.
    """
    output_dir = os.path.join(RUNS_DIR, project_id, "output")
    if not os.path.exists(output_dir):
        return None
        
    for ext in [".glb", ".obj", ".stl"]:
        candidate = os.path.join(output_dir, f"model{ext}")
        if os.path.exists(candidate):
            return candidate
    return None

def get_edit_history_path(project_id):
    return os.path.join(RUNS_DIR, project_id, "output", "edit_history.json")

def read_edit_history(project_id):
    """Devuelve la lista de ediciones (prompts) desde edit_history.json."""
    path = get_edit_history_path(project_id)
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def append_edit_prompt(project_id, prompt_text, extra_images=None):
    """Agrega un nuevo prompt al historial con timestamp y assets extra opcionales."""
    history = read_edit_history(project_id)
    
    new_entry = {
        "timestamp": datetime.now().isoformat(),
        "prompt": prompt_text,
        "status": "MOCK_APPLIED",
        "extra_images": extra_images or []
    }
    
    history.insert(0, new_entry) # El más reciente primero
    
    # Guardar
    path = get_edit_history_path(project_id)
    output_dir = os.path.dirname(path)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    with open(path, "w") as f:
        json.dump(history, f, indent=4)
        
    return new_entry

def save_edit_images(project_id, uploaded_files):
    """Guarda imágenes extra para edición en runs/<pid>/edits/images/"""
    if not uploaded_files:
        return []
        
    edits_dir = os.path.join(RUNS_DIR, project_id, "edits", "images")
    if not os.path.exists(edits_dir):
        os.makedirs(edits_dir)
        
    saved_names = []
    for uploaded_file in uploaded_files:
        file_path = os.path.join(edits_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        saved_names.append(uploaded_file.name)
        
    return saved_names

def clear_edit_history(project_id):
    path = get_edit_history_path(project_id)
    if os.path.exists(path):
        os.remove(path)

def get_tripo_api_key_from_session(session_state):
    """
    Devuelve la key desde la sesión de Streamlit.
    No guarda nada en disco.
    """
    key = session_state.get("tripo_api_key", "").strip()
    if not key:
        return None
    return key
def tripo_get_balance_safe(session_state):
    api_key = get_tripo_api_key_from_session(session_state)
    if not api_key:
        return None, "No hay API key. Pégala en Ajustes → Tripo API Key."

    # Placeholder: el miércoles lo conectamos al endpoint real
    # De momento devolvemos un mock para que la UI quede preparada.
    return {"credits": "—", "status": "connected (mock)"}, None

