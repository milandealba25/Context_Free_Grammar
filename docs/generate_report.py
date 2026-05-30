from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph
from docx.table import Table, _Cell


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUT_DOCX = DOCS / "Informe_Mini_Triton.docx"
OUT_PDF = DOCS / "Informe_Mini_Triton.pdf"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
NAVY = RGBColor(11, 37, 69)
GRAY = RGBColor(85, 85, 85)
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F2F4F7"
BORDER = "D9E2EC"


def dxa(inches: float) -> int:
    return int(round(inches * 1440))


def set_run_font(
    run,
    *,
    name: str = "Calibri",
    size: float | None = None,
    color: RGBColor | None = None,
    bold: bool | None = None,
    italic: bool | None = None,
) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_cell_margins(cell: _Cell, top: int = 80, bottom: int = 80, start: int = 120, end: int = 120) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)

    for tag, value in (("top", top), ("bottom", bottom), ("start", start), ("end", end)):
        node = tc_mar.find(qn(f"w:{tag}"))
        if node is None:
            node = OxmlElement(f"w:{tag}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_shading(cell: _Cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = tc_pr.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        tc_pr.append(shading)
    shading.set(qn("w:fill"), fill)


def set_cell_width(cell: _Cell, width_dxa: int) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_geometry(table: Table, widths: list[int], indent: int = 120) -> None:
    table.autofit = False
    tbl = table._tbl
    tbl_pr = tbl.tblPr

    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(indent))
    tbl_ind.set(qn("w:type"), "dxa")

    tbl_grid = tbl.tblGrid
    for child in list(tbl_grid):
        tbl_grid.remove(child)
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        tbl_grid.append(grid_col)

    for row in table.rows:
        for index, cell in enumerate(row.cells):
            width = widths[index]
            cell.width = Inches(width / 1440)
            set_cell_width(cell, width)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_table_borders(table: Table, color: str = BORDER) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def repeat_table_header(table: Table) -> None:
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_cell_text(cell: _Cell, text: str, *, bold: bool = False, size: float = 9.0) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.1
    run = paragraph.add_run(text)
    set_run_font(run, size=size, color=RGBColor(0, 0, 0), bold=bold)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[float]) -> Table:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = 0
    width_dxa = [dxa(width) for width in widths]

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        set_cell_shading(cell, LIGHT_BLUE)
        set_cell_text(cell, header, bold=True, size=9.0)

    for row_data in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row_data):
            set_cell_text(cells[index], value, size=8.6)

    set_table_geometry(table, width_dxa)
    set_table_borders(table)
    repeat_table_header(table)
    return table


def add_paragraph(doc: Document, text: str = "", style: str | None = None) -> Paragraph:
    paragraph = doc.add_paragraph(style=style)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.line_spacing = 1.25
    if text:
        run = paragraph.add_run(text)
        set_run_font(run, size=11)
    return paragraph


