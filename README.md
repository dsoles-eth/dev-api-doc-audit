# Dev API Documentation Audit

![Python Version](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-blue.svg)
![GitHub Stars](https://img.shields.io/github/stars/username/dev-api-doc-audit.svg)

**Automate your API documentation quality assurance.** `dev-api-doc-audit` is a comprehensive CLI tool designed to audit API documentation for completeness, consistency, and adherence to best practices. Tailored for backend developers, API designers, and DevOps engineers, this tool ensures your developer contracts are reliable, accurate, and production-ready before release.

## Features

*   **Multi-Format Support:** Load and validate OpenAPI (Swagger) schemas from local files or remote URLs (YAML/JSON).
*   **Endpoint Validation:** Ensures every declared endpoint includes required descriptions, parameters, and example payloads.
*   **Parameter Consistency:** Audits naming conventions and type definitions across all endpoints to prevent client integration errors.
*   **Response Verification:** Checks that example responses match schema definitions and include all required fields.
*   **Deprecation Tracking:** Identifies deprecated endpoints and generates automated migration paths for affected clients.
*   **Health Scoring:** Calculates a quantitative health score based on documentation coverage and quality metrics.
*   **Flexible Reporting:** Generates formatted reports in Markdown, JSON, or HTML suitable for CI/CD pipelines and stakeholder reviews.

## Installation

Install the package from PyPI using pip:

```bash
pip install dev-api-doc-audit
```

*Requirements:* Python 3.8+ and network access for remote schema loading.

## Quick Start

Here is a minimal example of how to audit a local OpenAPI specification and generate a health report.

```bash
dev-api-doc-audit scan \
    --spec ./docs/openapi.yaml \
    --format markdown \
    --output ./reports/api_health.md
```

**Output:** A structured Markdown report detailing the API health score, failed validations, and recommended fixes.

## Usage

The CLI tool supports various flags to customize the audit process and output.

### Basic Scan
Scan a local schema file and output results to JSON for CI/CD integration.
```bash
dev-api-doc-audit audit --spec ./specs/v1.yaml --format json --fail-on-errors
```

### Remote Validation
Audit an API specification hosted directly on a remote server.
```bash
dev-api-doc-audit scan \
    --spec https://api.company.com/openapi.json \
    --format html \
    --output ./report.html
```

### Parameter & Deprecation Checks
Focus specifically on