# Solar PAYGo Data Desk (synthetic project)

A project simulation of part of the work I did at Sunkin. Includes data modelling, quality checks, automation, and ticket triage.

> No actual customer or company data was used for this project. All the data here is synthetic 

## Project status
- [x] Phase 1: Synthetic data generation and quality profiling
- [ ] Phase 2: dbt models and tests
- [ ] Phase 3: Dashboards
- [ ] Phase 4: Automated quality checks
- [ ] Phase 5: Data Desk simulation (triage playbook, SLA metrics)
- [ ] Phase 6: Query review gallery

## Data model
Table	Key columns
regions	region_id, region_name
agents	agent_id, agent_name, region_id, hire_date
customers	customer_id, customer_name, phone, agent_id, region, signup_date
devices	device_id, customer_id, product, cash_price, daily_rate, term_days, activation_date
payments	payment_id, device_id, payment_date, amount, channel, loaded_at

## Planted data quality issues
Six issues were deliberately introduced, found with SQL and documented in
`notes/data_issues.md`.

## How to run
1. `pip install pandas numpy faker duckdb`
2. `python scripts/generate_data.py`
3. `python scripts/load_raw.py`
4. `python scripts/run_sql.py sql/02_quality_checks.sql`