def add_code_block(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph(style="CodeBlock")
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.line_spacing = 1.0
    run = paragraph.add_run(text.rstrip())
    set_run_font(run, name="Consolas", size=8.2, color=RGBColor(30, 30, 30))


def add_heading(doc: Document, text: str, level: int) -> None:
    paragraph = doc.add_heading(level=level)
    paragraph.text = ""
    run = paragraph.add_run(text)
    if level == 1:
        set_run_font(run, size=16, color=BLUE, bold=True)
        paragraph.paragraph_format.space_before = Pt(18)
        paragraph.paragraph_format.space_after = Pt(10)
    elif level == 2:
        set_run_font(run, size=13, color=BLUE, bold=True)
        paragraph.paragraph_format.space_before = Pt(14)
        paragraph.paragraph_format.space_after = Pt(7)
    else:
        set_run_font(run, size=12, color=DARK_BLUE, bold=True)
        paragraph.paragraph_format.space_before = Pt(10)
        paragraph.paragraph_format.space_after = Pt(5)


def setup_document() -> Document:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25

    for name, size, color, before, after in (
        ("Heading 1", 16, BLUE, 18, 10),
        ("Heading 2", 13, BLUE, 14, 7),
        ("Heading 3", 12, DARK_BLUE, 10, 5),
    ):
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.25

    if "CodeBlock" not in styles:
        code = styles.add_style("CodeBlock", 1)
    else:
        code = styles["CodeBlock"]
    code.font.name = "Consolas"
    code._element.rPr.rFonts.set(qn("w:ascii"), "Consolas")
    code._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
    code.font.size = Pt(8.2)
    code.paragraph_format.space_before = Pt(4)
    code.paragraph_format.space_after = Pt(8)
    code.paragraph_format.line_spacing = 1.0

    header = section.header.paragraphs[0]
    header.text = ""
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run("Mini-Triton Parser | Informe tecnico")
    set_run_font(run, size=9, color=GRAY)

    footer = section.footer.paragraphs[0]
    footer.text = ""
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("Context Free Grammar - Mini-Triton")
    set_run_font(run, size=9, color=GRAY)

    return doc


def add_title_page(doc: Document) -> None:
    title = doc.add_paragraph()
    title.paragraph_format.space_before = Pt(8)
    title.paragraph_format.space_after = Pt(4)
    run = title.add_run("Informe Mini-Triton")
    set_run_font(run, size=25, color=NAVY, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(18)
    run = subtitle.add_run("Gramatica libre de contexto, parser descendente y AST")
    set_run_font(run, size=13, color=GRAY)

    rows = [
        ["Curso", "Compiladores / Lenguajes de Programacion"],
        ["Tema", "Gramaticas, parsing descendente, construccion de AST"],
        ["Entrega", "Documento PDF + codigo fuente + README + casos de prueba"],
        ["Fecha", "30 de mayo de 2026"],
    ]
    add_table(doc, ["Campo", "Detalle"], rows, [1.35, 5.15])


def add_token_section(doc: Document) -> None:
    add_heading(doc, "1. Tokenizacion asumida", 1)
    add_paragraph(
        doc,
        "El lexer ignora espacios, tabuladores y saltos de linea; cada token conserva linea, columna y desplazamiento para reportar errores utiles.",
    )
    rows = [
        ["AT", "@"],
        ["DOT", "."],
        ["DEF", "def"],
        ["ID", "[A-Za-z_][A-Za-z0-9_]*"],
        ["NUMBER", "[0-9]+(.[0-9]+)?"],
        ["LPAREN / RPAREN", "( / )"],
        ["LBRACE / RBRACE", "{ / }"],
        ["COMMA / COLON / SEMICOLON", ", / : / ;"],
        ["ASSIGN", "="],
        ["PLUS / MINUS", "+ / -"],
        ["STAR / SLASH", "* / /"],
        ["EOF", "fin de archivo"],
    ]
    add_table(doc, ["Token", "Lexema o patron"], rows, [2.1, 4.4])


def add_grammar_section(doc: Document) -> None:
    add_heading(doc, "2. Gramatica EBNF", 1)
    grammar = (DOCS / "gramatica.ebnf").read_text(encoding="utf-8")
    marker = "Gramatica\n---------\n"
    grammar_body = grammar.split(marker, 1)[1].split("Precedencia", 1)[0].strip()
    add_paragraph(
        doc,
        "La gramatica evita recursion izquierda directa para que cada no-terminal pueda traducirse de forma natural a una funcion recursive descent.",
    )
    add_code_block(doc, grammar_body)


def add_design_section(doc: Document) -> None:
    add_heading(doc, "3. Decisiones de diseno", 1)
    rows = [
        [
            "Un solo kernel",
            "Program consume Kernel y despues EOF; cualquier segundo decorador produce error.",
        ],
        [
            "Decorador exacto",
            "Decorator exige los lexemas @, triton, ., jit para cumplir el alcance de la tarea.",
        ],
        [
            "Bloques con llaves",
            "El parser no depende de indentacion, por lo que bad_block se rechaza al esperar LBRACE.",
        ],
        [
            "Asignacion vs expresion",
            "Si el token actual es ID y el siguiente ASSIGN, se parsea AssignStmt; si no, ExprStmt.",
        ],
        [
            "Parametros anotados",
            "La unica anotacion aceptada es exactamente tl.constexpr.",
        ],
        [
            "Argumentos posicionales",
            "ArgList solo permite Expr separadas por coma; mask=1 se rechaza al encontrar ASSIGN.",
        ],
    ]
    add_table(doc, ["Decision", "Justificacion"], rows, [1.75, 4.75])


def add_precedence_section(doc: Document) -> None:
    add_heading(doc, "4. Precedencia y asociatividad", 1)
    rows = [
        ["1", "Factor", "(Expr), NUMBER, Name, Call", "No aplica"],
        ["2", "MulExpr", "* y /", "Izquierda a derecha"],
        ["3", "AddExpr", "+ y -", "Izquierda a derecha"],
    ]
    add_table(doc, ["Nivel", "No-terminal", "Operadores", "Asociatividad"], rows, [0.75, 1.55, 2.25, 1.95])
    add_paragraph(
        doc,
        "La precedencia se logra por llamadas descendentes: Expr delega a AddExpr, AddExpr consume MulExpr y MulExpr consume Factor. Los ciclos while en AddExpr y MulExpr construyen arboles asociativos por la izquierda.",
    )


def add_ast_section(doc: Document) -> None:
    add_heading(doc, "5. Diseno del AST", 1)
    rows = [
        ["Program", "Raiz del archivo", "kernel"],
        ["Kernel", "Definicion del kernel", "name, params, body"],
        ["Param", "Parametro formal", "name, annotation"],
        ["Assign", "Sentencia de asignacion", "name, expr"],
        ["ExprStmt", "Sentencia de expresion", "expr"],
        ["BinaryOp", "Operacion binaria", "operator, left, right"],
        ["Call", "Llamada a funcion", "callee, args"],
        ["Name", "Variable o nombre calificado", "identifier"],
        ["Number", "Literal numerico", "value"],
    ]
    add_table(doc, ["Nodo", "Uso", "Campos"], rows, [1.45, 2.45, 2.6])
    add_paragraph(
        doc,
        "El AST se serializa como JSON indentado para que sea legible en consola y facil de verificar en pruebas.",
    )


def add_implementation_section(doc: Document) -> None:
    add_heading(doc, "6. Implementacion", 1)
    rows = [
        ["mini_triton/lexer.py", "Convierte texto en tokens con posicion."],
        ["mini_triton/parser.py", "Implementa Parser y las reglas parse_program, parse_kernel, parse_stmt, parse_expr, parse_factor, entre otras."],
        ["mini_triton/ast_nodes.py", "Define los nodos del AST y su impresion pretty()."],
        ["mini_triton/errors.py", "Centraliza LexError, ParseError y SourcePosition."],
        ["mini_triton/cli.py", "Lee el archivo, ejecuta el parser e imprime VALIDO/INVALIDO."],
        ["mini_triton_parser.py", "Wrapper ejecutable desde la raiz del repositorio."],
    ]
    add_table(doc, ["Archivo", "Responsabilidad"], rows, [2.25, 4.25])
    add_heading(doc, "Reporte de errores", 2)
    add_paragraph(
        doc,
        "Cuando el lexer o parser encuentra una entrada inesperada, se detiene con un mensaje minimo y la posicion exacta. El CLI imprime INVALIDO, el motivo y una linea En: con linea y columna.",
    )
    add_code_block(
        doc,
        "INVALIDO\nEsperaba AT pero llego DEF\nEn: linea 1, columna 1",
    )


def add_tests_section(doc: Document) -> None:
    add_heading(doc, "7. Casos de prueba", 1)
    manifest = json.loads((ROOT / "tests" / "cases" / "manifest.json").read_text(encoding="utf-8"))
    rows: list[list[str]] = []
    for filename, reason in sorted(manifest["valid"].items()):
        rows.append([filename, "VALIDO", reason])
    for filename, metadata in sorted(manifest["invalid"].items()):
        rows.append([filename, "INVALIDO", metadata["reason"]])
    add_paragraph(
        doc,
        "La entrega incluye 24 programas: 12 validos y 12 invalidos. La suite automatizada tambien comprueba precedencia, asociatividad y salida del CLI.",
    )
    add_table(doc, ["Caso", "Esperado", "Motivo"], rows, [2.05, 1.0, 3.45])


def add_usage_section(doc: Document) -> None:
    add_heading(doc, "8. Ejecucion", 1)
    add_heading(doc, "Parser", 2)
    add_code_block(doc, "python mini_triton_parser.py examples/vector_add.mt")
    add_heading(doc, "Pruebas", 2)
    add_code_block(doc, "python -m unittest discover -s tests -v")
    add_paragraph(
        doc,
        "Al momento de generar este informe, la suite contiene 7 pruebas unitarias y todas pasan correctamente.",
    )


def add_conclusion(doc: Document) -> None:
    add_heading(doc, "9. Conclusion", 1)
    add_paragraph(
        doc,
        "La implementacion cubre el subconjunto Mini-Triton solicitado: un kernel con decorador obligatorio, parametros opcionalmente anotados, bloques con llaves, asignaciones, sentencias de expresion, llamadas, nombres calificados y expresiones aritmeticas con precedencia correcta. Los casos invalidos comprueban los limites fuera de alcance y el parser reporta errores con posicion.",
    )


def pdf_table(headers: list[str], rows: list[list[str]], widths: list[float], styles):
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph as RLParagraph
    from reportlab.platypus import Table as RLTable
    from reportlab.platypus import TableStyle
    from xml.sax.saxutils import escape

    data = [
        [RLParagraph(f"<b>{escape(header)}</b>", styles["TableHeader"]) for header in headers]
    ]
    for row in rows:
        data.append([RLParagraph(escape(value), styles["TableCell"]) for value in row])

    table = RLTable(data, colWidths=[width * inch for width in widths], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF5")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9E2EC")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def build_pdf() -> None:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph as RLParagraph
    from reportlab.platypus import Preformatted, SimpleDocTemplate, Spacer
    from xml.sax.saxutils import escape

    base = getSampleStyleSheet()
    styles = {
        "Title": ParagraphStyle(
            "Title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=30,
            textColor=colors.HexColor("#0B2545"),
            spaceAfter=6,
        ),
        "Subtitle": ParagraphStyle(
            "Subtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#555555"),
            spaceAfter=18,
        ),
        "H1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=21,
            textColor=colors.HexColor("#2E74B5"),
            spaceBefore=18,
            spaceAfter=10,
        ),
        "H2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#2E74B5"),
            spaceBefore=14,
            spaceAfter=7,
        ),
        "Body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=14,
            spaceAfter=7,
        ),
        "Code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.7,
            leading=9.4,
            leftIndent=4,
            rightIndent=4,
            spaceBefore=4,
            spaceAfter=9,
        ),
        "TableHeader": ParagraphStyle(
            "TableHeader",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.4,
            leading=10.5,
        ),
        "TableCell": ParagraphStyle(
            "TableCell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=10.2,
        ),
    }

    def p(text: str, style: str = "Body"):
        return RLParagraph(escape(text), styles[style])

    def code(text: str):
        return Preformatted(escape(text.rstrip()), styles["Code"])

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.drawString(inch, 0.55 * inch, "Context Free Grammar - Mini-Triton")
        canvas.drawRightString(7.5 * inch, 0.55 * inch, f"Pagina {doc.page}")
        canvas.restoreState()

    pdf = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=LETTER,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
        title="Informe Mini-Triton",
        author="Milan",
    )

    story = [
        RLParagraph("Informe Mini-Triton", styles["Title"]),
        RLParagraph(
            "Gramatica libre de contexto, parser descendente y AST",
            styles["Subtitle"],
        ),
        pdf_table(
            ["Campo", "Detalle"],
            [
                ["Curso", "Compiladores / Lenguajes de Programacion"],
                ["Tema", "Gramaticas, parsing descendente, construccion de AST"],
                ["Entrega", "Documento PDF + codigo fuente + README + casos de prueba"],
                ["Fecha", "30 de mayo de 2026"],
            ],
            [1.35, 5.15],
            styles,
        ),
        Spacer(1, 12),
        p(
            "Este informe documenta la gramatica, las decisiones de diseno, la precedencia, la estructura del AST y la estrategia de pruebas del parser Mini-Triton."
        ),
        RLParagraph("1. Tokenizacion asumida", styles["H1"]),
        p(
            "El lexer ignora espacios, tabuladores y saltos de linea; cada token conserva linea, columna y desplazamiento para reportar errores utiles."
        ),
        pdf_table(
            ["Token", "Lexema o patron"],
            [
                ["AT", "@"],
                ["DOT", "."],
                ["DEF", "def"],
                ["ID", "[A-Za-z_][A-Za-z0-9_]*"],
                ["NUMBER", "[0-9]+(.[0-9]+)?"],
                ["LPAREN / RPAREN", "( / )"],
                ["LBRACE / RBRACE", "{ / }"],
                ["COMMA / COLON / SEMICOLON", ", / : / ;"],
                ["ASSIGN", "="],
                ["PLUS / MINUS", "+ / -"],
                ["STAR / SLASH", "* / /"],
                ["EOF", "fin de archivo"],
            ],
            [2.1, 4.4],
            styles,
        ),
        RLParagraph("2. Gramatica EBNF", styles["H1"]),
        p(
            "La gramatica evita recursion izquierda directa para que cada no-terminal pueda traducirse de forma natural a una funcion recursive descent."
        ),
    ]

    grammar = (DOCS / "gramatica.ebnf").read_text(encoding="utf-8")
    marker = "Gramatica\n---------\n"
    grammar_body = grammar.split(marker, 1)[1].split("Precedencia", 1)[0].strip()
    story.extend(
        [
            code(grammar_body),
            RLParagraph("3. Decisiones de diseno", styles["H1"]),
            pdf_table(
                ["Decision", "Justificacion"],
                [
                    ["Un solo kernel", "Program consume Kernel y despues EOF; cualquier segundo decorador produce error."],
                    ["Decorador exacto", "Decorator exige los lexemas @, triton, ., jit para cumplir el alcance de la tarea."],
                    ["Bloques con llaves", "El parser no depende de indentacion, por lo que bad_block se rechaza al esperar LBRACE."],
                    ["Asignacion vs expresion", "Si el token actual es ID y el siguiente ASSIGN, se parsea AssignStmt; si no, ExprStmt."],
                    ["Parametros anotados", "La unica anotacion aceptada es exactamente tl.constexpr."],
                    ["Argumentos posicionales", "ArgList solo permite Expr separadas por coma; mask=1 se rechaza al encontrar ASSIGN."],
                ],
                [1.75, 4.75],
                styles,
            ),
            RLParagraph("4. Precedencia y asociatividad", styles["H1"]),
            pdf_table(
                ["Nivel", "No-terminal", "Operadores", "Asociatividad"],
                [
                    ["1", "Factor", "(Expr), NUMBER, Name, Call", "No aplica"],
                    ["2", "MulExpr", "* y /", "Izquierda a derecha"],
                    ["3", "AddExpr", "+ y -", "Izquierda a derecha"],
                ],
                [0.75, 1.55, 2.25, 1.95],
                styles,
            ),
            p(
                "La precedencia se logra por llamadas descendentes: Expr delega a AddExpr, AddExpr consume MulExpr y MulExpr consume Factor. Los ciclos while construyen arboles asociativos por la izquierda."
            ),
            RLParagraph("5. Diseno del AST", styles["H1"]),
            pdf_table(
                ["Nodo", "Uso", "Campos"],
                [
                    ["Program", "Raiz del archivo", "kernel"],
                    ["Kernel", "Definicion del kernel", "name, params, body"],
                    ["Param", "Parametro formal", "name, annotation"],
                    ["Assign", "Sentencia de asignacion", "name, expr"],
                    ["ExprStmt", "Sentencia de expresion", "expr"],
                    ["BinaryOp", "Operacion binaria", "operator, left, right"],
                    ["Call", "Llamada a funcion", "callee, args"],
                    ["Name", "Variable o nombre calificado", "identifier"],
                    ["Number", "Literal numerico", "value"],
                ],
                [1.45, 2.45, 2.6],
                styles,
            ),
            p(
                "El AST se serializa como JSON indentado para que sea legible en consola y facil de verificar en pruebas."
            ),
            RLParagraph("6. Implementacion", styles["H1"]),
            pdf_table(
                ["Archivo", "Responsabilidad"],
                [
                    ["mini_triton/lexer.py", "Convierte texto en tokens con posicion."],
                    ["mini_triton/parser.py", "Implementa Parser y las reglas parse_program, parse_kernel, parse_stmt, parse_expr, parse_factor, entre otras."],
                    ["mini_triton/ast_nodes.py", "Define los nodos del AST y su impresion pretty()."],
                    ["mini_triton/errors.py", "Centraliza LexError, ParseError y SourcePosition."],
                    ["mini_triton/cli.py", "Lee el archivo, ejecuta el parser e imprime VALIDO/INVALIDO."],
                    ["mini_triton_parser.py", "Wrapper ejecutable desde la raiz del repositorio."],
                ],
                [2.25, 4.25],
                styles,
            ),
            RLParagraph("Reporte de errores", styles["H2"]),
            p(
                "Cuando el lexer o parser encuentra una entrada inesperada, se detiene con un mensaje minimo y la posicion exacta."
            ),
            code("INVALIDO\nEsperaba AT pero llego DEF\nEn: linea 1, columna 1"),
            RLParagraph("7. Casos de prueba", styles["H1"]),
        ]
    )

    manifest = json.loads((ROOT / "tests" / "cases" / "manifest.json").read_text(encoding="utf-8"))
    rows: list[list[str]] = []
    for filename, reason in sorted(manifest["valid"].items()):
        rows.append([filename, "VALIDO", reason])
    for filename, metadata in sorted(manifest["invalid"].items()):
        rows.append([filename, "INVALIDO", metadata["reason"]])
    story.extend(
        [
            p(
                "La entrega incluye 24 programas: 12 validos y 12 invalidos. La suite automatizada tambien comprueba precedencia, asociatividad y salida del CLI."
            ),
            pdf_table(["Caso", "Esperado", "Motivo"], rows, [2.05, 1.0, 3.45], styles),
            RLParagraph("8. Ejecucion", styles["H1"]),
            RLParagraph("Parser", styles["H2"]),
            code("python mini_triton_parser.py examples/vector_add.mt"),
            RLParagraph("Pruebas", styles["H2"]),
            code("python -m unittest discover -s tests -v"),
            p(
                "Al momento de generar este informe, la suite contiene 7 pruebas unitarias y todas pasan correctamente."
            ),
            RLParagraph("9. Conclusion", styles["H1"]),
            p(
                "La implementacion cubre el subconjunto Mini-Triton solicitado: un kernel con decorador obligatorio, parametros opcionalmente anotados, bloques con llaves, asignaciones, sentencias de expresion, llamadas, nombres calificados y expresiones aritmeticas con precedencia correcta. Los casos invalidos comprueban los limites fuera de alcance y el parser reporta errores con posicion."
            ),
        ]
    )

    pdf.build(story, onFirstPage=footer, onLaterPages=footer)
    print(OUT_PDF)


def build() -> None:
    doc = setup_document()
    add_title_page(doc)
    add_token_section(doc)
    add_grammar_section(doc)
    add_design_section(doc)
    add_precedence_section(doc)
    add_ast_section(doc)
    add_implementation_section(doc)
    add_tests_section(doc)
    add_usage_section(doc)
    add_conclusion(doc)
    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    print(OUT_DOCX)
    build_pdf()


if __name__ == "__main__":
    build()
