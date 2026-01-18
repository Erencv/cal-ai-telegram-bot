
## API Usage

### Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{"status": "healthy", "version": "0.1.0"}
```

### Analyze a Meal Image

**With API key authentication (using Authorization header):**

```bash
curl -X POST "http://localhost:8000/v1/analyze" \
  -H "Authorization: Bearer your-api-key" \
  -F "image=@meal.jpg" \
  -F "language=en"
```

**With API key authentication (using X-API-Key header):**

```bash
curl -X POST "http://localhost:8000/v1/analyze" \
  -H "X-API-Key: your-api-key" \
  -F "image=@meal.jpg" \
  -F "language=en"
```

**With optional context:**

```bash
curl -X POST "http://localhost:8000/v1/analyze" \
  -H "Authorization: Bearer your-api-key" \
  -F "image=@meal.jpg" \
  -F "language=en" \
  -F "context=This is my lunch, homemade"
```

### Form Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| image | file | Yes | - | Meal image (JPEG, PNG, WebP, GIF) |
| language | string | No | en | Language code: `en` or `tr` |
| context | string | No | null | Additional context about the meal |

### Response Types

**Successful Analysis (high confidence):**

```json
{
  "analysis_id": "uuid",
  "foods": [
    {
      "name": "Grilled Salmon",
      "portion_description": "1 fillet",
      "portion_grams": 170.0,
      "calories": 367,
      "protein_grams": 34.0,
      "carbs_grams": 0.0,
      "fat_grams": 22.0,
      "confidence": 0.92,
      "alternatives": []
    }
  ],
  "overall_confidence": 0.92,
  "notes": "Fresh grilled salmon with visible grill marks",
  "total_calories": 367,
  "total_protein_grams": 34.0,
  "total_carbs_grams": 0.0,
  "total_fat_grams": 22.0
}
```

**Pending Clarification (low confidence):**

```json
{
  "analysis_id": "uuid",
  "questions": [
    {
      "question_id": "q-uuid",
      "question": "Is this white or brown rice?",
      "food_reference": "Rice",
      "options": ["White Rice", "Brown Rice", "Wild Rice"]
    }
  ],
  "partial_analysis": {
    "foods": [...],
    "overall_confidence": 0.5,
    "notes": null
  }
}
```

### Submit Clarification Answers

When you receive a `PendingClarification` response, submit answers:

```bash
curl -X POST "http://localhost:8000/v1/analyze/{analysis_id}/clarify" \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "answers": [
      {"question_id": "q-uuid", "answer": "Brown Rice"}
    ]
  }'
```

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_models.py
```

## Troubleshooting

### "Invalid or missing API key"

Make sure you're using the correct header format:
- `Authorization: Bearer your-key` (note the space after Bearer)
- Or `X-API-Key: your-key`

### "Field required: openai_api_key"

Set the `OPENAI_API_KEY` in your `.env` file or environment.

### Image validation errors

Supported formats: JPEG, PNG, WebP, GIF
Maximum size: 20MB
