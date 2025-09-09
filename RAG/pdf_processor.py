from langchain_text_splitters import CharacterTextSplitter
from unstructured.partition.pdf import partition_pdf


PATH = __file__ + "../" + "uploads" + "/"
# Extract elements from PDF
def extract_pdf_elements(fname):
    """
    Extract images, tables, and chunk text from a PDF file.
    path: File path, which is used to dump images (.jpg)
    fname: File name
    """
    return partition_pdf(
        filename=PATH + fname,
        extract_images_in_pdf=True,
        infer_table_structure=True,
        chunking_strategy="by_title",
        max_characters=4000,
        new_after_n_chars=3800,
        combine_text_under_n_chars=2000,
        image_output_dir_path=PATH,
    )


# Categorize elements by type
def categorize_elements(raw_pdf_elements):
    """
    Categorize extracted elements from a PDF into tables and texts.
    raw_pdf_elements: List of unstructured.documents.elements
    """
    
    category = {
        'category_counts': {
            "table": 0,
            "text": 0,
            "image": 0,
        },

    }

    for element in raw_pdf_elements:
        category = str(type(element))
        if category in category['category_counts']:
            category['category_counts'][category] += 1
        else:
            category['category_counts'][category] = 1
    
    for element in raw_pdf_elements:
        if "unstructured.documents.elements.Table" in str(type(element)):
            category['tables'].append(str(element))
        elif "unstructured.documents.elements.CompositeElement" in str(type(element)):
            category['texts'].append(str(element))
    
    return category
