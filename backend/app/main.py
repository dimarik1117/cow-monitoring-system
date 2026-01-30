from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import shutil
from pathlib import Path
import uuid
from datetime import datetime
import cv2
# from time import time

from .detector import CowDetector
from .database import HistoryManager
from .pdf_generator import PDFReportGenerator

app = FastAPI(title="Система мониторинга коров", version="1.0.0")

FRONTEND_DIR = Path(__file__).parent.parent.parent / "frontend"
TEMPLATES_DIR = FRONTEND_DIR / "templates"
STATIC_DIR = FRONTEND_DIR / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

BASE_DIR = Path(__file__).parent.parent

uploads_dir = BASE_DIR / "uploads"
results_dir = BASE_DIR / "results"
reports_dir = BASE_DIR / "reports"

uploads_dir.mkdir(exist_ok=True)
results_dir.mkdir(exist_ok=True)
reports_dir.mkdir(exist_ok=True)

detector = CowDetector(model_path=str(BASE_DIR / "yolov8n.pt"))
history_manager = HistoryManager(history_file=str(BASE_DIR / "history.json"))
pdf_generator = PDFReportGenerator(output_dir=str(reports_dir))

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    history = history_manager.get_all_history()
    stats = history_manager.get_statistics()
    
    return templates.TemplateResponse(
        "index.html", 
        {
            "request": request,
            # "cache_bust": int(time()),
            "history": history[-10:] if history else [],
            "stats": stats
        }
    )

@app.post("/api/detect")
async def detect_cows(
    file: UploadFile = File(...),
    confidence: float = Form(0.25)
):
    allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Неподдерживаемый тип файла")
    
    unique_id = uuid.uuid4().hex[:8]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    original_filename = f"{timestamp}_{unique_id}_{file.filename}"
    original_path = uploads_dir / original_filename
    
    with open(original_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        file.file.seek(0)
        detection_results, processed_image = detector.detect_and_count(
            file.file, confidence_threshold=confidence
        )
        
        processed_filename = f"processed_{timestamp}_{unique_id}_{file.filename}"
        processed_path = results_dir / processed_filename
        cv2.imwrite(str(processed_path), processed_image)
        
        entry_id = history_manager.add_entry(
            filename=file.filename,
            detection_results=detection_results,
            original_path=str(original_path),
            processed_path=str(processed_path),
            confidence_threshold=confidence
        )
        
        pdf_report_path = pdf_generator.generate_detection_report(
            {
                'filename': file.filename,
                'confidence_threshold': confidence,
                **detection_results
            },
            entry_id
        )
        
        response = {
            "success": True,
            "entry_id": entry_id,
            "cow_count": detection_results['cow_count'],
            "total_objects": detection_results['total_objects'],
            "processing_time": detection_results['processing_time'],
            "average_confidence": detection_results['average_confidence'],
            "original_image_url": f"/uploads/{original_filename}",
            "processed_image_url": f"/results/{processed_filename}",
            "pdf_report_url": f"/reports/{Path(pdf_report_path).name}",
            "timestamp": datetime.now().isoformat()
        }
        
        return JSONResponse(content=response)
        
    except Exception as e:
        if original_path.exists():
            original_path.unlink()
        raise HTTPException(status_code=500, detail=f"Ошибка обработки: {str(e)}")

@app.get("/api/history")
async def get_history():
    history = history_manager.get_all_history()
    return JSONResponse(content=history)

@app.get("/api/statistics")
async def get_statistics():
    stats = history_manager.get_statistics()
    return JSONResponse(content=stats)

@app.get("/api/report/{report_id}")
async def get_report(report_id: str):
    entry = history_manager.get_entry(report_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Отчет не найден")
    
    return JSONResponse(content=entry)

@app.get("/uploads/{filename}")
async def get_uploaded_file(filename: str):
    file_path = uploads_dir / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Файл не найден")
    
    return FileResponse(file_path)

@app.get("/results/{filename}")
async def get_processed_file(filename: str):
    file_path = results_dir / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Файл не найден")
    
    return FileResponse(file_path)

@app.get("/reports/{filename}")
async def download_pdf(filename: str):
    pdf_path = reports_dir / filename
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="Файл не найден")
    
    return FileResponse(
        path=pdf_path,
        filename=f"cow_report_{filename}",
        media_type='application/pdf'
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)