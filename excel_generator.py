import pandas as pd
import os

class ExcelGenerator:
    """Clase para generar archivos Excel a partir de datos de CFDI."""
    
    def __init__(self):
        # Columnas solicitadas en el Excel de ejemplo
        self.columns = [
            'archivo', 'Serie', 'Folio', 'Fecha', 'TipoDeComprobante', 
            'FormaPago', 'MetodoPago', 'LugarExpedicion', 'SubTotal', 'Total',
            'Receptor_Nombre', 'Receptor_Rfc', 'Receptor_UsoCFDI', 
            'Receptor_DomicilioFiscalReceptor', 'Receptor_RegimenFiscalReceptor',
            'ClaveProdServ', 'ClaveUnidad', 'Cantidad', 'Descripcion', 
            'ValorUnitario', 'Importe', 'NoIdentificacion', 'ObjetoImp',
            'Imp_Base', 'Imp_Impuesto', 'Imp_TipoFactor', 'Imp_TasaOCuota', 'Imp_Importe'
        ]

    def generate_excel(self, data_list, output_path):
        """
        Crea un archivo Excel a partir de una lista de diccionarios.
        
        Args:
            data_list (list): Lista de diccionarios con los datos extraídos.
            output_path (str): Ruta donde se guardará el archivo Excel.
        """
        try:
            if not data_list:
                return False, "No hay datos para exportar."
            
            # Crear DataFrame
            df = pd.DataFrame(data_list)
            
            # Asegurar que todas las columnas existan, si no, rellenar con vacío
            for col in self.columns:
                if col not in df.columns:
                    df[col] = ""
            
            # Reordenar columnas según el formato solicitado
            df = df[self.columns]
            
            # Guardar a Excel
            df.to_excel(output_path, index=False)
            
            return True, f"Archivo guardado exitosamente en {output_path}"
        except Exception as e:
            return False, f"Error generando Excel: {e}"
