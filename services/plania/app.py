# =================================================================================
# PROYECTO: PlanIA (Bob Agent API)
# ARCHIVO: app.py
# COPYRIGHT: © 2026 Fondo Thoth AC.
# LICENCIA: MIT
# DESCRIPCIÓN: API server Flask para interactuar con el Agente Bob desde el frontend.
# =================================================================================

import os
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

# Importar Agente Bob
from modules.bob_agent import BobAgent
from modules.ocr_mapper import OCRMapper
from modules.audit_logger import AuditLogger

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PlanIA-API")

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
CORS(app)  # Permitir peticiones desde el frontend

# ==============================================================================
# RUTAS API
# ==============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok", "service": "PlanIA Python Agent API"})

@app.route('/api/agent/analyze', methods=['POST'])
def run_analysis():
    """
    Ejecuta el análisis y generación de sugerencias del Agente Bob.
    Requiere un project_id o el objeto proyecto completo en el body.
    """
    try:
        data = request.json
        project_id = data.get('project_id')
        
        # Opcionalmente recibir datos del proyecto directamente (útil para previews sin guardar)
        project_data = data.get('project_data')
        
        logger.info(f"🤖 Solicitud de análisis para proyecto {project_id}")
        
        # Inicializar agente
        # Nota: Si se pasa project_data, el agente debería poder usarlo en memoria
        # Por ahora asumimos carga desde BD o archivo para simplificar
        bob = BobAgent(project_id)
        
        # Si se enviaron datos frescos, sobreescribir los cargados
        if project_data:
            bob.project = project_data
            
        # Ejecutar flujo completo del agente
        # 1. Cargar/Crear contexto MD
        bob.load_or_create_context()
        
        # 2. Análisis
        completeness = bob.analyze_completeness()
        complexity = bob.determine_complexity()
        industry = bob.determine_industry()
        
        # 3. Generar sugerencias (Web + Reglas + LLM)
        suggestions = bob.complete_all()
        
        # 4. Guardar estado (Complejidad, Contexto, Timestamp)
        bob.save_agent_state()
        
        response = {
            "success": True,
            "project_id": project_id,
            "analysis": {
                "complexity": complexity,
                "industry": industry,
                "completeness": completeness
            },
            "suggestions": suggestions,
            "context_md": bob.context_md
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error en endpoint /api/agent/analyze: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/agent/context', methods=['GET'])
def get_context():
    """
    Obtiene el contexto Markdown actual del proyecto.
    """
    try:
        project_id = request.args.get('project_id')
        if not project_id:
            return jsonify({"error": "project_id required"}), 400
            
        bob = BobAgent(project_id)
        context = bob.load_or_create_context()
        
        return jsonify({"success": True, "context": context})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/project/save', methods=['POST'])
def save_project_data():
    """
    Guarda datos genéricos del proyecto (unificación de arquitectura).
    """
    try:
        data = request.json
        project_id = data.get('id_proyecto') or data.get('project_id')
        
        if not project_id:
            return jsonify({"success": False, "error": "id_proyecto is required"}), 400
            
        # Eliminar metadatos de la petición para quedarnos solo con los campos
        fields_to_save = {k: v for k, v in data.items() if k not in ['id_proyecto', 'project_id', 'action']}
        
        bob = BobAgent(project_id)
        # Cargar proyecto primero para asegurar que tenemos el estado actual
        bob.load_project()
        
        success = bob.update_project_fields(fields_to_save)
        
        return jsonify({"success": success})
        
    except Exception as e:
        logger.error(f"Error saving project data: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/agent/projects/<int:project_id>', methods=['GET'])
def get_project_api(project_id):
    """
    Obtiene todos los datos de un proyecto.
    """
    try:
        project_id = request.args.get('id_proyecto') or request.args.get('project_id')
        if not project_id:
            return jsonify({"success": False, "error": "id_proyecto is required"}), 400
            
        bob = BobAgent(project_id)
        project = bob.load_project()
        
        return jsonify(project)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/agent/projects/list', methods=['POST'])
def list_projects_api():
    """
    Lista los proyectos de un usuario (unificación de arquitectura).
    """
    try:
        data = request.json
        uuid = data.get('uuid_usuario')
        role = data.get('role', 'emprendedor')
        
        if not uuid:
            return jsonify({"success": False, "error": "uuid_usuario is required"}), 400
            
        projects = BobAgent.list_projects(uuid, role)
        
        return jsonify({"projects": projects, "count": len(projects)})
        
    except Exception as e:
        logger.error(f"Error listing projects: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/agent/ocr-map', methods=['POST'])
def map_ocr_text():
    """
    Recibe texto crudo (OCR) y devuelve campos estructurados.
    """
    try:
        data = request.json
        raw_text = data.get('text', '')
        
        if not raw_text:
            return jsonify({"error": "No text provided"}), 400
            
        mapper = OCRMapper()
        mapped_data = mapper.map_text_to_fields(raw_text)
        
        return jsonify({
            "success": True, 
            "mapped_data": mapped_data,
            "field_count": len(mapped_data)
        })
        
    except Exception as e:
        logger.error(f"Error mapping OCR: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/agent/ocr-upload', methods=['POST'])
def upload_ocr_file():
    """
    Recibe un archivo (imagen), ejecuta OCR y devuelve campos mapeados.
    """
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "No file part"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "error": "No selected file"}), 400
            
        # Guardar temporalmente
        filename = secure_filename(file.filename)
        # Asegurar directorio /tmp existe (en docker suele existir pero por si acaso)
        temp_dir = '/tmp'
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
            
        filepath = os.path.join(temp_dir, filename)
        file.save(filepath)
        logger.info(f"📄 Archivo recibido para OCR: {filepath}")
        
        # Procesar
        mapper = OCRMapper()
        raw_text = mapper.extract_text_from_image(filepath)
        
        # Eliminar archivo temp
        try:
            os.remove(filepath)
        except: pass
        
        if not raw_text:
            return jsonify({"success": False, "error": "No text could be extracted (OCR failed)"})
            
        # Mapear
        mapped_data = mapper.map_text_to_fields(raw_text)
        
        return jsonify({
            "success": True,
            "text": raw_text,
            "mapped_data": mapped_data,
            "field_count": len(mapped_data)
        })

    except Exception as e:
        logger.error(f"Error en OCR Upload: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/agent/audit/logs', methods=['GET'])
def get_audit_logs():
    """
    Obtiene los logs de auditoría (para panel admin).
    """
    try:
        limit = int(request.args.get('limit', 100))
        audit = AuditLogger()
        logs = audit.get_logs(limit=limit)
        
        # Reverse to show newest first
        logs.reverse()
        
        return jsonify({"success": True, "logs": logs})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ==============================================================================
# FINANCIAL SENTIMENT ANALYSIS (FinBERT)
# ==============================================================================

# Lazy-load FinBERT to avoid memory usage when not needed
_finbert_pipeline = None

def get_finbert():
    global _finbert_pipeline
    if _finbert_pipeline is None:
        try:
            from transformers import pipeline
            logger.info("📊 Cargando modelo FinBERT para análisis financiero...")
            _finbert_pipeline = pipeline(
                "sentiment-analysis",
                model="ProsusAI/finbert",
                tokenizer="ProsusAI/finbert"
            )
            logger.info("✅ FinBERT cargado exitosamente")
        except Exception as e:
            logger.error(f"❌ Error cargando FinBERT: {e}")
            return None
    return _finbert_pipeline

@app.route('/api/agent/analyze/<int:project_id>', methods=['POST'])
def analyze_project_api(project_id):
    """
    Analiza el sentimiento financiero de textos usando FinBERT.
    Body: { "texts": ["texto1", "texto2", ...] }
    Returns: { "results": [{"text": "...", "label": "positive|negative|neutral", "score": 0.95}] }
    """
    try:
        data = request.json
        texts = data.get('texts', [])

        if not texts:
            return jsonify({"success": False, "error": "No texts provided"}), 400

        finbert = get_finbert()
        if finbert is None:
            return jsonify({"success": False, "error": "FinBERT model not available"}), 503

        results = []
        for text in texts[:20]:  # Limit to 20 texts per request
            prediction = finbert(text[:512])  # FinBERT max 512 tokens
            results.append({
                "text": text[:100] + "..." if len(text) > 100 else text,
                "label": prediction[0]['label'],
                "score": round(prediction[0]['score'], 4)
            })

        return jsonify({"success": True, "results": results})

    except Exception as e:
        logger.error(f"Error en análisis de sentimiento: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# ==============================================================================
# DOCUMENT TEXT EXTRACTION (PDF, DOCX, XLSX)
# ==============================================================================

@app.route('/api/extract-document', methods=['POST'])
def extract_document():
    """
    Extrae texto de archivos PDF, DOCX o XLSX.
    Recibe un archivo multipart.
    Returns: { "text": "contenido extraído", "pages": N, "type": "pdf|docx|xlsx" }
    """
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "No file uploaded"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "error": "Empty filename"}), 400

        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
        temp_dir = '/tmp'
        os.makedirs(temp_dir, exist_ok=True)
        filepath = os.path.join(temp_dir, filename)
        file.save(filepath)

        extracted_text = ""
        page_count = 0
        doc_type = ext

        try:
            if ext == 'pdf':
                import fitz  # pymupdf
                doc = fitz.open(filepath)
                page_count = len(doc)
                for page in doc:
                    extracted_text += page.get_text() + "\n\n"
                doc.close()

            elif ext in ('docx', 'doc'):
                from docx import Document
                doc = Document(filepath)
                page_count = 1
                for para in doc.paragraphs:
                    extracted_text += para.text + "\n"
                for table in doc.tables:
                    for row in table.rows:
                        row_text = " | ".join(cell.text for cell in row.cells)
                        extracted_text += row_text + "\n"

            elif ext in ('xlsx', 'xls'):
                import openpyxl
                wb = openpyxl.load_workbook(filepath, data_only=True)
                page_count = len(wb.sheetnames)
                for sheet_name in wb.sheetnames:
                    ws = wb[sheet_name]
                    extracted_text += f"--- Hoja: {sheet_name} ---\n"
                    for row in ws.iter_rows(values_only=True):
                        row_text = " | ".join(str(c) if c is not None else "" for c in row)
                        extracted_text += row_text + "\n"
                    extracted_text += "\n"

            else:
                os.remove(filepath)
                return jsonify({
                    "success": False,
                    "error": f"Tipo de archivo no soportado: .{ext}. Use PDF, DOCX o XLSX."
                }), 400

        finally:
            try:
                os.remove(filepath)
            except:
                pass

        return jsonify({
            "success": True,
            "text": extracted_text.strip(),
            "pages": page_count,
            "type": doc_type,
            "char_count": len(extracted_text.strip())
        })

    except Exception as e:
        logger.error(f"Error extrayendo documento: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# ==============================================================================
# ENTRY POINT
# ==============================================================================

if __name__ == '__main__':
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("DEBUG", "False").lower() == "true"
    
    logger.info(f"🚀 Iniciando PlanIA Agent API en puerto {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
