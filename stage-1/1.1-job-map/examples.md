# Three job maps

The three real ads of post 1.1, open on December 29, 2026, in other words and without the names of
the companies. Make your own map before you read them.

| Part of the job | Ad 1 | Ad 2 | Ad 3 |
|---|---|---|---|
| Source systems | Data from other companies, mentioned once | Advises the teams that own the databases, so that they share their data well | Ad platforms, health claims, a CRM, and data vendors |
| Storage | BigQuery | Snowflake, Databricks, or similar | Snowflake |
| Ingestion | Not mentioned | Writes the libraries that other teams use to move and process data | Pipelines into Snowflake |
| Transformation | Most of the ad: tables with tests and documentation, in dbt | Models and metrics for data scientists | dbt in three layers, and one identity for each entity |
| Serving | Tables for analysis, experiments, and models | An app where analysts create and fix their own pipelines | Dashboards, reports for clients, and AI agents |

| What holds it up | Ad 1 | Ad 2 | Ad 3 |
|---|---|---|---|
| Security | Not mentioned | Access control and usage audits | Personal and health data, access control |
| Data management | Tests, documentation, team standards | Quality, catalog, and lineage | Quality tests and lineage |
| DataOps | Monitoring and CI/CD | Observability | Monitoring and CI/CD |
| Data architecture | Not mentioned | Components that others can reuse | Layers and dimensional models |
| Orchestration | Not mentioned | Airflow | Airflow |
| Software engineering | Version control | Python or Java, Git, Docker | Python services on AWS |

| | Ad 1 | Ad 2 | Ad 3 |
|---|---|---|---|
| Years | 2 or more | 7 or more | 4 to 7 |
| Type | A | B | A, with some B |
| Who uses the result | The company | The company | The company and its clients |
| The question for the interview | Who brings the data, and who runs the pipelines? | How many teams use the libraries today? | How many people do all of this? |
