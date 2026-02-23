import json
import logging
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast
from dataclasses import dataclass
from datetime import datetime

import requests
try:
    import pandas as pd
    from tabulate import tabulate
    import matplotlib.pyplot as plt
    import seaborn as sns
    from PIL import Image, ImageDraw, ImageFont
    import io
    import numpy as np
    VISUALIZATION_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Some visualization libraries not available. Run: pip install pandas matplotlib seaborn tabulate pillow numpy")
    VISUALIZATION_AVAILABLE = False


def main():
    settings = Settings(
        endpoint="https://aiworkshop-foundry-rmsgmwk472oxi.cognitiveservices.azure.com/",
        api_version="2025-05-01-preview",
        # Either subscription_key or aad_token must be provided. Subscription Key is more prioritized.
        # subscription_key="AZURE_CONTENT_UNDERSTANDING_SUBSCRIPTION_KEY",
        aad_token="eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiIsIng1dCI6InNNMV95QXhWOEdWNHlOLUI2ajJ4em1pazVBbyIsImtpZCI6InNNMV95QXhWOEdWNHlOLUI2ajJ4em1pazVBbyJ9.eyJhdWQiOiJodHRwczovL2NvZ25pdGl2ZXNlcnZpY2VzLmF6dXJlLmNvbS8iLCJpc3MiOiJodHRwczovL3N0cy53aW5kb3dzLm5ldC9iMTBhYWM5Yi0yYzllLTRjZGYtYTU1ZS1jNTA0MjM2N2IwNWUvIiwiaWF0IjoxNzcxODM0MDQzLCJuYmYiOjE3NzE4MzQwNDMsImV4cCI6MTc3MTgzOTU3OCwiYWNyIjoiMSIsImFpbyI6IkFZUUFlLzhiQUFBQU9SaHdIc3A4anN4WlRZNElhc1pCMWU0UFZlM04yQkxOdDRNbTFEczlFM01RcmViOW5DN2pPNzdna3Z6bDI3N0taMnJ0NzBYWmd5b3FVSFVRVjJTOFBJQ0xpUVcxV2U0VlREUm45RVc4cjN5NW5SejhRUjAyR2dPL3ZoWTdGSjhoRncrWEhxRXVZcEZOUjZlTDR5citHcmpXcE9SWnJENlc4d1B4STZqOU42ST0iLCJhbXIiOlsicHdkIiwibWZhIl0sImFwcGlkIjoiY2IyZmY4NjMtN2YzMC00Y2VkLWFiODktYTAwMTk0YmNmNmQ5IiwiYXBwaWRhY3IiOiIwIiwiZmFtaWx5X25hbWUiOiJBZG1pbmlzdHJhdG9yIiwiZ2l2ZW5fbmFtZSI6IlN5c3RlbSIsImdyb3VwcyI6WyJmMWFiNWEzZC04OWUwLTRmMmUtYmE0Zi02YmYwYTc0OWE2ZjQiLCIyMjA5ZDBmOS0wNGUxLTQ1NjYtOGJlOC1jYzQxMWI0ZmIyOWQiXSwiaWR0eXAiOiJ1c2VyIiwiaXBhZGRyIjoiNC4xOTQuMTIyLjE3MCIsIm5hbWUiOiJTeXN0ZW0gQWRtaW5pc3RyYXRvciIsIm9pZCI6ImIyOTVhZDc3LWEzZGEtNGVhMi04NDQ3LTU3NTkwZTg1M2U3MiIsInB1aWQiOiIxMDAzMjAwNTFGOERGOUM2IiwicmgiOiIxLkFYRUJtNndLc1o0czMweWxYc1VFSTJld1hwQWlNWDNJS0R4SG9PMk9VM1NiYlczb0FVVnhBUS4iLCJzY3AiOiJ1c2VyX2ltcGVyc29uYXRpb24iLCJzaWQiOiIwMDFmMjhhYS01ZTVkLTI1M2QtYjViNS0wMmJlNjRmYTQyMTgiLCJzdWIiOiJjWU45aml6cUdDMHNEd1A5a0taellWN2hOV0ZWZ0R4NTNJWXY0OE5mNmZvIiwidGlkIjoiYjEwYWFjOWItMmM5ZS00Y2RmLWE1NWUtYzUwNDIzNjdiMDVlIiwidW5pcXVlX25hbWUiOiJhZG1pbkBNbmdFbnZNQ0FQOTUzODkzLm9ubWljcm9zb2Z0LmNvbSIsInVwbiI6ImFkbWluQE1uZ0Vudk1DQVA5NTM4OTMub25taWNyb3NvZnQuY29tIiwidXRpIjoiM211elZ4VUhEVVMzOTZkQkRqcWRBQSIsInZlciI6IjEuMCIsIndpZHMiOlsiZjJlZjk5MmMtM2FmYi00NmI5LWI3Y2YtYTEyNmVlNzRjNDUxIiwiYjc5ZmJmNGQtM2VmOS00Njg5LTgxNDMtNzZiMTk0ZTg1NTA5Il0sInhtc19hY3RfZmN0IjoiNSAzIiwieG1zX2Z0ZCI6IkYzTWVEZm40b2dicVpKVXFYTnFTdU4zU1VXSnZvcW5CVXd5b1JhZHBVNzBCZFhOemIzVjBhQzFrYzIxeiIsInhtc19pZHJlbCI6IjEgMjYiLCJ4bXNfc3ViX2ZjdCI6IjMgMTAifQ.k3LAGJ1troFFCdHBhjhEM-5NdCgVr32oVPQpb71KQlLR4llMDw_7yH7gD5NnfvKG7hTxRJ7KLF_3ntfipbzmImkpu42AbKt_D79SXCvPIG1liXK_sJ7_Rbn1PmBsbk9wFch_0XM-sA9eGcQboh4GyLxTnDWAbuz_VGNukVEnR6CH12ZXiiDDqiOSF5G98MieDx2MEpFONHOz2kGuIClV8LrjkicGtLkvGr9vDcBmrb4AjLTTvDzh77K4WTju5PqdXfYv90pqObvvHiIbIf1z-sUyd4_ZzVBxIM_OjethqVtpj9UXv3eGKH2HIhw88j-QA1kqPxXA9KtdsbXmQE80bw",
        # Insert the analyzer name.
        analyzer_id="test",
        # Insert the supported file types of the analyzer.
        file_location="image.png",
        # file_location="https://raw.githubusercontent.com/Azure/azure-sdk-for-python/main/sdk/formrecognizer/azure-ai-formrecognizer/tests/sample_forms/receipt/contoso-receipt.png",
    )
    client = AzureContentUnderstandingClient(
        settings.endpoint,
        settings.api_version,
        subscription_key=settings.subscription_key,
        token_provider=settings.token_provider,
    )
    response = client.begin_analyze(settings.analyzer_id, settings.file_location)
    result = client.poll_result(
        response,
        timeout_seconds=60 * 60,
        polling_interval_seconds=1,
    )
    
    # Save raw result to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"document_analysis_{timestamp}.json"
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"\n📄 Raw analysis saved to: {output_file}")
    
    # Process and visualize the results
    processor = DocumentAnalysisProcessor(result, settings.file_location)
    processor.display_analysis_summary()
    processor.display_extracted_fields()
    processor.display_items_and_tables()
    processor.display_confidence_analysis()
    processor.display_text_structure()
    
    if VISUALIZATION_AVAILABLE:
        processor.create_visualizations()
        processor.create_annotated_image()


