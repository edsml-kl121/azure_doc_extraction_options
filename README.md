### Setup

You must be assigned with "Contributor" and "User Access Adminstrator role" inorder to complete this lab. Additionally, do note that there is a quota limit per instance. If for some reason the quota is reached please choose an alternative region from eastus to other regions such as eastus2, etc. Change this inside parameters.bicepparam & deploy_api.sh file


1. Create a resource group called "rg-doc-lab"
2. Create a Foundry resource with the name "<your-name>-docintelligence-workshop" in 'swedencentral' inside your "rg-doc-lab". Then enable public access (Leave default options)
3. Go and deploy "gpt-4.1" with global deployments. Please create a `.env` file and follow the format from `env-template`


4. Register for a GitHub account and Launch GitHub codespace, by creating a github repository.
```
python -m venv venv
source venv/bin/activate
pip install -r requirement.txt
```

### LAB 1 Document intelligence

```
cd 01_document_intelligence
python layout.py
python invoice.py
```

### LAB 2 Document intelligence

```
cd 02_content_understanding
python main.py
```

### LAB 3 Gen AI

```
cd 03_gen_ai
python image_analysis_structured.py
```