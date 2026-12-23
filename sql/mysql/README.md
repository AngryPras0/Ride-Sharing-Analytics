# Optional MySQL Workbench pathway

The delivered SQLite database and 21 query outputs were executed and checked. This MySQL 8.0+ port is provided for the institute's specified software, but has not been executed against a MySQL server in this environment.

1. In MySQL Workbench, connect to a local instance you control and execute `schema.sql`.
2. Use Table Data Import Wizard on the five CSVs in `data/processed/` in order: Drivers, Users, Rides, Payments, SupportTickets. Use existing empty tables; never overwrite production data. Do not add a unique UserID constraint. Verify counts 320, 1200, 5200, 2200 and 240.
3. Open and execute `business_analysis.sql`, selecting the `ridesharing_portfolio` schema. Q05 should return 57, Q03 should return 320 and Q17 should return three rows. Cross-check with `../results`.
4. To use MySQL as the Power BI source, in Desktop's Transform data, replace the Source step of each of the five core queries with the corresponding table from **Get data → MySQL database**. Use the SQL server you control, select the schema and preserve the existing column names and types. The UserKeys and Calendar queries depend on those core queries. Recheck all six relationships and validation targets. The default PBIP uses the same cleaned snapshot directly and does not require a server or credentials.
5. Never put server credentials, private data, or a local database connection string into a public repository.
