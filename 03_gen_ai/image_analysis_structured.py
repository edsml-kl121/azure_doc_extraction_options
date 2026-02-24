#!/usr/bin/env python3
"""
Image Analysis with GPT-4.1 Vision and Structured Output
Uses Azure OpenAI with managed identity for image understanding with Pydantic-based structured output.
"""

import os
import base64
import json
from pathlib import Path
from typing import Optional, List
from dataclasses import dataclass
from datetime import datetime

from dotenv import load_dotenv, find_dotenv
from pydantic import BaseModel, Field
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider


# ============================================================
# STRUCTURED OUTPUT MODELS
# ============================================================

class DetectedObject(BaseModel):
    """Represents an object detected in the image."""
    name: str = Field(description="Name or description of the object")
    confidence: float = Field(description="Confidence score between 0 and 1", ge=0, le=1)
    location: Optional[str] = Field(default=None, description="Location or position in the image")


class ExtractedText(BaseModel):
    """Represents text extracted from the image."""
    content: str = Field(description="The extracted text content")
    location: Optional[str] = Field(default=None, description="Location or context of the text")
    text_type: Optional[str] = Field(default=None, description="Type of text (e.g., header, body, caption)")


class DocumentField(BaseModel):
    """Represents a key-value pair extracted from a document image."""
    field_name: str = Field(description="Name of the field")
    field_value: str = Field(description="Value of the field")
    confidence: float = Field(description="Confidence score", ge=0, le=1)


class ImageAnalysisResult(BaseModel):
    """Complete structured output from image analysis."""
    image_description: str = Field(description="Overall description of the image")
    document_type: Optional[str] = Field(default=None, description="Type of document if applicable (e.g., receipt, invoice, form)")
    detected_objects: List[DetectedObject] = Field(default_factory=list, description="Objects detected in the image")
    extracted_text: List[ExtractedText] = Field(default_factory=list, description="Text extracted from the image")
    document_fields: List[DocumentField] = Field(default_factory=list, description="Key-value pairs if this is a document")
    colors: List[str] = Field(default_factory=list, description="Dominant colors in the image")
    scene_type: Optional[str] = Field(default=None, description="Type of scene (e.g., indoor, outdoor, document, product)")
    estimated_quality: str = Field(description="Quality assessment (poor, fair, good, excellent)")
    analysis_timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="When the analysis was performed")


# ============================================================
# CONFIGURATION
# ============================================================

@dataclass
class Config:
    """Configuration for Azure OpenAI image analysis with managed identity."""
    azure_openai_endpoint: str
    deployment_name: str = "gpt-4"
    api_version: str = "2024-08-01-preview"
    image_path: str = "image.png"
    max_tokens: int = 4000
    temperature: float = 0.7
    
    def __post_init__(self):
        """Validate configuration."""
        if not self.azure_openai_endpoint:
            raise ValueError("azure_openai_endpoint must be provided")


# ============================================================
# IMAGE ANALYSIS CLIENT
# ============================================================

