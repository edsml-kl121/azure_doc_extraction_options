# coding: utf-8

# -------------------------------------------------------------------------
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for
# license information.
# --------------------------------------------------------------------------

"""
FILE: sample_analyze_invoice.py

DESCRIPTION:
    This sample demonstrates how to extract invoice information including vendor details,
    line items, totals, dates, and other structured data from an invoice document.

PREREQUISITES:
    The following prerequisites are necessary to run the code. For more details, please visit the "Quickstart" link:
    https://learn.microsoft.com/azure/ai-services/document-intelligence/quickstarts/get-started-sdks-rest-api?pivots=programming-language-python

    -------Python and IDE------
    1) Install Python 3.8 or later (https://www.python.org/), which should include pip (https://pip.pypa.io/en/stable/).
    2) Install the latest version of Visual Studio Code (https://code.visualstudio.com/) or your preferred IDE.

    ------Azure AI services or Document Intelligence resource------
    Create a single-service (https://aka.ms/single-service) or multi-service (https://aka.ms/multi-service) resource.
    You can use the free pricing tier (F0) to try the service and upgrade to a paid tier for production later.

    ------Get the key and endpoint------
    1) After your resource is deployed, select "Go to resource".
    2) In the left navigation menu, select "Keys and Endpoint".
    3) Copy one of the keys and the Endpoint for use in this sample.

    ------Set your environment variables------
    It is recommended to use environment variables to store your endpoint and key. 
    For example, in Linux or macOS:
        export DOCUMENTINTELLIGENCE_ENDPOINT=<yourEndpoint>
        export DOCUMENTINTELLIGENCE_API_KEY=<yourKey>
    For Windows:
        setx DOCUMENTINTELLIGENCE_ENDPOINT <yourEndpoint>
        setx DOCUMENTINTELLIGENCE_API_KEY <yourKey>

    ------Install the Document Intelligence library------
    pip install azure-ai-documentintelligence

    ------Run this Python sample------
    Save the file as "sample_analyze_invoice.py" and run:
        python sample_analyze_invoice.py
"""

import os
from azure.core.credentials import AzureKeyCredential
from azure.identity import DefaultAzureCredential
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest


