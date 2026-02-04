import os
import time
from pathlib import Path
from dotenv import load_dotenv
from fpdf import FPDF

def cargar_entorno() -> None:
    load_dotenv()


def generate_pdf(pregunta: str, resultados: str, respuesta: str) -> str:
    out_dir = Path(os.getenv("OUTPUT_DIR", "outputs"))
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d-%H%M%S")
    filename = out_dir / f"resumen_{ts}.pdf"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Arial", size=12)

    pdf.multi_cell(0, 10, txt="Resumen de búsqueda", align="L")
    pdf.ln(4)

    pdf.set_font("Arial", style="B", size=11)
    pdf.multi_cell(0, 8, txt="Pregunta:", align="L")
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 8, txt=pregunta, align="L")
    pdf.ln(3)

    pdf.set_font("Arial", style="B", size=11)
    pdf.multi_cell(0, 8, txt="Resultados:", align="L")
    pdf.set_font("Arial", size=10)
    pdf.multi_cell(0, 6, txt=resultados, align="L")
    pdf.ln(3)

    pdf.set_font("Arial", style="B", size=11)
    pdf.multi_cell(0, 8, txt="Respuesta generada:", align="L")
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 8, txt=respuesta, align="L")

    pdf.output(str(filename))
    return str(filename)
