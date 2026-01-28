import pdfplumber
import sys

def debug_pdf(file_path):
    print(f"Depurando: {file_path}")
    try:
        with pdfplumber.open(file_path) as pdf:
            # Analizar solo primeras 3 páginas para brevedad
            for i, page in enumerate(pdf.pages[:3]):
                print(f"\n--- Página {i+1} ---")
                
                # 1. Verificar si hay texto
                text = page.extract_text()
                if text:
                    print(f"Texto extraído (primeros 200 chars): {text[:200]}...")
                else:
                    print("!!! NO SE EXTRAJO TEXTO (Posible imagen escaneada) !!!")
                    continue

                # 2. Probar extracción por defecto
                tables = page.extract_tables()
                if tables:
                    print(f"  [Default Strategy] Se encontraron {len(tables)} tablas.")
                    for t in tables:
                        if t: print(f"    Headers: {t[0]}")
                else:
                    print("  [Default Strategy] No se encontraron tablas.")

                # 3. Probar estrategia basada en texto (lenient)
                print("  Intentando estrategia 'text'...")
                settings = {
                    "vertical_strategy": "text", 
                    "horizontal_strategy": "text",
                    "intersection_x_tolerance": 5
                }
                tables_text = page.extract_tables(settings)
                if tables_text:
                    print(f"  [Text Strategy] Se encontraron {len(tables_text)} tablas.")
                    for j, t in enumerate(tables_text):
                        if t and len(t) > 0:
                            print(f"    Tabla {j+1} Headers: {t[0]}")
                else:
                    print("  [Text Strategy] No se encontraron tablas.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        debug_pdf(sys.argv[1])
    else:
        debug_pdf("extras/factura001.pdf")
