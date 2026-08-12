Day 16 — Enterprise RAG Engine

Objective

Build the ingestion and chunking stage for heterogeneous enterprise documents.

Completed Requirements

PDF ingestion with PyPDF and PDFPlumber

PDF table/image inspection

DOCX ingestion with python-docx

Plain TXT ingestion stage

OCR for image-based content using pytesseract

Specialized OCR/document tools noted for difficult tables: PaddleOCR, Qianfan-OCR, Docling

Fixed-size chunking

Token-based chunking

Recursive chunking

Semantic boundary-based chunking

Hierarchical chunking

Rich chunk metadata and integrity verification

Documentation of chunk-size and overlap trade-offs

Pipeline

Raw Documents
      ↓
Ingestion
      ↓
Processed / Canonical Data
      ↓
Chunking
 ┌────┼────┬───────┬────────────┐
Fixed Token Recursive Semantic Hierarchical
      ↓
Metadata-preserved Chunks

OCR Note

pytesseract works on images, so image-based DOCX/PDF content must first be extracted or rendered as images. OCR may not preserve complex table/layout structure. A robust pipeline can use PaddleOCR/Qianfan-OCR/Docling followed by an LLM pass for correction and structuring.

Scope

Day 16 ends at ingestion, OCR, chunking, metadata integrity, and chunking trade-offs. Embedding and retrieval are later stages.