def analyze_invoice_from_local_file():
    # Set your endpoint from environment variables
    # For AAD authentication, only endpoint is needed
    endpoint = os.environ["FOUNDRY_ENDPOINT"]
    
    # Use Azure Active Directory authentication instead of key-based authentication
    credential = DefaultAzureCredential()

    document_intelligence_client = DocumentIntelligenceClient(
        endpoint=endpoint, credential=credential
    )

    # Analyze a local invoice file
    local_file_path = "invoice.png"  # Change this to your local invoice file path
    
    # Check if file exists
    if not os.path.exists(local_file_path):
        print(f"❌ File not found: {local_file_path}")
        print(f"📁 Current directory: {os.getcwd()}")
        print(f"📋 Available files:")
        for file in os.listdir("."):
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.pdf', '.tiff', '.bmp')):
                print(f"   - {file}")
        return
    
    print(f"📄 Analyzing invoice from local file: {local_file_path}")
    
    # Read the local file
    with open(local_file_path, "rb") as file:
        file_data = file.read()
    
    # Use bytes_source for local files and prebuilt-invoice model
    poller = document_intelligence_client.begin_analyze_document(
        "prebuilt-invoice", AnalyzeDocumentRequest(bytes_source=file_data)
    )
    result = poller.result()

    # Analyze invoice documents
    if result.documents:
        for idx, invoice in enumerate(result.documents):
            print(f"----Analyzing Invoice #{idx + 1}----")
            print(f"Invoice has type: {invoice.doc_type}")
            print(f"Invoice confidence: {invoice.confidence}")
            
            # Extract vendor information
            vendor_name = invoice.fields.get("VendorName")
            if vendor_name:
                print(f"🏢 Vendor Name: {vendor_name.value_string} (Confidence: {vendor_name.confidence})")
            
            vendor_address = invoice.fields.get("VendorAddress")
            if vendor_address:
                print(f"📍 Vendor Address: {vendor_address.value_address} (Confidence: {vendor_address.confidence})")
            
            vendor_tax_id = invoice.fields.get("VendorTaxId")
            if vendor_tax_id:
                print(f"🆔 Vendor Tax ID: {vendor_tax_id.value_string} (Confidence: {vendor_tax_id.confidence})")
            
            # Extract customer information
            customer_name = invoice.fields.get("CustomerName")
            if customer_name:
                print(f"👤 Customer Name: {customer_name.value_string} (Confidence: {customer_name.confidence})")
            
            customer_address = invoice.fields.get("CustomerAddress")
            if customer_address:
                print(f"📬 Customer Address: {customer_address.value_address} (Confidence: {customer_address.confidence})")
            
            customer_tax_id = invoice.fields.get("CustomerTaxId")
            if customer_tax_id:
                print(f"🆔 Customer Tax ID: {customer_tax_id.value_string} (Confidence: {customer_tax_id.confidence})")
            
            # Extract invoice details
            invoice_id = invoice.fields.get("InvoiceId")
            if invoice_id:
                print(f"📋 Invoice ID: {invoice_id.value_string} (Confidence: {invoice_id.confidence})")
            
            invoice_date = invoice.fields.get("InvoiceDate")
            if invoice_date:
                print(f"📅 Invoice Date: {invoice_date.value_date} (Confidence: {invoice_date.confidence})")
            
            due_date = invoice.fields.get("DueDate")
            if due_date:
                print(f"⏰ Due Date: {due_date.value_date} (Confidence: {due_date.confidence})")
            
            purchase_order = invoice.fields.get("PurchaseOrder")
            if purchase_order:
                print(f"📦 Purchase Order: {purchase_order.value_string} (Confidence: {purchase_order.confidence})")
            
            # Extract financial information
            subtotal = invoice.fields.get("SubTotal")
            if subtotal:
                print(f"💵 Subtotal: {subtotal.value_currency.amount} {subtotal.value_currency.currency_code} (Confidence: {subtotal.confidence})")
            
            total_tax = invoice.fields.get("TotalTax")
            if total_tax:
                print(f"💰 Total Tax: {total_tax.value_currency.amount} {total_tax.value_currency.currency_code} (Confidence: {total_tax.confidence})")
            
            invoice_total = invoice.fields.get("InvoiceTotal")
            if invoice_total:
                print(f"💳 Invoice Total: {invoice_total.value_currency.amount} {invoice_total.value_currency.currency_code} (Confidence: {invoice_total.confidence})")
            
            amount_due = invoice.fields.get("AmountDue")
            if amount_due:
                print(f"🔔 Amount Due: {amount_due.value_currency.amount} {amount_due.value_currency.currency_code} (Confidence: {amount_due.confidence})")
            
            previous_unpaid_balance = invoice.fields.get("PreviousUnpaidBalance")
            if previous_unpaid_balance:
                print(f"📊 Previous Unpaid Balance: {previous_unpaid_balance.value_currency.amount} {previous_unpaid_balance.value_currency.currency_code} (Confidence: {previous_unpaid_balance.confidence})")
            
            # Extract line items
            items = invoice.fields.get("Items")
            if items:
                print(f"\n📝 Invoice Line Items:")
                for item_idx, item in enumerate(items.value_array):
                    print(f"\n  Item #{item_idx + 1}:")
                    item_fields = item.value_object
                    
                    description = item_fields.get("Description")
                    if description:
                        print(f"    Description: {description.value_string}")
                    
                    quantity = item_fields.get("Quantity")
                    if quantity:
                        print(f"    Quantity: {quantity.value_number}")
                    
                    unit = item_fields.get("Unit")
                    if unit:
                        print(f"    Unit: {unit.value_string}")
                    
                    unit_price = item_fields.get("UnitPrice")
                    if unit_price:
                        print(f"    Unit Price: {unit_price.value_currency.amount} {unit_price.value_currency.currency_code}")
                    
                    product_code = item_fields.get("ProductCode")
                    if product_code:
                        print(f"    Product Code: {product_code.value_string}")
                    
                    date = item_fields.get("Date")
                    if date:
                        print(f"    Date: {date.value_date}")
                    
                    tax = item_fields.get("Tax")
                    if tax:
                        print(f"    Tax: {tax.value_currency.amount} {tax.value_currency.currency_code}")
                    
                    amount = item_fields.get("Amount")
                    if amount:
                        print(f"    Amount: {amount.value_currency.amount} {amount.value_currency.currency_code}")

    # Analyze pages
    print("\n----Analyzing Pages----")
    for page in result.pages:
        print(f"\n📄 Page #{page.page_number}:")
        print(f"  Dimensions: {page.width} x {page.height}")
        print(f"  Unit: {page.unit}")
        print(f"  Angle: {page.angle}°")

        # Analyze lines
        if page.lines:
            print(f"  Lines detected: {len(page.lines)}")
            for line_idx, line in enumerate(page.lines[:5]):  # Show first 5 lines
                print(f"    Line #{line_idx}: '{line.content}'")
            if len(page.lines) > 5:
                print(f"    ... and {len(page.lines) - 5} more lines")

        # Analyze selection marks
        if page.selection_marks:
            print(f"  Selection marks detected: {len(page.selection_marks)}")
            for selection_mark in page.selection_marks:
                print(
                    f"    Selection mark is '{selection_mark.state}' "
                    f"with confidence {selection_mark.confidence}"
                )

    # Analyze tables
    if result.tables:
        print("\n----Analyzing Tables----")
        for table_idx, table in enumerate(result.tables):
            print(
                f"\n📊 Table #{table_idx + 1} has {table.row_count} rows and {table.column_count} columns"
            )
            for cell in table.cells[:10]:  # Show first 10 cells
                print(
                    f"  Cell[{cell.row_index}][{cell.column_index}]: '{cell.content}'"
                )
            if len(table.cells) > 10:
                print(f"  ... and {len(table.cells) - 10} more cells")

    print("\n" + "="*50)
    print("✅ Invoice analysis complete!")
    print("="*50)


if __name__ == "__main__":
    from azure.core.exceptions import HttpResponseError
    from dotenv import find_dotenv, load_dotenv

    try:
        load_dotenv(find_dotenv())
        analyze_invoice_from_local_file()
    except HttpResponseError as error:
        # Examples of how to check an HttpResponseError
        if error.error is not None:
            if error.error.code == "InvalidImage":
                print(f"Received an invalid image error: {error.error}")
            elif error.error.code == "InvalidRequest":
                print(f"Received an invalid request error: {error.error}")
            raise
        if "Invalid request".casefold() in error.message.casefold():
            print(f"Uh-oh! Seems there was an invalid request: {error}")
        raise

# Next steps:
# Learn more about Invoice model: https://aka.ms/di-invoice
# Find more sample code: https://aka.ms/doc-intelligence-samples
