"""Crear un banco QTI 2.1 a partir de las preguntas numeradas de los notebooks."""

import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
NOTEBOOKS = (
    "01_del_magnetometro_al_Dst_docente.ipynb",
    "02_ionosfera_y_electrones.ipynb",
    "03_sintesis_entorno_terrestre.ipynb",
)
OUTPUT = ROOT / "P3_preguntas_abiertas_QTI21.zip"
QTI = "http://www.imsglobal.org/xsd/imsqti_v2p1"
CP = "http://www.imsglobal.org/xsd/imscp_v1p1"
LOM = "http://ltsc.ieee.org/xsd/LOM"
QUESTION = re.compile(r"\*\*Pregunta (\d{2})\.\*\*\s+(.+?)(?=\n\s*\n|\Z)", re.DOTALL)


def tag(namespace, local):
    return f"{{{namespace}}}{local}"


def xml_bytes(element):
    return ET.tostring(element, encoding="utf-8", xml_declaration=True)


def collect_questions():
    questions = []
    for notebook_number, name in enumerate(NOTEBOOKS, 1):
        notebook = json.loads((ROOT / name).read_text(encoding="utf-8"))
        for cell in notebook["cells"]:
            if cell["cell_type"] != "markdown":
                continue
            source = cell["source"]
            text = "".join(source) if isinstance(source, list) else source
            for match in QUESTION.finditer(text):
                number = int(match.group(1))
                question = " ".join(match.group(2).split())
                questions.append((number, notebook_number, question))
    expected = list(range(1, 25))
    if [number for number, _, _ in questions] != expected:
        raise ValueError(f"Se esperaban las preguntas 01–24 en orden: {[q[0] for q in questions]}")
    return questions


def context(number, notebook_number):
    descriptions = {
        range(1, 4): "Observaciones magnéticas de octubre de 2024 de HER, HON, KAK y SJG.",
        range(4, 7): "Compara la gráfica del Dst-docente con el Dst provisional de Kyoto en octubre de 2024.",
        range(7, 10): "Compara los perfiles de referencia de TEC, foF2 y electrones en la simulación y el análisis retrospectivo.",
        range(10, 13): "Compara los mapas globales JPL de TEC del 1 y el 11 de octubre de 2024 a las 12:00 UTC, y los nodos de Ebro y Kokubunji.",
        range(13, 16): "Consulta las gráficas de TEC GNSS y foF2 de Ebro durante octubre de 2024; los puntos violetas muestran la selección de foF2.",
        range(16, 17): "Consulta la comparación entre TEC e ionosondas de Ebro y Kokubunji.",
        range(17, 19): "Consulta la gráfica del flujo de electrones GOES-16: azul tras el filtro y gris antes del filtro.",
        range(19, 22): "Consulta la composición de Dst, TEC, foF2 y electrones de octubre de 2024.",
        range(22, 25): "Considera la simulación del notebook 2 y los datos históricos de la práctica.",
    }
    for interval, description in descriptions.items():
        if number in interval:
            return f"Notebook {notebook_number}. {description}"
    raise ValueError(f"Sin contexto para la pregunta {number}")


def make_item(number, notebook_number, question):
    identifier = f"P3_Q{number:02d}"
    item = ET.Element(tag(QTI, "assessmentItem"), {
        "identifier": identifier,
        "title": f"P3 - Pregunta {number:02d}",
        "adaptive": "false",
        "timeDependent": "false",
    })
    ET.SubElement(item, tag(QTI, "responseDeclaration"), {
        "identifier": "RESPONSE", "cardinality": "single", "baseType": "string",
    })
    score = ET.SubElement(item, tag(QTI, "outcomeDeclaration"), {
        "identifier": "SCORE", "cardinality": "single", "baseType": "float",
    })
    ET.SubElement(ET.SubElement(score, tag(QTI, "defaultValue")), tag(QTI, "value")).text = "0"
    body = ET.SubElement(item, tag(QTI, "itemBody"))
    ET.SubElement(body, tag(QTI, "p")).text = context(number, notebook_number)
    ET.SubElement(body, tag(QTI, "p")).text = f"Pregunta {number:02d}. {question}"
    ET.SubElement(body, tag(QTI, "extendedTextInteraction"), {
        "responseIdentifier": "RESPONSE", "expectedLines": "5",
    })
    return identifier, xml_bytes(item)


def build_package(questions):
    ET.register_namespace("", QTI)
    test = ET.Element(tag(QTI, "assessmentTest"), {
        "identifier": "P3_BANCO", "title": "P3 - Preguntas abiertas",
    })
    part = ET.SubElement(test, tag(QTI, "testPart"), {
        "identifier": "PART_P3", "navigationMode": "nonlinear", "submissionMode": "individual",
    })
    section = ET.SubElement(part, tag(QTI, "assessmentSection"), {
        "identifier": "SECTION_P3", "title": "P3 - Preguntas abiertas", "visible": "true",
    })
    items = []
    for number, notebook_number, question in questions:
        identifier, data = make_item(number, notebook_number, question)
        path = f"items/{identifier}.xml"
        ET.SubElement(section, tag(QTI, "assessmentItemRef"), {
            "identifier": f"REF_{identifier}", "href": f"../{path}",
        })
        items.append((identifier, path, data))
    test_data = xml_bytes(test)

    ET.register_namespace("", CP)
    ET.register_namespace("lom", LOM)
    manifest = ET.Element(tag(CP, "manifest"), {"identifier": "P3_PREGUNTAS_ABIERTAS"})
    metadata = ET.SubElement(manifest, tag(CP, "metadata"))
    ET.SubElement(metadata, tag(CP, "schema")).text = "IMS Content"
    ET.SubElement(metadata, tag(CP, "schemaversion")).text = "1.2.0"
    ET.SubElement(manifest, tag(CP, "organizations"))
    resources = ET.SubElement(manifest, tag(CP, "resources"))
    test_resource = ET.SubElement(resources, tag(CP, "resource"), {
        "identifier": "RES_BANCO", "type": "imsqti_test_xmlv2p1", "href": "tests/banco-p3.xml",
    })
    metadata = ET.SubElement(test_resource, tag(CP, "metadata"))
    lom = ET.SubElement(metadata, tag(LOM, "lom"))
    general = ET.SubElement(lom, tag(LOM, "general"))
    title = ET.SubElement(general, tag(LOM, "title"))
    ET.SubElement(title, tag(LOM, "string"), {"language": "es"}).text = "P3 - Preguntas abiertas"
    ET.SubElement(test_resource, tag(CP, "file"), {"href": "tests/banco-p3.xml"})
    for identifier, _, _ in items:
        ET.SubElement(test_resource, tag(CP, "dependency"), {"identifierref": f"RES_{identifier}"})
    for identifier, path, _ in items:
        resource = ET.SubElement(resources, tag(CP, "resource"), {
            "identifier": f"RES_{identifier}", "type": "imsqti_item_xmlv2p1", "href": path,
        })
        ET.SubElement(resource, tag(CP, "file"), {"href": path})

    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("imsmanifest.xml", xml_bytes(manifest))
        archive.writestr("tests/banco-p3.xml", test_data)
        for _, path, data in items:
            archive.writestr(path, data)


if __name__ == "__main__":
    questions = collect_questions()
    build_package(questions)
    print(f"{OUTPUT}: {len(questions)} preguntas abiertas")