class ImageAnalysisClient:
    """Client for analyzing images using GPT-4 Vision with structured output via Azure OpenAI."""
    
    def __init__(self, config: Config):
        """Initialize the client with configuration."""
        self.config = config
        self.client = self._create_client()
    
    def _create_client(self) -> AzureOpenAI:
        """Create Azure OpenAI client with managed identity authentication."""
        print("🔐 Using Managed Identity (DefaultAzureCredential)...")
        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(),
            "https://cognitiveservices.azure.com/.default"
        )
        return AzureOpenAI(
            azure_endpoint=self.config.azure_openai_endpoint,
            api_version=self.config.api_version,
            azure_ad_token_provider=token_provider,
        )
    
    def _encode_image(self, image_path: str) -> str:
        """Encode image to base64 string."""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def analyze_image(self, image_path: Optional[str] = None) -> ImageAnalysisResult:
        """
        Analyze an image and return structured output.
        
        Args:
            image_path: Path to the image file. If None, uses config.image_path
            
        Returns:
            ImageAnalysisResult with structured analysis data
        """
        if image_path is None:
            image_path = self.config.image_path
        
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        print(f"📷 Analyzing image: {image_path}")
        
        # Encode image to base64
        base64_image = self._encode_image(image_path)
        
        # Get the Pydantic schema for structured output
        schema = ImageAnalysisResult.model_json_schema()
        
        # Create the system prompt for structured output
        system_prompt = f"""You are an expert image analysis AI. Analyze the provided image and extract structured information.

Your response MUST be valid JSON that matches this exact schema:
{json.dumps(schema, indent=2)}

For each image, provide:
1. A clear, detailed description of what you see (image_description)
2. The type of document if applicable (document_type): receipt, invoice, form, etc.
3. All objects you can detect with confidence scores 0.0-1.0 (detected_objects)
4. All text content you can read, with location context (extracted_text)
5. Key-value pairs if this is a structured document (document_fields): vendor names, amounts, dates, addresses, etc.
6. Dominant colors in the image (colors)
7. The type of scene (scene_type): indoor, outdoor, document, product, etc.
8. An assessment of the image quality (estimated_quality): poor, fair, good, or excellent

Be thorough and precise in your analysis. Return ONLY the JSON object, no other text."""

        user_prompt = "Analyze this image in detail and provide structured JSON output following the schema."
        
        print(f"🤖 Sending request to {self.config.deployment_name}...")
        
        # Make API call with structured output using beta.chat.completions.parse
        response = self.client.beta.chat.completions.parse(
            model=self.config.deployment_name,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": user_prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}",
                                "detail": "high"
                            }
                        }
                    ]
                }
            ],
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            response_format=ImageAnalysisResult,
        )
        
        print("✅ Analysis complete!")
        
        # Parse the structured response
        result = response.choices[0].message.parsed
        return result
    
    def analyze_and_save(self, image_path: Optional[str] = None, output_path: Optional[str] = None) -> ImageAnalysisResult:
        """
        Analyze image and save results to JSON file.
        
        Args:
            image_path: Path to the image file
            output_path: Path to save JSON output. If None, auto-generates filename
            
        Returns:
            ImageAnalysisResult with structured analysis data
        """
        result = self.analyze_image(image_path)
        
        # Generate output path if not provided
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"image_analysis_structured_{timestamp}.json"
        
        # Save to JSON
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result.model_dump(), f, indent=2, ensure_ascii=False)
        
        print(f"💾 Results saved to: {output_path}")
        return result
    
    def print_summary(self, result: ImageAnalysisResult):
        """Print a formatted summary of the analysis results."""
        print("\n" + "="*60)
        print("🖼️  IMAGE ANALYSIS RESULTS (STRUCTURED OUTPUT)")
        print("="*60)
        
        print(f"\n📝 Description: {result.image_description}")
        print(f"🎬 Scene Type: {result.scene_type}")
        print(f"⭐ Quality: {result.estimated_quality}")
        
        if result.document_type:
            print(f"📄 Document Type: {result.document_type}")
        
        if result.colors:
            print(f"🎨 Dominant Colors: {', '.join(result.colors)}")
        
        if result.detected_objects:
            print(f"\n🔍 Detected Objects ({len(result.detected_objects)}):")
            for obj in result.detected_objects:
                location_str = f" (at {obj.location})" if obj.location else ""
                print(f"  • {obj.name}: {obj.confidence:.1%}{location_str}")
        
        if result.extracted_text:
            print(f"\n📝 Extracted Text ({len(result.extracted_text)}):")
            for text in result.extracted_text[:5]:  # Show first 5
                context = f" [{text.text_type}]" if text.text_type else ""
                location = f" at {text.location}" if text.location else ""
                print(f"  • {text.content[:50]}...{context}{location}" if len(text.content) > 50 else f"  • {text.content}{context}{location}")
            if len(result.extracted_text) > 5:
                print(f"  ... and {len(result.extracted_text) - 5} more")
        
        if result.document_fields:
            print(f"\n📊 Document Fields ({len(result.document_fields)}):")
            for field in result.document_fields:
                print(f"  • {field.field_name}: {field.field_value} (confidence: {field.confidence:.1%})")
        
        print(f"\n⏰ Analysis Timestamp: {result.analysis_timestamp}")
        print("="*60 + "\n")


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():
    """Main function to run image analysis with structured output."""
    
    # Load environment variables
    load_dotenv(find_dotenv())
    
    # Get configuration from environment
    azure_openai_endpoint = os.getenv("FOUNDRY_ENDPOINT")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4.1")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")
    image_path = os.getenv("IMAGE_PATH", "image.png")
    
    if not azure_openai_endpoint:
        print("❌ Error: FOUNDRY_ENDPOINT not set in .env file")
        print("💡 Add the following to your .env file:")
        print("   AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/")
        print("   AZURE_OPENAI_DEPLOYMENT=gpt-4  # Your GPT-4 vision deployment name")
        print("   # Optional: AZURE_OPENAI_API_VERSION=2024-08-01-preview")
        print("   # Optional: IMAGE_PATH=image.png (default)")
        print()
        print("🔐 Uses Managed Identity (DefaultAzureCredential) - no API key needed!")
        return
    
    # Create configuration
    config = Config(
        azure_openai_endpoint=azure_openai_endpoint,
        deployment_name=deployment_name,
        api_version=api_version,
        image_path=image_path,
    )
    
    print("🚀 Starting Image Analysis with GPT-4 Vision")
    print(f"📍 Endpoint: {config.azure_openai_endpoint}")
    print(f"🤖 Model: {config.deployment_name}")
    print(f"🔐 Auth: Managed Identity (DefaultAzureCredential)")
    print()
    
    try:
        # Create client
        client = ImageAnalysisClient(config)
        
        # Analyze image and save results
        result = client.analyze_and_save()
        
        # Print summary
        client.print_summary(result)
        
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print(f"💡 Make sure the image file exists: {config.image_path}")
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
