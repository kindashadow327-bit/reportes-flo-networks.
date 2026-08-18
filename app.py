import streamlit as st
import os
import datetime
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Flō Networks - Reportes", page_icon="📷", layout="centered")

# Inicializar la lista de elementos en la memoria de la sesión web si no existe
if "elementos_reporte" not in st.session_state:
    st.session_state.elementos_reporte = []

logo_path = "logo_flo.png"

# --- ENCABEZADO CORPORATIVO ---
st.markdown(
    """
    <div style="background-color:#0f172a; padding:15px; border-radius:10px; text-align:center; margin-bottom:20px;">
        <h1 style="color:white; margin:0; font-family:Helvetica;">FLŌ NETWORKS</h1>
        <p style="color:#94a3b8; margin:5px 0 0 0; font-size:12px;">Generador de Reportes Fotográficos Profesional</p>
    </div>
    """,
    unsafe_allow_html=True
)

# --- FORMULARIO DE DATOS GENERALES ---
st.subheader("📝 Datos Generales del Reporte")
titulo = st.text_input("Título del Reporte / Proyecto", value="Reporte Fotográfico de Inspección")
inspector = st.text_input("Nombre del Inspector / Autor", value="")
ubicacion = st.text_input("Ubicación / Sucursal", value="")

st.markdown("---")

# --- SECCIÓN PARA AGREGAR FOTOGRAFÍAS ---
st.subheader("📷 Agregar Fotografía")
archivo_imagen = st.file_picker_disabled = st.file_uploader("Selecciona una imagen de tu dispositivo", type=["jpg", "jpeg", "png", "bmp"])
comentario = st.text_area("Observaciones o comentarios de la imagen", placeholder="Escribe aquí las notas de la inspección...")

if st.button("➕ Agregar al Reporte", type="secondary"):
    if archivo_imagen is not None:
        # Guardar temporalmente la imagen cargada por el usuario en la web
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_filename = f"temp_{timestamp}_{archivo_imagen.name}"
        
        with open(temp_filename, "wb") as f:
            f.write(archivo_imagen.getbuffer())
        
        # Añadir al estado de la sesión
        st.session_state.elementos_reporte.append({
            "path": temp_filename,
            "name": archivo_imagen.name,
            "comentario": comentario.strip() or "Sin observaciones."
        })
        st.success(f"¡Imagen '{archivo_imagen.name}' añadida con éxito!")
    else:
        st.error("Debes seleccionar una fotografía primero.")

st.markdown("---")

# --- LISTA DE ELEMENTOS INCLUIDOS ---
st.subheader("📋 Elementos Incluidos")
if len(st.session_state.elementos_reporte) == 0:
    st.info("Aún no has agregado fotografías a este reporte.")
else:
    for i, item in enumerate(st.session_state.elementos_reporte, start=1):
        with st.container():
            col1, col2 = st.columns([1, 2])
            with col1:
                try:
                    img_preview = Image.open(item["path"])
                    st.image(img_preview, width=150)
                except:
                    st.error("Error al cargar vista previa")
            with col2:
                st.markdown(f"**Fotografía #{i}**: {item['name']}")
                st.markdown(f"*{item['comentario']}*")
            st.markdown("---")

    # --- MOTOR DE GENERACIÓN DEL PDF ---
    def generar_pdf():
        ruta_pdf = "Reporte_Temporal.pdf"
        fecha_actual = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")

        styles = getSampleStyleSheet()
        style_titulo = ParagraphStyle('T1', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=16, textColor=colors.HexColor('#ffffff'))
        style_meta_b = ParagraphStyle('MB', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor('#1e293b'))
        style_meta_n = ParagraphStyle('MN', fontName='Helvetica', fontSize=10, textColor=colors.HexColor('#1e293b'))
        style_card_title = ParagraphStyle('CT', fontName='Helvetica-Bold', fontSize=12, textColor=colors.HexColor('#2563eb'))
        style_comment = ParagraphStyle('CC', fontName='Helvetica', fontSize=10, textColor=colors.HexColor('#334155'), leading=14)

        story = []

        # Encabezado del PDF
        header_data = [[Paragraph(titulo, style_titulo), ""]]
        if os.path.exists(logo_path):
            try:
                header_data = [[Paragraph(titulo, style_titulo), RLImage(logo_path, width=90, height=25)]]
            except: pass

        header_table = Table(header_data, colWidths=[340, 140])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#0f172a')),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 12),
            ('TOPPADDING', (0,0), (-1,-1), 12),
            ('ALIGN', (1,0), (1,0), 'RIGHT'),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 15))

        # Tabla de Metadatos
        meta_data = [
            [Paragraph("Inspector / Autor:", style_meta_b), Paragraph(inspector or "Sin especificar", style_meta_n), Paragraph("Fecha:", style_meta_b), Paragraph(fecha_actual, style_meta_n)],
            [Paragraph("Ubicación:", style_meta_b), Paragraph(ubicacion or "Sin especificar", style_meta_n), "", ""]
        ]
        meta_table = Table(meta_data, colWidths=[40, 180, 30, 230])
        meta_table.setStyle(TableStyle([
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('SPAN', (1,1), (3,1)),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 20))

        # Bloques de Fotos
        for i, item in enumerate(st.session_state.elementos_reporte, start=1):
            textos_card = [
                Paragraph(f"Fotografía #{i}", style_card_title),
                Spacer(1, 6),
                Paragraph("<b>Observaciones:</b>", style_meta_b),
                Spacer(1, 4),
                Paragraph(item['comentario'], style_comment)
            ]

            try:
                img_inspeccion = RLImage(item['path'], width=190, height=135)
            except:
                img_inspeccion = Paragraph("[Error al cargar imagen]", style_comment)

            card_table = Table([[img_inspeccion, textos_card]], colWidths=[210, 270])
            card_table.setStyle(TableStyle([
                ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('TOPPADDING', (0,0), (-1,-1), 10),
                ('BOTTOMPADDING', (0,0), (-1,-1), 10),
                ('LEFTPADDING', (0,0), (-1,-1), 10),
                ('RIGHTPADDING', (0,0), (-1,-1), 10),
            ]))
            story.append(card_table)
            story.append(Spacer(1, 15))

        doc = SimpleDocTemplate(ruta_pdf, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
        doc.build(story)
        return ruta_pdf

    # Botón de Descarga del PDF construido
    try:
        pdf_generado = generar_pdf()
        with open(pdf_generado, "rb") as pdf_file:
            st.download_button(
                label="📄 DESCARGAR REPORTE PDF FINAL",
                data=pdf_file,
                file_name=f"Reporte_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    except Exception as e:
        st.error(f"Error al preparar el PDF: {e}")
