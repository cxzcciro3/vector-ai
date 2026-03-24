from django.db import models

class DocumentChunk(models.Model):
    faiss_id = models.BigAutoField(primary_key=True)
    document_id = models.CharField(max_length=255, db_index=True)
    text = models.TextField()

    class Meta:
        db_table = 'document_chunks'
