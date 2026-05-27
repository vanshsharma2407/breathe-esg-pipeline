# Deliberate Tradeoffs

1. **No PDF Parsing (OCR)**
   I deliberately did not build a PDF parser for utility bills. OCR and regex-based PDF scraping are incredibly brittle. If ConEdison changes their font size or moves a logo, the ingestion breaks. It is an anti-pattern for a 4-day prototype.

2. **No Haversine Distance Calculation**
   For the travel API, I assumed the API provides the flight distance. I deliberately did not build a feature to calculate distances from airport codes (e.g., JFK to LHR). Maintaining a global coordinate database of airports is out of scope for an MVP. If distance is missing, the row is flagged for the analyst.

3. **No Complex Role-Based Access Control (RBAC)**
   While the models support an `uploaded_by` and `reviewed_by` user, I did not build a full JWT-based authentication system with Admin/Analyst/Client roles. For the prototype, the dashboard is open to demonstrate the data flow.