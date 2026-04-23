![github](https://img.shields.io/badge/github-repo-blue?logo=github)
![ai](https://img.shields.io/badge/physical_ai-rag-green)
[![followme](https://img.shields.io/badge/followme-venergiac-red)](https://venergiac.substack.com/)

# LEI Demonstrator

ref: Dehury, C.K., Kushwaha, S.S., Zhang, Q., Saleh, A., & Donta, P.K. (2026). LLM-assisted Agentic Edge Intelligence Framework. arXiv:2604.09607v1 [cs.DC]. Indian Institute of Science Education and Research Berhampur / Peking University / University of Oulu / Stockholm University.


The code introduces the LLM-assisted Edge Intelligence (LEI) framework, a novel agentic architecture that addresses a critical gap in Industrial IoT and edge computing deployments: the inability of static, hard-coded edge analytics to autonomously adapt to changing data distributions, new sensing modalities, and evolving operational goals without manual redeployment. The LEI framework leverages cloud-hosted Large Language Models (LLMs) as cognitive orchestrators to dynamically generate, validate, and deploy lightweight Python programs onto resource-constrained edge devices — eliminating the need for manually specified business logic.

lei-demonstrator/
├── docker-compose.yml
├── cloud_llm_service/
│   ├── Dockerfile
│   └── app.py          # Flask API simulating LLM code generation
├── edge_device/
│   ├── Dockerfile
│   └── lei_core.py     # LEI Core: task gen, code gen, validate, execute
└── data/
    └── sample_data.csv # Simulated IoT sensor data

# How to Run
## 1. Generate sample data
     python generate_data.py

## 2. Build and start all services
     docker-compose up --build
## 3. The edge device will automatically:
    - Connect to the Cloud LLM service
    - Generate tasks for temp_humidity data
    - Generate Python analytics code
    - Validate code locally
    - Execute and publish results

## 4. To test different data types:

    docker-compose run -e DATA_TYPE=air_quality edge-device
