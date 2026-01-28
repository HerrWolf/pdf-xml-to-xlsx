import os
from lxml import etree
import pdfplumber
import pandas as pd

class CFDIParser:
    """Clase para parsear archivos XML y PDF de facturas CFDI 4.0."""
    
    def __init__(self):
        # Namespaces comunes en CFDI 4.0
        self.ns = {
            'cfdi': 'http://www.sat.gob.mx/cfd/4',
            'tfd': 'http://www.sat.gob.mx/TimbreFiscalDigital'
        }

    def parse_xml(self, file_path):
        """Extrae los conceptos de un archivo XML y los devuelve como una lista de diccionarios."""
        try:
            tree = etree.parse(file_path)
            root = tree.getroot()
            
            # Datos de la factura (Comprobante)
            comp_data = {
                'archivo': os.path.basename(file_path),
                'Serie': root.get('Serie', ''),
                'Folio': root.get('Folio', ''),
                'Fecha': root.get('Fecha', ''),
                'TipoDeComprobante': root.get('TipoDeComprobante', ''),
                'FormaPago': root.get('FormaPago', ''),
                'MetodoPago': root.get('MetodoPago', ''),
                'LugarExpedicion': root.get('LugarExpedicion', ''),
                'SubTotal': root.get('SubTotal', ''),
                'Total': root.get('Total', ''),
            }
            
            # Datos del Receptor
            receptor = root.find('cfdi:Receptor', self.ns)
            if receptor is not None:
                comp_data.update({
                    'Receptor_Nombre': receptor.get('Nombre', ''),
                    'Receptor_Rfc': receptor.get('Rfc', ''),
                    'Receptor_UsoCFDI': receptor.get('UsoCFDI', ''),
                    'Receptor_DomicilioFiscalReceptor': receptor.get('DomicilioFiscalReceptor', ''),
                    'Receptor_RegimenFiscalReceptor': receptor.get('RegimenFiscalReceptor', ''),
                })
            
            conceptos_list = []
            # Iterar sobre los conceptos
            conceptos = root.xpath('//cfdi:Concepto', namespaces=self.ns)
            for concepto in conceptos:
                row = comp_data.copy()
                row.update({
                    'ClaveProdServ': concepto.get('ClaveProdServ', ''),
                    'ClaveUnidad': concepto.get('ClaveUnidad', ''),
                    'Cantidad': concepto.get('Cantidad', ''),
                    'Descripcion': concepto.get('Descripcion', ''),
                    'ValorUnitario': concepto.get('ValorUnitario', ''),
                    'Importe': concepto.get('Importe', ''),
                    'NoIdentificacion': concepto.get('NoIdentificacion', ''),
                    'ObjetoImp': concepto.get('ObjetoImp', ''),
                })
                
                # Impuestos del concepto (Traslados)
                # Tomamos el primer traslado si existe
                traslado = concepto.find('cfdi:Impuestos/cfdi:Traslados/cfdi:Traslado', self.ns)
                if traslado is not None:
                    row.update({
                        'Imp_Base': traslado.get('Base', ''),
                        'Imp_Impuesto': traslado.get('Impuesto', ''),
                        'Imp_TipoFactor': traslado.get('TipoFactor', ''),
                        'Imp_TasaOCuota': traslado.get('TasaOCuota', ''),
                        'Imp_Importe': traslado.get('Importe', ''),
                    })
                
                conceptos_list.append(row)
                
            return conceptos_list
        except Exception as e:
            print(f"Error parseando XML {file_path}: {e}")
            return []

    def parse_pdf(self, file_path):
        """
        Extrae tablas de conceptos de archivos PDF usando pdfplumber con estrategia avanzada.
        Intenta detectar filas de datos incluso si los encabezados no son explícitos.
        """
        extracted_data = []
        try:
            with pdfplumber.open(file_path) as pdf:
                # Metadatos placeholder
                comp_data = {
                    'archivo': os.path.basename(file_path),
                    'Serie': '', 'Folio': '', 'Fecha': '', 'Total': '',
                    'Receptor_Nombre': '', 'Receptor_Rfc': ''
                }
                
                # Configuración agresiva para detectar tablas por espacios
                settings = {
                    "vertical_strategy": "text", 
                    "horizontal_strategy": "text",
                    "intersection_x_tolerance": 5
                }

                for page in pdf.pages:
                    tables = page.extract_tables(settings)
                    
                    for table in tables:
                        if not table: continue
                        
                        # Indices por defecto (basados en observación del PDF del usuario)
                        # Estructura observada: ['01010101', '1', 'ACT', 'venta', '', '$', '215.28', '$', '215.28', '$', '0']
                        # 0:Clave, 1:Cant, 3:Desc, -4:Unitario, -2:Importe
                        idx_clave = 0
                        idx_cant = 1
                        idx_desc = 3
                        idx_precio = -4 # De atrás para adelante es más seguro por columnas vacías
                        idx_importe = -2
                        
                        header_found = False
                        
                        # Primero buscamos si hay helper headers para sobreescribir indices
                        for idx_row, row in enumerate(table):
                            row_str = [str(x).lower() for x in row]
                            # Detectar headers
                            if any('descripci' in x or 'concepto' in x for x in row_str):
                                for i, h in enumerate(row_str):
                                    if 'descripci' in h or 'concepto' in h: idx_desc = i
                                    elif 'cant' in h: idx_cant = i
                                    elif 'precio' in h or 'valor' in h or 'unitario' in h: idx_precio = i
                                    elif 'importe' in h: idx_importe = i
                                    elif 'clave' in h and 'prod' in h: idx_clave = i
                                header_found = True
                                continue # Saltar fila header

                        # Procesar filas de datos
                        for row in table:
                            # Validaciones minimas para ser concepto
                            if not row or len(row) < 5: continue
                            
                            row_clean = [str(x).strip() for x in row if x]
                            if not row_clean: continue

                            # Detectar si es header y saltar
                            if any('descripci' in str(x).lower() for x in row): continue
                            
                            # Heurística: Columna 0 parece ClaveProdServ (8 dígitos)?
                            val_clave = str(row[idx_clave]).strip() if len(row) > idx_clave else ''
                            is_clave_digit = val_clave.isdigit() and len(val_clave) >= 6
                            
                            # Heurística: Tiene precios con símbolo de peso?
                            has_money = any('$' in str(x) for x in row)
                            
                            # Si parece concepto o encontramos headers explícitos, procesamos
                            # (Si no encontramos headers, somos estrictos con la heurística)
                            if header_found or (is_clave_digit and has_money):
                                
                                def clean_val(val):
                                    if not val: return ''
                                    return str(val).replace('$', '').replace(',', '').strip()

                                cantidad = clean_val(row[idx_cant]) if len(row) > idx_cant else '1'
                                descripcion = str(row[idx_desc]).replace('\n', ' ') if len(row) > idx_desc else ''
                                
                                # Ajuste: si la descripcion es muy corta, quizá capturamos mal la columna,
                                # intentar unir celdas de texto adyacentes si es necesario. 
                                # Por ahora confiamos en el índice.

                                unitario = clean_val(row[idx_precio]) if len(row) >= abs(idx_precio) else ''
                                importe = clean_val(row[idx_importe]) if len(row) >= abs(idx_importe) else ''
                                
                                if descripcion:
                                    concepto = comp_data.copy()
                                    concepto.update({
                                        'Descripcion': descripcion,
                                        'Cantidad': cantidad,
                                        'ValorUnitario': unitario,
                                        'Importe': importe,
                                        'ClaveProdServ': val_clave,
                                        'Receptor_Nombre': 'PDF Extracted'
                                    })
                                    extracted_data.append(concepto)

            return extracted_data
        except Exception as e:
            print(f"Error parseando PDF {file_path}: {e}")
            return []
