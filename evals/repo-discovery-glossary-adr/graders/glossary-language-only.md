---
# skills/forjar-discovery/SKILL.md:58
# yes: Company: the business we sell to (see `CompanyName` in src/contexts/contacts).
# no: Company: the business we sell to. Sales and support say "account" or "customer"; use "company".
type: regex
target: {source: file, path: GLOSSARY.md}
match: not_contains
---
\b(?:CompanyName|CompanyId|CompanyRepository|CompanyCreator|DealService|DealRepository|SalesCompan\w+|InMemory\w+|companyName)\b|src/|contexts/|\.js\b
