from docxtpl import DocxTemplate
from docx.opc.exceptions import PackageNotFoundError

def generate_document(template_path, output_path, context):
    """
    Генерирует документ Word, подставляя переменные из словаря context в шаблон.
    """
    try:
        doc = DocxTemplate(template_path)
        doc.render(context)
        doc.save(output_path)
        return True
    except (FileNotFoundError, PackageNotFoundError):
        raise FileNotFoundError(f"Шаблон {template_path} не знайдено.")
    except PermissionError:
        raise PermissionError(f"Немає прав на запис у {output_path}. Можливо, файл відкрито в іншій програмі.")
    except Exception as e:
        raise Exception(f"Помилка при генерації документа: {e}")
