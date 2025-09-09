'''
# Multimodal RAG System

## **Objective**

Build a RAG system that processes multimodal documents (text, images, tables) and provides accurate retrieval-augmented responses.

## **Core Requirements**


### **1. Multimodal Processing**

- **Documents**: PDF, DOCX, HTML support
- **Images**: Extract, describe, and embed visual content
- **Tables**: Parse structure, maintain relationships
- **Text**: Chunk and process textual content

### **2. Vector Database**

- Store multimodal embeddings
- Support semantic search across content types
- Maintain metadata and source attribution

### **3. RAG Pipeline**

- **Ingestion**: Upload → Extract → Embed → Index
- **Retrieval**: Query → Search → Rank → Context
- **Generation**: Retrieved context → LLM → Response with citations



## **Evaluation Criteria**

**Functionality**

- Accurate multimodal content extraction
- Effective RAG responses with proper citations


'''
import os
from pathlib import Path
from typing import Any
from pydantic import BaseModel
from unstructured.partition.pdf import partition_pdf

from unstructured.partition.html import partition_html
from unstructured.partition.docx import partition_docx

class Element(BaseModel):
    type: str
    text: Any


class DocumentProcessor(BaseModel):
   
    def process_html(self, file: str) -> Any:
        return partition_html(file)
    
    def process_docx(self, file: str) -> Any:
        return partition_docx(file)
async def process_pdf(file: str) -> Any:
    try:
        path = __file__ + "../" + "uploads" + "/" + file
        image_output_dir_path = __file__ + "../" + "uploads" + "/" + file + "_images"
        raw_pdf_elements = await partition_pdf(
            filename=path,
            # Using pdf format to find embedded image blocks
            extract_images_in_pdf=True,
            # Use layout model (YOLOX) to get bounding boxes (for tables) and find titles
            # Titles are any sub-section of the document
            infer_table_structure=True,
            # Post processing to aggregate text once we have the title
            chunking_strategy="by_title",
            # Chunking params to aggregate text blocks
            # Attempt to create a new chunk 3800 chars
            # Attempt to keep chunks > 2000 chars
            # Hard max on chunks
            max_characters=4000,
            new_after_n_chars=3800,
            combine_text_under_n_chars=2000,
            image_output_dir_path=image_output_dir_path,
        )

        # Create a dictionary to store counts of each type
        category_counts = {}

        for element in raw_pdf_elements:
            category = str(type(element))
            if category in category_counts:
                category_counts[category] += 1
            else:
                category_counts[category] = 1

        # Unique_categories will have unique elements
        unique_categories = set(category_counts.keys())


        # Categorize by type
        categorized_elements = []
        for element in raw_pdf_elements:
            if "unstructured.documents.elements.Table" in str(type(element)):
                categorized_elements.append(Element(type="table", text=str(element)))
            elif "unstructured.documents.elements.CompositeElement" in str(type(element)):
                categorized_elements.append(Element(type="text", text=str(element)))

        # Tables
        table_elements = [e for e in categorized_elements if e.type == "table"]
        print(len(table_elements))

        # Text
        text_elements = [e for e in categorized_elements if e.type == "text"]
        print(len(text_elements))

        return {
            "table_elements": table_elements,
            "text_elements": text_elements,
            "unique_categories": unique_categories,
        }
    except Exception as e:
        return {
            "error": str(e)
        }
