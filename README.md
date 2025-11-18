# ---------------------------------------------------
# OPUS-DEPLOYABLE WORKFLOW (WORKFLOW.YAML)
# This logic is 1:1 with our production Python code.
# ---------------------------------------------------

# 1. TRIGGER: API Call (Receives job_id, file_inputs list)
trigger:
  type: api
  inputs:
    job_id: string
    file_inputs: list

nodes:
  # 2. PROCESS FILES (Python Node)
  - id: process_files
    type: python_code
    script: |
      # This node runs our 'process_files_to_text' function
      # using Tesseract and pdf2image to OCR all files.
      text = process_files_to_text(trigger.inputs.file_inputs)
      return {"full_ocr_text": text}

  # 3. EXTRACT DATA (LLM Node)
  - id: extract_data
    type: llm_call
    provider: gemini
    model: models/gemini-2.5-flash
    prompt: |
      Extract structured JSON from this OCR text:
      {nodes.process_files.output.full_ocr_text}
      ... (schema) ...
    output:
      type: json
      variable: extracted_data

  # 4. GET PRECEDENTS (Python Node)
  - id: get_precedents
    type: python_code
    script: |
      # This node runs our local embedding and Qdrant search
      model = SentenceTransformer('all-MiniLM-L6-v2')
      qc = QdrantClient(host="localhost", port=6333)
      vector = model.encode(nodes.extract_data.output.summary).tolist()
      results = qc.search(collection_name='claims_precedent', query_vector=vector, limit=3)
      return {"precedents": results}

  # 5. SCORE RISK (LLM Node)
  - id: score_risk
    type: llm_call
    provider: gemini
    model: models/gemini-2.5-flash
    prompt: |
      Analyze risk. Today is 18 Nov 2025.
      Input Data: {nodes.extract_data.output}
      Precedents: {nodes.get_precedents.output.precedents}
      ... (schema) ...
    output:
      type: json
      variable: risk_data

  # 6. ASSEMBLE & DELIVER (Python + HTTP Nodes)
  - id: assemble_artifact
    type: python_code
    script: |
      # This node assembles the final JSON artifact
      final_json = {
        "claim_id": trigger.inputs.job_id,
        **nodes.extract_data.output,
        **nodes.score_risk.output,
        "qdrant_matches": nodes.get_precedents.output.precedents,
        "audit": { ... }
      }
      return final_json
  
  # 7. NOTIFY BACKEND (HTTP Node)
  - id: notify_backend
    type: http_request
    method: POST
    url: "http://[your_server_ip]:8000/api/update-result"
    body: "{nodes.assemble_artifact.output}"