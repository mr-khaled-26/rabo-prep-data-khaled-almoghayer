# Answers — Block 3

Write two to five sentences per question, in your own words. Use the words of the vacancy.

## Part A — Infrastructure as Code
1. What is Infrastructure as Code (IaC)? Which problem does it solve, compared with clicking in the Azure portal?
2. What does `bicep build` make? Who or what reads that file?
3. Why does the storage account have `isHnsEnabled: true`? What is the difference between Azure Data Lake Storage Gen2 and normal Blob Storage?
4. Why is a secret (a password or a key) never in your code or in your pipeline file? Where does it go, and how does a pipeline get it?
5. What does `what-if` show? Why does a team run it before every deployment to production?

## Part B — Pipelines and scripts
6. Give four differences between `.github/workflows/ci.yml` and `azure-pipelines.yml`.
7. Why does the pipeline run `./scripts/check.sh` and not all the commands one by one?
8. Why does `check.ps1` look at `$LASTEXITCODE` after every program, while `check.sh` only needs `set -e`?

## Part C — Orchestration
9. Your job runs twice by mistake. What happens to bronze, silver and gold? Why?
10. Draw (or write) the same job in Azure Data Factory. Which Data Factory word belongs to: job, task, "depends on", schedule, the volume `raw`?
11. Does our job do ETL or ELT? Explain the difference.

## Part D — Expose data
12. Why do we give other teams an API on the gold data, and not direct access to the storage? What does Azure API Management add in front of the API?
