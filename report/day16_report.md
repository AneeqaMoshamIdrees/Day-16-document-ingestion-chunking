DAY 16 — COMPLETION REPORT
Enterprise RAG Engine

OBJECTIVE
Build a robust ingestion and chunking stage for heterogeneous documents.

INGESTION
PDF: PyPDF native extraction was compared with PDFPlumber; PDFPlumber also supports table and image-object inspection.
DOCX: python-docx was used for document/paragraph extraction.
TXT: plain text enters the processed/canonical stage.
OCR: image-based content is extracted as images and processed with pytesseract/Pillow.

OCR LIMITATION
OCR should not be treated as a perfect table/layout extractor. Difficult image-based tables may require PaddleOCR, Qianfan-OCR, or Docling, followed by an LLM correction/structuring pass.

CHUNKING
1. Fixed-size — fixed character windows with overlap.
2. Token-based — tokenizer-aware chunks.
3. Recursive — prioritizes natural text boundaries.
4. Semantic — current chunking-stage heuristic for local topic continuity; no embedding model introduced.
5. Hierarchical — preserves section structure and section metadata.

METADATA
Chunks preserve source, chunk index, section heading where available, document type, and page number where applicable. DOCX page number can be null.

TRADE-OFFS
Smaller chunks improve local precision but reduce context. Larger chunks preserve context but can add noise. Overlap preserves boundary information but increases duplication. Semantic and hierarchical approaches can improve coherence and traceability.

REQUIREMENT CHECK
[✓] PDF ingestion comparison
[✓] DOCX ingestion
[✓] TXT ingestion stage
[✓] OCR pipeline
[✓] Five chunking strategies
[✓] Chunk metadata
[✓] Chunking trade-off documentation
[✓] Metadata integrity focus

LIBRARIES
pypdf, pdfplumber, python-docx, pytesseract, Pillow, tiktoken, langchain-text-splitters

SCOPE
Day 16 covers ingestion, OCR, chunking, metadata, and chunking trade-offs. Embeddings/vector retrieval are later stages.