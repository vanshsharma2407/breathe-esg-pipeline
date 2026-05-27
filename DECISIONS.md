# Technical Decisions & Scope

**SAP (Subset Chosen: Stationary Combustion Fuel)**
SAP encompasses an entire enterprise. I chose to limit the ingestion scope to fuel procurement (diesel, natural gas). I decided to accept SAP GUI Flat File CSV exports rather than requiring direct BAPI/OData connections, as facilities teams rarely have direct database access to SAP for security reasons.

**Utility Data (Subset Chosen: Grid Electricity)**
I opted to parse Portal CSV exports rather than PDFs or APIs. Regional utilities rarely have accessible APIs, and PDFs are highly prone to formatting changes. The CSV approach is the most realistic "happy path" for a facilities manager.

**Corporate Travel (Subset Chosen: Flights)**
I modeled the ingestion around a JSON payload from a modern travel platform like Navan or Concur. I specifically decided to handle flights and cabin classes, as these have the highest variation in emission factors.

**Questions for the PM:**
1. How do we want to handle cross-month utility billing cycles in our reporting dashboards? Currently, I log the activity date as the *end* of the billing cycle.
2. If a travel API only provides airport codes without distance, should we reject the row entirely or place it in a "Requires Manual Distance" queue?