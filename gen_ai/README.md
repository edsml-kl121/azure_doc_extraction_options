# Image Analysis with GPT-4 Vision and Structured Output

This script analyzes images using Azure OpenAI's GPT-4 Vision model with managed identity authentication and returns structured output using Pydantic models.

## Features

- 🖼️ **Image Understanding**: Analyzes images to extract comprehensive information
- 📊 **Structured Output**: Returns data in well-defined Pydantic models
- 🔐 **Managed Identity**: Uses DefaultAzureCredential (no API keys needed)
- 📝 **Document Extraction**: Extracts text, fields, and metadata from document images
- 🎨 **Visual Analysis**: Detects objects, colors, and scene types
- 💾 **JSON Export**: Saves results in structured JSON format

## Structured Output Schema

The script returns an `ImageAnalysisResult` with the following fields:

```python
class ImageAnalysisResult(BaseModel):
    image_description: str           # Overall description
    document_type: Optional[str]      # Type of document (receipt, invoice, etc.)
    detected_objects: List[DetectedObject]  # Objects with confidence scores
    extracted_text: List[ExtractedText]     # Text with location context
    document_fields: List[DocumentField]    # Key-value pairs from documents
    colors: List[str]                # Dominant colors
    scene_type: Optional[str]        # Indoor, outdoor, document, etc.
    estimated_quality: str           # Quality assessment
    analysis_timestamp: str          # When analysis was performed
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Add to your `.env` file in the project root:

```env
# REQUIRED: Your Azure OpenAI endpoint
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/

# REQUIRED: Your GPT-4 vision deployment name
AZURE_OPENAI_DEPLOYMENT=gpt-4

# Optional: API version (defaults to 2024-08-01-preview, required for structured output)
# AZURE_OPENAI_API_VERSION=2024-08-01-preview

# Optional: Path to image file (defaults to "image.png")
# IMAGE_PATH=image.png
```

### 3. Authentication

**Managed Identity (DefaultAzureCredential)**
- No API key needed
- Uses Azure AD authentication automatically
- Make sure you're logged in: `az login`
- Supports multiple credential types: Azure CLI, Managed Identity, Environment Variables, etc.

**Get your Azure OpenAI endpoint:**
1. Go to Azure Portal
2. Navigate to your Azure OpenAI resource
3. Go to "Keys and Endpoint"
4. Copy the "Endpoint" value (e.g., https://your-resource.openai.azure.com/)
5. Note your GPT-4 vision deployment name

## Usage

### Basic Usage

```bash
python image_analysis_structured.py
```

This will:
1. Load the image specified in `.env` (defaults to `image.png`)
2. Send it to GPT-4o Vision for analysis
3. Return structured output with comprehensive information
4. Save results to `image_analysis_structured_YYYYMMDD_HHMMSS.json`
5. Print a formatted summary to the console

### Programmatic Usage

```python
from image_analysis_structured import ImageAnalysisClient, Config

# Create configuration
config = Config(
    azure_openai_endpoint="https://your-resource.openai.azure.com/",
    deployment_name="gpt-4",
    image_path="your_image.png"
)

# Create client (uses managed identity automatically)
client = ImageAnalysisClient(config)

# Analyze image
result = client.analyze_image()

# Access structured data
print(f"Description: {result.image_description}")
print(f"Document Type: {result.document_type}")

for field in result.document_fields:
    print(f"{field.field_name}: {field.field_value} ({field.confidence:.1%})")

# Save results
client.analyze_and_save(output_path="my_results.json")
```

## Example Output

### Console Output
```
🚀 Starting Image Analysis with GPT-4 Vision
📍 Endpoint: https://your-resource.openai.azure.com/
🤖 Model: gpt-4
🔐 Auth: Managed Identity (DefaultAzureCredential)

📷 Analyzing image: image.png
🤖 Sending request to gpt-4...
✅ Analysis complete!
💾 Results saved to: image_analysis_structured_20260223_154530.json

