from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import IndexRequestSerializer, SearchRequestSerializer
from .permissions import APIKeyPermission
from services.chunking import chunk_text
from services.vector_store import vector_store

class IndexView(APIView):
    permission_classes = [APIKeyPermission]
    
    def post(self, request):
        serializer = IndexRequestSerializer(data=request.data)
        if serializer.is_valid():
            document_id = serializer.validated_data['documentId']
            text = serializer.validated_data['text']
            
            # Chunk the text
            chunks = chunk_text(text)
            
            # Remove existing document first to ensure idempotent behavior
            vector_store.delete_document(document_id)
            
            # Add to FAISS and DB
            vector_store.add_chunks(document_id, chunks)
            
            return Response({"status": "indexed", "documentId": document_id}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class SearchView(APIView):
    permission_classes = [APIKeyPermission]
    
    def post(self, request):
        serializer = SearchRequestSerializer(data=request.data)
        if serializer.is_valid():
            query = serializer.validated_data['query']
            top_k = serializer.validated_data.get('topK', 10)
            
            results = vector_store.search(query, top_k)
            return Response(results, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class DocumentView(APIView):
    permission_classes = [APIKeyPermission]
    
    def delete(self, request, document_id):
        vector_store.delete_document(document_id)
        return Response({"status": "deleted", "documentId": document_id}, status=status.HTTP_200_OK)
