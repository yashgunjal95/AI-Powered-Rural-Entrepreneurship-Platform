#vectorstore.py
"""
Vector store module for ingesting and searching government schemes, mentors, and marketplace templates.
Uses HuggingFace embeddings and ChromaDB for vector storage with multiple collections.
"""

import json
import os
from typing import List, Dict, Any
import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv()

# Configuration
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_SCHEMES = "schemes"
COLLECTION_MENTORS = "mentors"
COLLECTION_MARKETPLACE = "marketplace"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Global client to maintain persistence
_chroma_client = None
_embedding_model = None


def get_embedding_model() -> HuggingFaceEmbeddings:
    """Lazy load the HuggingFace embeddings model."""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return _embedding_model


def get_chroma_client() -> chromadb.Client:
    """Get or create ChromaDB persistent client."""
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    return _chroma_client


def ingest_schemes(schemes_file: str = "data/schemes.json") -> None:
    """Ingest schemes from JSON file into ChromaDB."""
    with open(schemes_file, 'r', encoding='utf-8') as f:
        schemes = json.load(f)
    
    print(f"Loading {len(schemes)} schemes from {schemes_file}...")
    
    client = get_chroma_client()
    
    try:
        client.delete_collection(name=COLLECTION_SCHEMES)
    except:
        pass
    
    collection = client.create_collection(name=COLLECTION_SCHEMES)
    embeddings_model = get_embedding_model()
    
    documents = []
    metadatas = []
    ids = []
    
    for scheme in schemes:
        doc_text = f"{scheme['title']}. {scheme['description']} Target: {scheme['target_audience']}"
        documents.append(doc_text)
        
        metadatas.append({
            "title": scheme["title"],
            "target_audience": scheme["target_audience"],
            "min_budget": str(scheme["min_budget"]),
            "max_budget": str(scheme["max_budget"]),
            "link": scheme["link"]
        })
        
        ids.append(scheme["id"])
    
    print("Generating embeddings...")
    embeddings = embeddings_model.embed_documents(documents)
    
    collection.add(
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )
    
    print(f"✓ Successfully ingested {len(schemes)} schemes into ChromaDB")


def ingest_mentors(mentors_file: str = "data/mentors.json") -> None:
    """Ingest mentors from JSON file into ChromaDB."""
    with open(mentors_file, 'r', encoding='utf-8') as f:
        mentors = json.load(f)
    
    print(f"Loading {len(mentors)} mentors from {mentors_file}...")
    
    client = get_chroma_client()
    
    try:
        client.delete_collection(name=COLLECTION_MENTORS)
    except:
        pass
    
    collection = client.create_collection(name=COLLECTION_MENTORS)
    embeddings_model = get_embedding_model()
    
    documents = []
    metadatas = []
    ids = []
    
    for mentor in mentors:
        # Create rich text for embedding
        doc_text = f"{mentor['name']}. Expertise: {', '.join(mentor['expertise'])}. "
        doc_text += f"Mentorship areas: {', '.join(mentor['mentorship_areas'])}. "
        doc_text += f"Target: {', '.join(mentor['target_entrepreneurs'])}. "
        doc_text += f"Success: {mentor['success_stories']}"
        documents.append(doc_text)
        
        metadatas.append({
            "name": mentor["name"],
            "location": mentor["location"],
            "experience_years": str(mentor["experience_years"]),
            "languages": ",".join(mentor["language"]),
            "availability": mentor["availability"],
            "contact_preference": mentor["contact_preference"]
        })
        
        ids.append(mentor["id"])
    
    print("Generating embeddings...")
    embeddings = embeddings_model.embed_documents(documents)
    
    collection.add(
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )
    
    print(f"✓ Successfully ingested {len(mentors)} mentors into ChromaDB")


