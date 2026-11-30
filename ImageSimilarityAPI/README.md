# Fashion Advertising and Image API

FastAPI service for image similarity and product advertisement generation.

## Installation

```powershell
cd D:\Ai-yalla-shop\ImageSimilarityAPI
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GROQ_API_KEY` in `.env`. Groq analyzes the uploaded product image and generates the advertising
prompt; Pillow then creates the advertisement locally while retaining the original product image.
The configured Groq model is `qwen/qwen3.8-27b`. No Hugging Face token or image-generation provider is used.

## Run

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Swagger UI: `http://localhost:8000/docs`

## Generate an advertisement

```powershell
curl.exe -X POST "http://localhost:8000/api/v1/advertisements/generate" ^
  -F "image=@test_image.jpg" ^
  -F "category=Women's Clothing" ^
  -F "gender=female" ^
  -F "brand_identity={\"primary_color\":\"#111111\",\"secondary_color\":\"#FFFFFF\",\"preferred_visual_style\":\"clean premium fashion\"}" ^
  -F "upscale=false"
```

The response contains a temporary/static URL in `data.advertisement_image`, Groq analysis attributes,
the dynamic prompt, provider steps, category discrepancy information, and warnings.

## Image generation limitations

Groq's configured model analyzes the image and returns text, not image pixels. The advertisement image is
therefore composed locally with Pillow: it uses a styled background, product image, and supplied product
and category labels. It does not generate a new scene, remove the source background, or perform AI upscaling.
The `upscale` option is retained for API compatibility; when enabled, the response includes a warning that
upscaling was skipped.
- Generated output is stored locally in `ADVERTISEMENT_OUTPUT_DIR`; configure and serve durable object
  storage in production.
