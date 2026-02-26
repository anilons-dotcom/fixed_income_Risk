"""
RAG (Retrieval-Augmented Generation) pipeline for document retrieval and LLM integration.

Handles document ingestion, embedding, storage, and hybrid retrieval.
"""

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

from langchain.document_loaders import (
    TextLoader,
    PyPDFLoader,
    DirectoryLoader,
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings.base import Embeddings
from langchain.vectorstores.base import VectorStore
from langchain.schema import Document
from langchain.chains import RetrievalQA
from langchain.llms.base import LLM

logger = logging.getLogger(__name__)


@dataclass
class RetrievedDocument:
    """A document chunk retrieved from the RAG system."""
    
    content: str
    source: str
    document_type: str  # 'regulation', 'model-doc', 'config'
    metadata: Dict[str, Any]
    relevance_score: float = 1.0


class DocumentIngester:
    """Ingests and chunks documents for RAG."""
    
    SUPPORTED_EXTENSIONS = {
        ".txt": TextLoader,
        ".pdf": PyPDFLoader,
    }
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        """
        Initialize the document ingester.
        
        Args:
            chunk_size: Size of text chunks in characters
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""],
        )
        self.documents: List[Document] = []
    
    def ingest_directory(
        self,
        directory_path: str,
        document_type: str = "model-doc",
        glob_pattern: str = "**/*.{txt,pdf}",
    ) -> int:
        """
        Ingest all documents from a directory.
        
        Args:
            directory_path: Path to directory containing documents
            document_type: Type of documents ('regulation', 'model-doc', 'config')
            glob_pattern: Glob pattern for files to load
            
        Returns:
            Number of documents ingested
        """
        path = Path(directory_path)
        if not path.exists():
            logger.warning(f"Directory not found: {directory_path}")
            return 0
        
        loader = DirectoryLoader(
            str(path),
            glob=glob_pattern,
            loader_cls=TextLoader,
            silent_errors=True,
        )
        
        docs = loader.load()
        return self.ingest_documents(docs, document_type)
    
    def ingest_file(
        self,
        file_path: str,
        document_type: str = "model-doc",
    ) -> int:
        """
        Ingest a single document file.
        
        Args:
            file_path: Path to document file
            document_type: Type of document
            
        Returns:
            Number of documents ingested
        """
        path = Path(file_path)
        suffix = path.suffix.lower()
        
        if suffix not in self.SUPPORTED_EXTENSIONS:
            logger.warning(f"Unsupported file type: {suffix}")
            return 0
        
        loader_class = self.SUPPORTED_EXTENSIONS[suffix]
        loader = loader_class(file_path)
        docs = loader.load()
        
        return self.ingest_documents(docs, document_type)
    
    def ingest_documents(
        self,
        documents: List[Document],
        document_type: str = "model-doc",
    ) -> int:
        """
        Ingest a list of documents.
        
        Args:
            documents: List of Document objects
            document_type: Type of documents
            
        Returns:
            Number of documents processed
        """
        count = 0
        
        for doc in documents:
            # Split into chunks
            chunks = self.text_splitter.split_documents([doc])
            
            for chunk in chunks:
                # Add metadata
                if "document_type" not in chunk.metadata:
                    chunk.metadata["document_type"] = document_type
                if "source_file" not in chunk.metadata:
                    chunk.metadata["source_file"] = doc.metadata.get("source", "unknown")
                
                self.documents.append(chunk)
                count += 1
        
        logger.info(f"Ingested {count} document chunks of type '{document_type}'")
        return count
    
    def get_documents(self) -> List[Document]:
        """Return all ingested documents."""
        return self.documents
    
    def clear(self) -> None:
        """Clear all ingested documents."""
        self.documents = []


class RAGPipeline:
    """
    Main RAG pipeline combining document ingestion, embedding, and retrieval.
    """
    
    def __init__(
        self,
        embeddings: Embeddings,
        vector_store: VectorStore,
        llm: LLM,
        ingester: Optional[DocumentIngester] = None,
    ):
        """
        Initialize the RAG pipeline.
        
        Args:
            embeddings: Embedding model (e.g., OpenAI embeddings)
            vector_store: Vector store (e.g., Chroma, Pinecone)
            llm: Language model for generation
            ingester: Optional DocumentIngester instance
        """
        self.embeddings = embeddings
        self.vector_store = vector_store
        self.llm = llm
        self.ingester = ingester or DocumentIngester()
        self.qa_chain: Optional[RetrievalQA] = None
    
    async def ingest_documents_async(
        self,
        directory_path: str,
        document_type: str = "model-doc",
    ) -> int:
        """
        Asynchronously ingest documents from a directory.
        
        Args:
            directory_path: Path to documents
            document_type: Type of documents
            
        Returns:
            Number of documents ingested
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self.ingester.ingest_directory, directory_path, document_type
        )
    
    def add_documents(self, documents: List[Document]) -> None:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of Document objects to add
        """
        if not documents:
            logger.warning("No documents to add")
            return
        
        self.vector_store.add_documents(documents)
        logger.info(f"Added {len(documents)} documents to vector store")
    
    def retrieve(
        self,
        query: str,
        k: int = 5,
        document_type_filter: Optional[str] = None,
    ) -> List[RetrievedDocument]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: User query
            k: Number of documents to retrieve
            document_type_filter: Filter by document type (optional)
            
        Returns:
            List of RetrievedDocument objects
        """
        # Simple vector similarity search
        docs = self.vector_store.similarity_search_with_score(query, k=k)
        
        retrieved = []
        for doc, score in docs:
            # Apply document type filter if specified
            if document_type_filter:
                doc_type = doc.metadata.get("document_type", "")
                if doc_type != document_type_filter:
                    continue
            
            retrieved.append(
                RetrievedDocument(
                    content=doc.page_content,
                    source=doc.metadata.get("source_file", "unknown"),
                    document_type=doc.metadata.get("document_type", "unknown"),
                    metadata=doc.metadata,
                    relevance_score=float(score),
                )
            )
        
        return retrieved
    
    async def retrieve_async(
        self,
        query: str,
        k: int = 5,
        document_type_filter: Optional[str] = None,
    ) -> List[RetrievedDocument]:
        """
        Asynchronously retrieve documents.
        
        Args:
            query: User query
            k: Number of documents
            document_type_filter: Filter by document type
            
        Returns:
            List of RetrievedDocument objects
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self.retrieve, query, k, document_type_filter
        )
    
    def query(self, query: str, k: int = 5) -> Dict[str, Any]:
        """
        Answer a query using RAG (retrieve + generate).
        
        Args:
            query: User query
            k: Number of documents to retrieve
            
        Returns:
            Dictionary with 'answer' and 'sources'
        """
        # Retrieve context
        retrieved_docs = self.retrieve(query, k=k)
        
        if not retrieved_docs:
            return {
                "answer": "No relevant documents found for your query.",
                "sources": [],
            }
        
        # Build context from retrieved documents
        context = "\n\n".join([f"[{doc.source}]\n{doc.content}" for doc in retrieved_docs])
        
        # Create prompt with context
        prompt = f"""You are a helpful assistant for a European fixed income risk system.
Use the following documents and market knowledge to answer the question accurately.

CONTEXT:
{context}

QUESTION: {query}

ANSWER:"""
        
        # Get response from LLM
        try:
            response = self.llm(prompt)
        except Exception as e:
            logger.error(f"Error calling LLM: {e}")
            response = "Unable to generate response. Please try again."
        
        return {
            "answer": response,
            "sources": [
                {
                    "content": doc.content[:200],  # First 200 chars
                    "source": doc.source,
                    "type": doc.document_type,
                    "score": doc.relevance_score,
                }
                for doc in retrieved_docs
            ],
        }
    
    async def query_async(self, query: str, k: int = 5) -> Dict[str, Any]:
        """
        Asynchronously answer a query using RAG.
        
        Args:
            query: User query
            k: Number of documents to retrieve
            
        Returns:
            Dictionary with answer and sources
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.query, query, k)