def ingest_marketplace_templates(templates_file: str = "data/marketplace_templates.json") -> None:
    """Ingest marketplace templates from JSON file into ChromaDB."""
    with open(templates_file, 'r', encoding='utf-8') as f:
        templates = json.load(f)
    
    print(f"Loading {len(templates)} marketplace templates from {templates_file}...")
    
    client = get_chroma_client()
    
    try:
        client.delete_collection(name=COLLECTION_MARKETPLACE)
    except:
        pass
    
    collection = client.create_collection(name=COLLECTION_MARKETPLACE)
    embeddings_model = get_embedding_model()
    
    documents = []
    metadatas = []
    ids = []
    
    for template in templates:
        doc_text = f"{template['platform']} - {template['category']}. {template['template_name']}. "
        doc_text += f"Guide: {template['integration_guide']}"
        documents.append(doc_text)
        
        metadatas.append({
            "platform": template["platform"],
            "category": template["category"],
            "template_name": template["template_name"]
        })
        
        ids.append(template["id"])
    
    print("Generating embeddings...")
    embeddings = embeddings_model.embed_documents(documents)
    
    collection.add(
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )
    
    print(f"✓ Successfully ingested {len(templates)} marketplace templates into ChromaDB")


def search_schemes(query: str, k: int = 3) -> List[Dict[str, Any]]:
    """Search for relevant schemes based on user query."""
    client = get_chroma_client()
    
    try:
        collection = client.get_collection(name=COLLECTION_SCHEMES)
    except Exception as e:
        print(f"⚠ Collection not found: {str(e)}")
        return []
    
    embeddings_model = get_embedding_model()
    query_embedding = embeddings_model.embed_query(query)
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )
    
    matched_schemes = []
    if results['ids'] and len(results['ids'][0]) > 0:
        for i in range(len(results['ids'][0])):
            scheme = {
                "id": results['ids'][0][i],
                "title": results['metadatas'][0][i]['title'],
                "target_audience": results['metadatas'][0][i]['target_audience'],
                "min_budget": int(results['metadatas'][0][i]['min_budget']),
                "max_budget": int(results['metadatas'][0][i]['max_budget']),
                "link": results['metadatas'][0][i]['link'],
                "description": results['documents'][0][i],
                "relevance_score": 1 - results['distances'][0][i]
            }
            matched_schemes.append(scheme)
    
    return matched_schemes


def search_mentors(query: str, k: int = 3) -> List[Dict[str, Any]]:
    """Search for relevant mentors based on user profile and needs."""
    client = get_chroma_client()
    
    try:
        collection = client.get_collection(name=COLLECTION_MENTORS)
    except Exception as e:
        print(f"⚠ Mentors collection not found: {str(e)}")
        return []
    
    embeddings_model = get_embedding_model()
    query_embedding = embeddings_model.embed_query(query)
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )
    
    matched_mentors = []
    if results['ids'] and len(results['ids'][0]) > 0:
        for i in range(len(results['ids'][0])):
            mentor = {
                "id": results['ids'][0][i],
                "name": results['metadatas'][0][i]['name'],
                "location": results['metadatas'][0][i]['location'],
                "experience_years": int(results['metadatas'][0][i]['experience_years']),
                "languages": results['metadatas'][0][i]['languages'].split(','),
                "availability": results['metadatas'][0][i]['availability'],
                "contact_preference": results['metadatas'][0][i]['contact_preference'],
                "profile": results['documents'][0][i],
                "match_score": 1 - results['distances'][0][i]
            }
            matched_mentors.append(mentor)
    
    return matched_mentors


def search_marketplace_templates(query: str, k: int = 2) -> List[Dict[str, Any]]:
    """Search for relevant marketplace templates based on business type."""
    client = get_chroma_client()
    
    try:
        collection = client.get_collection(name=COLLECTION_MARKETPLACE)
    except Exception as e:
        print(f"⚠ Marketplace collection not found: {str(e)}")
        return []
    
    embeddings_model = get_embedding_model()
    query_embedding = embeddings_model.embed_query(query)
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )
    
    matched_templates = []
    if results['ids'] and len(results['ids'][0]) > 0:
        for i in range(len(results['ids'][0])):
            template = {
                "id": results['ids'][0][i],
                "platform": results['metadatas'][0][i]['platform'],
                "category": results['metadatas'][0][i]['category'],
                "template_name": results['metadatas'][0][i]['template_name'],
                "description": results['documents'][0][i],
                "match_score": 1 - results['distances'][0][i]
            }
            matched_templates.append(template)
    
    return matched_templates


if __name__ == "__main__":
    # Ingest all data
    print("Ingesting all data sources...\n")
    ingest_schemes()
    ingest_mentors()
    ingest_marketplace_templates()
    
    print("\n✓ All data ingested successfully!")