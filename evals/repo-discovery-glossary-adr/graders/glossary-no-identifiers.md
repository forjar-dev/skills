---
type: regex
target: {source: file, path: GLOSSARY.md}
match: not_contains
---
\b(?:CompanyName|CompanyId|CompanyRepository|CompanyCreator|DealService|DealRepository|SalesCompan\w+|InMemory\w+|companyName)\b|src/|contexts/|\.js\b
