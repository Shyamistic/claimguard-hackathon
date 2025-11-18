#
# This is your new `seed_qdrant.py`
#
import uuid
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer

# --- Configuration ---
COLLECTION_NAME = "claims_precedent"
# Use a fast, local embedding model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
# Connect to your local Docker container
qdrant_client = QdrantClient(host="localhost", port=6333)

# --- Synthetic Data (Your "Historical Precedents") ---
synthetic_claims = [
    {
        "case_id": "F-091",
        "outcome": "fraud",
        "summary": "Staged rear-end collision, $15k amount, claimant alleges date one day after report.",
        "tags": ["fraud", "collision", "high_value", "inconsistent_dates"]
    },
    {
        "case_id": "A-552",
        "outcome": "approved",
        "summary": "Legitimate claim, $14.5k amount for multi-car accident.",
        "tags": ["approved", "collision", "high_value"]
    },
    {
        "case_id": "F-102",
        "outcome": "fraud",
        "summary": "Claimant's audio statement inconsistent with police report on incident date. Staged slip and fall.",
        "tags": ["fraud", "injury", "inconsistent_dates"]
    },
    {
        "case_id": "A-730",
        "outcome": "approved",
        "summary": "Standard water damage claim, $2,500. All documents consistent.",
        "tags": ["approved", "property", "low_value"]
    },
    {
        "case_id": "F-115",
        "outcome": "fraud",
        "summary": "Claimant provided photos of pre-existing damage. Vehicle photos timestamped 3 days before incident date.",
        "tags": ["fraud", "collision", "false_evidence"]
    }
]

def seed():
    """Connects to Qdrant, creates a collection, and uploads the synthetic data."""
    
    # 1. (Re)create the Collection
    qdrant_client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=embedding_model.get_sentence_embedding_dimension(),  # 384 for all-MiniLM-L6-v2
            distance=models.Distance.COSINE
        ),
    )
    print(f"Collection '{COLLECTION_NAME}' created successfully.")

    # 2. Generate Embeddings and Prepare Points for Upload
    points_to_upload = []
    for claim in synthetic_claims:
        vector = embedding_model.encode(claim['summary']).tolist()
        
        points_to_upload.append(
            models.PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload=claim
            )
        )
    
    # 4. Upload to Qdrant
    qdrant_client.upsert(
        collection_name=COLLECTION_NAME,
        wait=True,
        points=points_to_upload
    )
    
    print(f"Successfully uploaded {len(points_to_upload)} points to Qdrant.")
    print("--- Qdrant Seeding Complete! ---")


# --- Run the script ---
if __name__ == "__main__":
    seed()