============================================================
🖼️  IMAGE ANALYSIS RESULTS (STRUCTURED OUTPUT)
============================================================

📝 Description: A receipt from Contoso pharmacy showing various items...
🎬 Scene Type: document
⭐ Quality: good
📄 Document Type: receipt

🎨 Dominant Colors: white, black, red

🔍 Detected Objects (5):
  • Receipt: 98.0% (at center)
  • Logo: 95.0% (at top)
  • Barcode: 92.0% (at bottom)

📝 Extracted Text (15):
  • Contoso [header] at top
  • Phone: 123-456-7890 [contact] at top
  • Total: $104.40 [financial] at bottom

📊 Document Fields (8):
  • Merchant Name: Contoso (confidence: 98.0%)
  • Total Amount: 104.40 (confidence: 95.0%)
  • Tax Amount: 9.40 (confidence: 93.0%)
  • Purchase Date: 2023-06-10 (confidence: 97.0%)

⏰ Analysis Timestamp: 2026-02-23T15:45:30.123456
============================================================
```

### JSON Output
```json
{
  "image_description": "A receipt from Contoso pharmacy...",
  "document_type": "receipt",
  "detected_objects": [
    {
      "name": "Receipt",
      "confidence": 0.98,
      "location": "center"
    }
  ],
  "extracted_text": [
    {
      "content": "Contoso",
      "location": "top",
      "text_type": "header"
    }
  ],
  "document_fields": [
    {
      "field_name": "Merchant Name",
      "field_value": "Contoso",
      "confidence": 0.98
    }
  ],
  "colors": ["white", "black", "red"],
  "scene_type": "document",
  "estimated_quality": "good",
  "analysis_timestamp": "2026-02-23T15:45:30.123456"
}
```

## Use Cases

- 📄 **Document Processing**: Extract structured data from receipts, invoices, forms
- 🏷️ **Product Analysis**: Identify products, labels, and packaging information
- 🎨 **Creative Analysis**: Understand visual composition, colors, and design elements
- 📸 **Photo Understanding**: Describe scenes, detect objects, and analyze quality
- 🔍 **Data Extraction**: Pull specific fields and values from document images

## Model Requirements

- **GPT-4** or **GPT-4 Turbo** with vision capabilities
- **GPT-4o** (recommended for best performance)
- Deployed in your Azure OpenAI resource
- Supports structured JSON output via `beta.chat.completions.parse`

## Troubleshooting

### "AZURE_OPENAI_ENDPOINT not set"
- Add `AZURE_OPENAI_ENDPOINT` to your `.env` file
- Get value from Azure Portal → Your OpenAI resource → Keys and Endpoint

### "Failed to acquire token"
- Make sure you're logged in: `az login`
- DefaultAzureCredential will try multiple authentication methods
- Check that your Azure account has access to the OpenAI resource

### "Resource not found (404)"
- Verify your `AZURE_OPENAI_DEPLOYMENT` name matches your actual deployment
- Check that the deployment exists in Azure Portal
- Ensure the deployment supports vision (GPT-4, GPT-4-Turbo, or GPT-4o)

### "Image file not found"
- Ensure `image.png` exists in the `gen_ai` directory
- Or set `IMAGE_PATH` in `.env` to your image file

## Advanced Configuration

Customize the analysis by modifying `Config`:

```python
config = Config(
    azure_openai_endpoint="https://your-resource.openai.azure.com/",
    deployment_name="gpt-4",
    api_version="2024-08-01-preview",  # Required for structured output
    max_tokens=4000,        # Maximum response length
    temperature=0.7,        # Creativity (0.0 = deterministic, 1.0 = creative)
    image_path="your_image.png"
)
```

## Azure OpenAI with Structured Output

This implementation uses Azure OpenAI's `beta.chat.completions.parse` API with Pydantic models for reliable structured output:
- Automatic JSON schema generation from Pydantic models
- Direct parsing into type-safe Python objects
- Better reliability than prompt-based JSON generation
- Managed identity support for secure authentication