@dataclass(frozen=True, kw_only=True)
class Settings:
    endpoint: str
    api_version: str
    subscription_key: str | None = None
    aad_token: str | None = None
    analyzer_id: str
    file_location: str

    def __post_init__(self):
        key_not_provided = (
            not self.subscription_key
            or self.subscription_key == "AZURE_CONTENT_UNDERSTANDING_SUBSCRIPTION_KEY"
        )
        token_not_provided = (
            not self.aad_token
            or self.aad_token == "AZURE_CONTENT_UNDERSTANDING_AAD_TOKEN"
        )
        if key_not_provided and token_not_provided:
            raise ValueError(
                "Either 'subscription_key' or 'aad_token' must be provided"
            )

    @property
    def token_provider(self) -> Callable[[], str] | None:
        aad_token = self.aad_token
        if aad_token is None:
            return None

        return lambda: aad_token


class DocumentAnalysisProcessor:
    """Processes and visualizes document analysis results."""
    
    def __init__(self, analysis_result: dict[str, Any], image_source: str = None):
        self.result = analysis_result
        # The API response structure has 'result' -> 'contents' instead of 'analyzeResult'
        result_data = analysis_result.get('result', {})
        self.documents = result_data.get('contents', [])
        self.pages = result_data.get('contents', [{}])[0].get('pages', []) if result_data.get('contents') else []
        self.image_source = image_source
        
    def display_analysis_summary(self):
        """Display a summary of the analysis results."""
        print("\n" + "="*60)
        print("🗺️  DOCUMENT ANALYSIS SUMMARY")
        print("="*60)
        
        if not self.documents:
            print("⚠️  No documents found in analysis result")
            return
            
        doc = self.documents[0] if self.documents else {}
        
        # Basic document info
        print(f"📄 Document Type: {doc.get('docType', 'Unknown')}")
        print(f"📊 Confidence: {doc.get('confidence', 0):.1%}")
        print(f"📅 Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        if self.pages:
            print(f"📃 Pages Analyzed: {len(self.pages)}")
            total_words = sum(len(page.get('words', [])) for page in self.pages)
            print(f"🔤 Total Words Extracted: {total_words}")
            
    def display_extracted_fields(self):
        """Display key extracted fields in a formatted way."""
        if not self.documents:
            return
            
        doc = self.documents[0]
        fields = doc.get('fields', {})
        
        if not fields:
            print("\n⚠️  No structured fields found")
            return
            
        print("\n" + "🔍" + " " + "KEY EXTRACTED INFORMATION")
        print("-" * 50)
        
        # Display main fields
        field_display_map = {
            'VendorName': '🏢 Vendor',
            'TransactionDate': '📅 Date', 
            'TransactionTime': '🕕 Time',
            'Total': '💰 Total Amount',
            'Subtotal': '💸 Subtotal',
            'TotalTax': '📉 Tax Amount',
            'MerchantName': '🏢 Merchant',
            'MerchantAddress': '📍 Address',
            'MerchantPhoneNumber': '📞 Phone'
        }
        
        for field_key, display_name in field_display_map.items():
            if field_key in fields:
                field_data = fields[field_key]
                value = self._extract_field_value(field_data)
                confidence = field_data.get('confidence', 0)
                if value:
                    print(f"{display_name}: {value} (Confidence: {confidence:.1%})")
                    
        # Show any additional fields
        displayed_keys = set(field_display_map.keys())
        remaining_fields = {k: v for k, v in fields.items() if k not in displayed_keys}
        
        if remaining_fields:
            print("\n🔍 Additional Fields:")
            for key, field_data in remaining_fields.items():
                value = self._extract_field_value(field_data)
                confidence = field_data.get('confidence', 0)
                if value:
                    print(f"  {key}: {value} (Confidence: {confidence:.1%})")
                    
    def display_items_and_tables(self):
        """Display extracted items and tables."""
        if not self.documents:
            return
            
        doc = self.documents[0]
        fields = doc.get('fields', {})
        
        # Display Items
        if 'Items' in fields:
            self._display_items(fields['Items'])
            
        # Display Tables from pages
        self._display_page_tables()
        
    def _display_items(self, items_field):
        """Display items in a formatted table."""
        items_array = items_field.get('valueArray', [])
        if not items_array:
            return
            
        print("\n" + "📝" + " " + "EXTRACTED ITEMS")
        print("-" * 50)
        
        items_data = []
        for item in items_array:
            if item.get('type') == 'object':
                item_obj = item.get('valueObject', {})
                row = {
                    'Description': self._extract_field_value(item_obj.get('Description', {})),
                    'Quantity': self._extract_field_value(item_obj.get('Quantity', {})),
                    'Unit Price': self._extract_field_value(item_obj.get('UnitPrice', {})),
                    'Total': self._extract_field_value(item_obj.get('TotalPrice', {}))
                }
                items_data.append(row)
                
        if items_data and VISUALIZATION_AVAILABLE:
            df = pd.DataFrame(items_data)
            print(tabulate(df, headers='keys', tablefmt='grid', showindex=False))
        else:
            for i, item in enumerate(items_data, 1):
                print(f"\nItem {i}:")
                for key, value in item.items():
                    if value:
                        print(f"  {key}: {value}")
                        
    def _display_page_tables(self):
        """Display tables found in pages."""
        for page_num, page in enumerate(self.pages, 1):
            tables = page.get('tables', [])
            if not tables:
                continue
                
            print(f"\n📊" + f" TABLES ON PAGE {page_num}")
            print("-" * 50)
            
            for table_num, table in enumerate(tables, 1):
                print(f"\nTable {table_num} ({table.get('rowCount')}x{table.get('columnCount')}):")
                self._display_table(table)
                
    def _display_table(self, table):
        """Display a single table."""
        cells = table.get('cells', [])
        row_count = table.get('rowCount', 0)
        col_count = table.get('columnCount', 0)
        
        if not cells:
            print("  (Empty table)")
            return
            
        # Create table matrix
        table_data = [[""] * col_count for _ in range(row_count)]
        
        for cell in cells:
            row_idx = cell.get('rowIndex', 0)
            col_idx = cell.get('columnIndex', 0)
            content = cell.get('content', '')
            table_data[row_idx][col_idx] = content
            
        # Display table
        if VISUALIZATION_AVAILABLE:
            print(tabulate(table_data, tablefmt='grid'))
        else:
            for row in table_data:
                print("  | " + " | ".join(f"{cell:<15}" for cell in row) + " |")
                
    def display_confidence_analysis(self):
        """Analyze and display confidence scores."""
        print("\n" + "🎯" + " " + "CONFIDENCE ANALYSIS")
        print("-" * 50)
        
        confidence_scores = self._extract_all_confidence_scores()
        
        if not confidence_scores:
            print("⚠️  No confidence scores found")
            return
            
        # Calculate statistics
        avg_confidence = sum(confidence_scores) / len(confidence_scores)
        max_confidence = max(confidence_scores)
        min_confidence = min(confidence_scores)
        
        print(f"📊 Average Confidence: {avg_confidence:.1%}")
        print(f"🔺 Highest Confidence: {max_confidence:.1%}")
        print(f"🔻 Lowest Confidence: {min_confidence:.1%}")
        
        # Categorize confidence levels
        high_conf = sum(1 for c in confidence_scores if c >= 0.9)
        medium_conf = sum(1 for c in confidence_scores if 0.7 <= c < 0.9)
        low_conf = sum(1 for c in confidence_scores if c < 0.7)
        
        total = len(confidence_scores)
        print(f"\n🟢 High Confidence (≥ 90%): {high_conf} ({high_conf/total:.1%})")
        print(f"🟡 Medium Confidence (70-89%): {medium_conf} ({medium_conf/total:.1%})")
        print(f"🔴 Low Confidence (<70%): {low_conf} ({low_conf/total:.1%})")
        
    def display_text_structure(self):
        """Display document text structure."""
        print("\n" + "📝" + " " + "DOCUMENT TEXT STRUCTURE")
        print("-" * 50)
        
        for page_num, page in enumerate(self.pages, 1):
            paragraphs = page.get('paragraphs', [])
            lines = page.get('lines', [])
            words = page.get('words', [])
            
            print(f"\nPage {page_num}:")
            print(f"  📜 Paragraphs: {len(paragraphs)}")
            print(f"  📋 Lines: {len(lines)}")
            print(f"  🔤 Words: {len(words)}")
            
            # Show first few paragraphs
            if paragraphs:
                print("\n  Sample paragraphs:")
                for i, para in enumerate(paragraphs[:3]):
                    content = para.get('content', '')[:100]
                    if len(para.get('content', '')) > 100:
                        content += "..."
                    print(f"    {i+1}. {content}")
                    
    def create_visualizations(self):
        """Create various visualizations of the analysis."""
        if not VISUALIZATION_AVAILABLE:
            print("\n⚠️  Visualization libraries not available")
            return
            
        print("\n" + "📈" + " " + "CREATING VISUALIZATIONS")
        print("-" * 50)
        
        # Set up the plotting style
        plt.style.use('default')
        sns.set_palette("husl")
        
        # Create subplots
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Document Analysis Results', fontsize=16, fontweight='bold')
        
        # 1. Confidence Score Distribution
        confidence_scores = self._extract_all_confidence_scores()
        if confidence_scores and len(confidence_scores) > 0:
            axes[0, 0].hist(confidence_scores, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
            avg_conf = sum(confidence_scores)/len(confidence_scores)
            axes[0, 0].axvline(avg_conf, color='red', linestyle='--', linewidth=2, label=f'Mean: {avg_conf:.1%}')
            axes[0, 0].set_title('Confidence Score Distribution', fontweight='bold')
            axes[0, 0].set_xlabel('Confidence Score')
            axes[0, 0].set_ylabel('Frequency')
            axes[0, 0].legend()
            axes[0, 0].grid(True, alpha=0.3)
            axes[0, 0].set_xlim(0, 1)
        else:
            axes[0, 0].text(0.5, 0.5, 'No confidence data available', 
                           ha='center', va='center', transform=axes[0, 0].transAxes)
            axes[0, 0].set_title('Confidence Score Distribution', fontweight='bold')
        
        # 2. Word Count by Page
        if self.pages and len(self.pages) > 0:
            page_labels = [f'Page {i+1}' for i in range(len(self.pages))]
            word_counts = [len(page.get('words', [])) for page in self.pages]
            line_counts = [len(page.get('lines', [])) for page in self.pages]
            
            x = np.arange(len(page_labels))
            width = 0.35
            
            bars1 = axes[0, 1].bar(x - width/2, word_counts, width, label='Words', alpha=0.8, color='#3498db')
            bars2 = axes[0, 1].bar(x + width/2, line_counts, width, label='Lines', alpha=0.8, color='#e74c3c')
            
            axes[0, 1].set_title('Text Elements by Page', fontweight='bold')
            axes[0, 1].set_xlabel('Page')
            axes[0, 1].set_ylabel('Count')
            axes[0, 1].set_xticks(x)
            axes[0, 1].set_xticklabels(page_labels)
            axes[0, 1].legend()
            axes[0, 1].grid(True, alpha=0.3, axis='y')
            
            # Add value labels on bars
            for bars in [bars1, bars2]:
                for bar in bars:
                    height = bar.get_height()
                    if height > 0:
                        axes[0, 1].text(bar.get_x() + bar.get_width()/2., height,
                                       f'{int(height)}',
                                       ha='center', va='bottom', fontsize=9)
        else:
            axes[0, 1].text(0.5, 0.5, 'No page data available', 
                           ha='center', va='center', transform=axes[0, 1].transAxes)
            axes[0, 1].set_title('Text Elements by Page', fontweight='bold')
        
        # 3. Field Confidence Comparison\n        if self.documents and len(self.documents) > 0:\n            fields = self.documents[0].get('fields', {})\n            \n            # Collect field confidences\n            field_names = []\n            field_confs = []\n            field_colors = []\n            \n            for field_name, field_data in fields.items():\n                conf = field_data.get('confidence', 0)\n                if conf > 0 and field_name not in ['Items', 'TaxDetails']:  # Skip array fields\n                    field_names.append(field_name[:15])  # Truncate long names\n                    field_confs.append(conf)\n                    # Color based on confidence\n                    if conf >= 0.9:\n                        field_colors.append('#2ecc71')\n                    elif conf >= 0.7:\n                        field_colors.append('#f39c12')\n                    else:\n                        field_colors.append('#e74c3c')\n            \n            if field_names:\n                bars = axes[1, 0].barh(field_names, field_confs, color=field_colors, alpha=0.8)\n                axes[1, 0].set_title('Field Extraction Confidence', fontweight='bold')\n                axes[1, 0].set_xlabel('Confidence Score')\n                axes[1, 0].set_xlim(0, 1.05)\n                axes[1, 0].grid(True, alpha=0.3, axis='x')\n                \n                # Add value labels\n                for i, (bar, conf) in enumerate(zip(bars, field_confs)):\n                    axes[1, 0].text(conf + 0.02, bar.get_y() + bar.get_height()/2,\n                                   f'{conf:.0%}',\n                                   va='center', fontsize=9)\n            else:\n                axes[1, 0].text(0.5, 0.5, 'No field data available', \n                               ha='center', va='center', transform=axes[1, 0].transAxes)\n                axes[1, 0].set_title('Field Extraction Confidence', fontweight='bold')\n        else:\n            axes[1, 0].text(0.5, 0.5, 'No document data available', \n                           ha='center', va='center', transform=axes[1, 0].transAxes)\n            axes[1, 0].set_title('Field Extraction Confidence', fontweight='bold')\n        \n        # 4. Confidence Level Distribution (Pie Chart)\n        if confidence_scores and len(confidence_scores) > 0:\n            high_conf = sum(1 for c in confidence_scores if c >= 0.9)\n            medium_conf = sum(1 for c in confidence_scores if 0.7 <= c < 0.9)\n            low_conf = sum(1 for c in confidence_scores if c < 0.7)\n            \n            sizes = [high_conf, medium_conf, low_conf]\n            labels = [f'High (≥90%)\\n{high_conf} items', \n                     f'Medium (70-89%)\\n{medium_conf} items', \n                     f'Low (<70%)\\n{low_conf} items']\n            colors = ['#2ecc71', '#f39c12', '#e74c3c']\n            explode = (0.05, 0.05, 0.05)\n            \n            # Only show categories that have data\n            filtered_sizes = [s for s in sizes if s > 0]\n            filtered_labels = [l for s, l in zip(sizes, labels) if s > 0]\n            filtered_colors = [c for s, c in zip(sizes, colors) if s > 0]\n            filtered_explode = [e for s, e in zip(sizes, explode) if s > 0]\n            \n            if filtered_sizes:\n                wedges, texts, autotexts = axes[1, 1].pie(\n                    filtered_sizes, \n                    labels=filtered_labels, \n                    colors=filtered_colors,\n                    autopct='%1.1f%%',\n                    startangle=90,\n                    explode=filtered_explode if len(filtered_explode) > 1 else None\n                )\n                for autotext in autotexts:\n                    autotext.set_color('white')\n                    autotext.set_fontweight('bold')\n                axes[1, 1].set_title('Confidence Level Distribution', fontweight='bold')\n            else:\n                axes[1, 1].text(0.5, 0.5, 'No confidence data', \n                               ha='center', va='center', transform=axes[1, 1].transAxes)\n                axes[1, 1].set_title('Confidence Level Distribution', fontweight='bold')\n        else:\n            axes[1, 1].text(0.5, 0.5, 'No confidence data available', \n                           ha='center', va='center', transform=axes[1, 1].transAxes)\n            axes[1, 1].set_title('Confidence Level Distribution', fontweight='bold')\n        \n        plt.tight_layout()\n        \n        # Save the visualization\n        timestamp = datetime.now().strftime(\"%Y%m%d_%H%M%S\")\n        viz_filename = f\"document_analysis_viz_{timestamp}.png\"\n        plt.savefig(viz_filename, dpi=300, bbox_inches='tight')\n        print(f\"📊 Visualization saved as: {viz_filename}\")\n        print(f\"   Total confidence scores analyzed: {len(confidence_scores) if confidence_scores else 0}\")\n        \n        plt.show()
        
    def _extract_field_value(self, field_data):
        """Extract value from field data."""
        if not field_data:
            return None
            
        # Try different value types
        if 'valueString' in field_data:
            return field_data['valueString']
        elif 'valueNumber' in field_data:
            return field_data['valueNumber']
        elif 'valueDate' in field_data:
            return field_data['valueDate']
        elif 'valueTime' in field_data:
            return field_data['valueTime']
        elif 'content' in field_data:
            return field_data['content']
        
        return None
        
    def _extract_all_confidence_scores(self):
        """Extract all confidence scores from the analysis."""
        scores = []
        
        # Document level confidence
        for doc in self.documents:
            if 'confidence' in doc:
                scores.append(doc['confidence'])
                
            # Field confidences
            fields = doc.get('fields', {})
            for field_data in fields.values():
                if 'confidence' in field_data:
                    scores.append(field_data['confidence'])
                    
                # Array field confidences
                if 'valueArray' in field_data:
                    for item in field_data['valueArray']:
                        if 'valueObject' in item:
                            for sub_field in item['valueObject'].values():
                                if 'confidence' in sub_field:
                                    scores.append(sub_field['confidence'])
        
        # Page element confidences
        for page in self.pages:
            for element_type in ['words', 'lines', 'paragraphs']:
                for element in page.get(element_type, []):
                    if 'confidence' in element:
                        scores.append(element['confidence'])
        
        return scores
        
    def _extract_items_data(self):
        """Extract items data for analysis."""
        if not self.documents:
            return []
            
        doc = self.documents[0]
        fields = doc.get('fields', {})
        
        if 'Items' not in fields:
            return []
            
        items_array = fields['Items'].get('valueArray', [])
        items_data = []
        
        for item in items_array:
            if item.get('type') == 'object':
                item_obj = item.get('valueObject', {})
                row = {
                    'Description': self._extract_field_value(item_obj.get('Description', {})),
                    'Quantity': self._extract_field_value(item_obj.get('Quantity', {})),
                    'Unit Price': self._extract_field_value(item_obj.get('UnitPrice', {})),
                    'Total': self._extract_field_value(item_obj.get('TotalPrice', {}))
                }
                items_data.append(row)
                
        return items_data
    
    def create_annotated_image(self):
        """Create an annotated image with bounding boxes and labels."""
        if not VISUALIZATION_AVAILABLE:
            print("\n⚠️  Image visualization libraries not available")
            return
            
        if not self.image_source:
            print("\n⚠️  No image source provided")
            return
            
        print("\n" + "🖼️" + " " + "CREATING ANNOTATED IMAGE VISUALIZATION")
        print("-" * 50)
        
        try:
            # Load the image
            if self.image_source.startswith('http'):
                response = requests.get(self.image_source)
                img = Image.open(io.BytesIO(response.content))
            else:
                img = Image.open(self.image_source)
            
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Create image with extra space for labels on the right
            original_width, original_height = img.size
            extended_img = Image.new('RGB', (original_width + 400, original_height), 'white')
            extended_img.paste(img, (0, 0))
            
            # Create figure with subplots
            fig, axes = plt.subplots(1, 3, figsize=(24, 10))
            
            # 1. Original Image
            axes[0].imshow(img)
            axes[0].set_title('Original Document', fontsize=16, fontweight='bold', pad=15)
            axes[0].axis('off')
            
            # 2. Key Fields Highlighted with labels
            img_fields_extended = extended_img.copy()
            img_fields = self._draw_key_fields(img_fields_extended)
            axes[1].imshow(img_fields)
            axes[1].set_title('Key Fields Extracted with Labels', fontsize=16, fontweight='bold', pad=15)
            axes[1].axis('off')
            
            # 3. All Text Elements
            img_all_text = self._draw_all_text_elements(img.copy())
            axes[2].imshow(img_all_text)
            axes[2].set_title('All Text Elements (Color = Confidence)', fontsize=16, fontweight='bold', pad=15)
            axes[2].axis('off')
            
            plt.tight_layout()
            
            # Save the visualization
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            viz_filename = f"document_annotated_{timestamp}.png"
            plt.savefig(viz_filename, dpi=300, bbox_inches='tight')
            print(f"🖼️  Annotated image saved as: {viz_filename}")
            
            # Also create a simple side-by-side comparison
            fig2, axes2 = plt.subplots(1, 2, figsize=(16, 10))
            
            # Show original vs all annotations
            axes2[0].imshow(img)
            axes2[0].set_title('Original', fontsize=14, fontweight='bold')
            axes2[0].axis('off')
            
            axes2[1].imshow(img_all_text)
            axes2[1].set_title('With Confidence-Based Highlighting', fontsize=14, fontweight='bold')
            axes2[1].axis('off')
            
            plt.tight_layout()
            comparison_filename = f"document_comparison_{timestamp}.png"
            plt.savefig(comparison_filename, dpi=300, bbox_inches='tight')
            print(f"📊 Comparison image saved as: {comparison_filename}")
            
            plt.show()
            
        except Exception as e:
            print(f"⚠️  Error creating annotated image: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def _draw_key_fields(self, img):
        """Draw bounding boxes for key extracted fields."""
        draw = ImageDraw.Draw(img, 'RGBA')
        
        # Define colors for different field types (with better visibility)
        color_map = {
            'VendorName': ('#FF0000', (255, 0, 0, 80)),
            'MerchantName': ('#FF0000', (255, 0, 0, 80)),
            'Total': ('#00FF00', (0, 255, 0, 80)),
            'Subtotal': ('#0000FF', (0, 0, 255, 80)),
            'TotalTax': ('#FF00FF', (255, 0, 255, 80)),
            'TransactionDate': ('#FFFF00', (255, 255, 0, 80)),
            'Items': ('#00FFFF', (0, 255, 255, 80))
        }
        
        if not self.documents:
            print("  No documents found for field visualization")
            return img
            
        doc = self.documents[0]
        fields = doc.get('fields', {})
        
        print(f"  Found {len(fields)} fields to visualize")
        
        # Try to load a larger, bold font
        try:
            font_label = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
        except:
            try:
                font_label = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 32)
            except:
                font_label = ImageFont.load_default()
        
        # Draw a legend first
        legend_y = 10
        legend_items = [
            ('Vendor/Merchant', '#FF0000'),
            ('Total', '#00FF00'),
            ('Subtotal', '#0000FF'),
            ('Tax', '#FF00FF'),
            ('Date', '#FFFF00')
        ]
        
        for idx, (label_text, color) in enumerate(legend_items):
            y_pos = legend_y + (idx * 40)
            # Draw color box
            draw.rectangle([(10, y_pos), (40, y_pos + 30)], fill=color, outline='black', width=2)
            # Draw label with white background
            text_bbox = draw.textbbox((50, y_pos), label_text, font=font_label)
            draw.rectangle([(48, text_bbox[1]-2), (text_bbox[2]+4, text_bbox[3]+2)], fill='white')
            draw.text((50, y_pos), label_text, fill='black', font=font_label)
        
        label_offset = 0
        boxes_drawn = 0
        
        for field_name, field_data in fields.items():
            color_info = color_map.get(field_name, ('#00FFFF', (0, 255, 255, 80)))
            outline_color = color_info[0]
            fill_color = color_info[1]
            
            # Draw field bounding boxes
            if 'source' in field_data:
                coords = self._parse_bounding_box(field_data['source'])
                if coords:
                    # Draw filled polygon with outline
                    draw.polygon(coords, fill=fill_color, outline=outline_color, width=5)
                    boxes_drawn += 1
                    
                    # Add label with extracted value
                    value = self._extract_field_value(field_data)
                    confidence = field_data.get('confidence', 0)
                    if value:
                        # Create label text
                        label = f"{field_name}: {value} ({confidence:.0%})"
                        
                        # Position label to the right of the image
                        img_width = img.size[0] - 400  # Account for extended space
                        label_x = img_width + 20
                        label_y = 100 + (label_offset * 50)
                        
                        # Draw background for text
                        text_bbox = draw.textbbox((label_x, label_y), label, font=font_label)
                        draw.rectangle([(text_bbox[0]-5, text_bbox[1]-5), 
                                      (text_bbox[2]+5, text_bbox[3]+5)], 
                                     fill=outline_color, outline='black', width=2)
                        draw.text((label_x, label_y), label, fill='white', font=font_label)
                        
                        label_offset += 1
                        
                        # Debug output
                        print(f"    {field_name}: {value} at {coords[0]}")
            
            # Draw items if present (just highlight, don't label each one)
            if field_name == 'Items' and 'valueArray' in field_data:
                for idx, item in enumerate(field_data['valueArray']):
                    if item.get('type') == 'object':
                        item_obj = item.get('valueObject', {})
                        desc = item_obj.get('Description', {})
                        if 'source' in desc:
                            coords = self._parse_bounding_box(desc['source'])
                            if coords:
                                draw.polygon(coords, fill=(0, 255, 255, 60), 
                                           outline='#00FFFF', width=3)
                                boxes_drawn += 1
        
        print(f"  Total key field boxes drawn: {boxes_drawn}")
        return img
    
    def _draw_all_text_elements(self, img):
        """Draw all detected text elements with confidence-based coloring."""
        draw = ImageDraw.Draw(img, 'RGBA')
        
        boxes_drawn = 0
        # Draw word boxes first
        for page in self.pages:
            words = page.get('words', [])
            print(f"  Drawing {len(words)} words from page...")
            
            for word in words:
                confidence = word.get('confidence', 0)
                source = word.get('source', '')
                content = word.get('content', '')
                
                # Color based on confidence (bright colors with transparency)
                if confidence >= 0.95:
                    outline_color = '#00FF00'  # Bright Green - high confidence
                    fill_color = (0, 255, 0, 60)  # Semi-transparent green
                elif confidence >= 0.8:
                    outline_color = '#FFA500'  # Orange - medium confidence
                    fill_color = (255, 165, 0, 60)  # Semi-transparent orange
                else:
                    outline_color = '#FF0000'  # Red - low confidence
                    fill_color = (255, 0, 0, 60)  # Semi-transparent red
                
                coords = self._parse_bounding_box(source)
                if coords:
                    # Draw filled polygon with transparency
                    draw.polygon(coords, fill=fill_color, outline=outline_color, width=3)
                    boxes_drawn += 1
                    
                    # Debug: print first few boxes
                    if boxes_drawn <= 3:
                        print(f"    Drawing word '{content}': {coords[0]} confidence={confidence:.2f}")
        
        print(f"  Total boxes drawn: {boxes_drawn}")
        
        # Add enhanced legend
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
            font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
        except:
            font = ImageFont.load_default()
            font_title = ImageFont.load_default()
        
        # Draw legend with better styling
        legend_x, legend_y = 10, 10
        legend_width, legend_height = 320, 180
        
        # Draw white background with black border
        draw.rectangle(
            [(legend_x, legend_y), (legend_x + legend_width, legend_y + legend_height)], 
            fill=(255, 255, 255, 230), 
            outline='black', 
            width=3
        )
        
        # Title
        draw.text((legend_x + 15, legend_y + 10), 'Confidence Legend:', fill='black', font=font_title)
        
        # Legend items
        items = [
            (f'≥ 95% (High)', '#00FF00', legend_y + 55),
            (f'80-94% (Medium)', '#FFA500', legend_y + 95),
            (f'< 80% (Low)', '#FF0000', legend_y + 135)
        ]
        
        for label, color, y_pos in items:
            # Color box
            draw.rectangle(
                [(legend_x + 20, y_pos), (legend_x + 50, y_pos + 25)], 
                fill=color,
                outline='black',
                width=2
            )
            # Text
            draw.text((legend_x + 65, y_pos), label, fill='black', font=font)
        
        return img
    
    def _parse_bounding_box(self, source_str):
        """Parse bounding box coordinates from source string.
        Format: D(page,x1,y1,x2,y2,x3,y3,x4,y4)
        Returns: [(x1,y1), (x2,y2), (x3,y3), (x4,y4)]
        """
        if not source_str or not source_str.startswith('D('):
            return None
        
        try:
            # Remove 'D(' prefix and ')' suffix
            coords_str = source_str[2:-1]
            # Split by comma
            coords = [float(x) for x in coords_str.split(',')]
            
            # coords[0] is page number, rest are coordinates
            if len(coords) >= 9:
                # Return as list of (x, y) tuples forming a polygon
                return [
                    (coords[1], coords[2]),  # x1, y1
                    (coords[3], coords[4]),  # x2, y2
                    (coords[5], coords[6]),  # x3, y3
                    (coords[7], coords[8])   # x4, y4
                ]
        except Exception:
            return None
        
        return None


class AzureContentUnderstandingClient:
    def __init__(
        self,
        endpoint: str,
        api_version: str,
        subscription_key: str | None = None,
        token_provider: Callable[[], str] | None = None,
        x_ms_useragent: str = "cu-sample-code",
    ) -> None:
        if not subscription_key and token_provider is None:
            raise ValueError(
                "Either subscription key or token provider must be provided"
            )
        if not api_version:
            raise ValueError("API version must be provided")
        if not endpoint:
            raise ValueError("Endpoint must be provided")

        self._endpoint: str = endpoint.rstrip("/")
        self._api_version: str = api_version
        self._logger: logging.Logger = logging.getLogger(__name__)
        self._logger.setLevel(logging.INFO)
        self._headers: dict[str, str] = self._get_headers(
            subscription_key, token_provider and token_provider(), x_ms_useragent
        )

    def begin_analyze(self, analyzer_id: str, file_location: str):
        """
        Begins the analysis of a file or URL using the specified analyzer.

        Args:
            analyzer_id (str): The ID of the analyzer to use.
            file_location (str): The path to the file or the URL to analyze.

        Returns:
            Response: The response from the analysis request.

        Raises:
            ValueError: If the file location is not a valid path or URL.
            HTTPError: If the HTTP request returned an unsuccessful status code.
        """
        if Path(file_location).exists():
            with open(file_location, "rb") as file:
                data = file.read()
            headers = {"Content-Type": "application/octet-stream"}
        elif "https://" in file_location or "http://" in file_location:
            data = {"url": file_location}
            headers = {"Content-Type": "application/json"}
        else:
            raise ValueError("File location must be a valid path or URL.")

        headers.update(self._headers)
        if isinstance(data, dict):
            response = requests.post(
                url=self._get_analyze_url(
                    self._endpoint, self._api_version, analyzer_id
                ),
                headers=headers,
                json=data,
            )
        else:
            response = requests.post(
                url=self._get_analyze_url(
                    self._endpoint, self._api_version, analyzer_id
                ),
                headers=headers,
                data=data,
            )

        response.raise_for_status()
        self._logger.info(
            f"Analyzing file {file_location} with analyzer: {analyzer_id}"
        )
        return response

    def poll_result(
        self,
        response: requests.Response,
        timeout_seconds: int = 120,
        polling_interval_seconds: int = 2,
    ) -> dict[str, Any]:  # pyright: ignore[reportExplicitAny]
        """
        Polls the result of an asynchronous operation until it completes or times out.

        Args:
            response (Response): The initial response object containing the operation location.
            timeout_seconds (int, optional): The maximum number of seconds to wait for the operation to complete. Defaults to 120.
            polling_interval_seconds (int, optional): The number of seconds to wait between polling attempts. Defaults to 2.

        Raises:
            ValueError: If the operation location is not found in the response headers.
            TimeoutError: If the operation does not complete within the specified timeout.
            RuntimeError: If the operation fails.

        Returns:
            dict: The JSON response of the completed operation if it succeeds.
        """
        operation_location = response.headers.get("operation-location", "")
        if not operation_location:
            raise ValueError("Operation location not found in response headers.")

        headers = {"Content-Type": "application/json"}
        headers.update(self._headers)

        start_time = time.time()
        while True:
            elapsed_time = time.time() - start_time
            self._logger.info(
                "Waiting for service response", extra={"elapsed": elapsed_time}
            )
            if elapsed_time > timeout_seconds:
                raise TimeoutError(
                    f"Operation timed out after {timeout_seconds:.2f} seconds."
                )

            response = requests.get(operation_location, headers=self._headers)
            response.raise_for_status()
            result = cast(dict[str, str], response.json())
            status = result.get("status", "").lower()
            if status == "succeeded":
                self._logger.info(
                    f"Request result is ready after {elapsed_time:.2f} seconds."
                )
                return response.json()  # pyright: ignore[reportAny]
            elif status == "failed":
                self._logger.error(f"Request failed. Reason: {response.json()}")
                raise RuntimeError("Request failed.")
            else:
                self._logger.info(
                    f"Request {operation_location.split('/')[-1].split('?')[0]} in progress ..."
                )
            time.sleep(polling_interval_seconds)

    def _get_analyze_url(self, endpoint: str, api_version: str, analyzer_id: str):
        return f"{endpoint}/contentunderstanding/analyzers/{analyzer_id}:analyze?api-version={api_version}&stringEncoding=utf16"

    def _get_headers(
        self, subscription_key: str | None, api_token: str | None, x_ms_useragent: str
    ) -> dict[str, str]:
        """Returns the headers for the HTTP requests.
        Args:
            subscription_key (str): The subscription key for the service.
            api_token (str): The API token for the service.
            enable_face_identification (bool): A flag to enable face identification.
        Returns:
            dict: A dictionary containing the headers for the HTTP requests.
        """
        headers = (
            {"Ocp-Apim-Subscription-Key": subscription_key}
            if subscription_key
            else {"Authorization": f"Bearer {api_token}"}
        )
        headers["x-ms-useragent"] = x_ms_useragent
        return headers


if __name__ == "__main__":
    main()
