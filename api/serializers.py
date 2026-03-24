from rest_framework import serializers

class IndexRequestSerializer(serializers.Serializer):
    documentId = serializers.CharField(max_length=255)
    text = serializers.CharField()

class SearchRequestSerializer(serializers.Serializer):
    query = serializers.CharField()
    topK = serializers.IntegerField(default=10, min_value=1, max_value=100, required=False)
