# Real-World Data Sources Research

**1. SAP (Fuel Data)**
* **Research:** SAP exports are notoriously unfriendly. German column headers (`BUKRS`, `WERKS`, `MENGE`) are standard even in English setups. Dates are often exported as `YYYYMMDD` strings without delimiters. 
* **Sample Data:** My sample data reflects standard SAP material ledger exports, including unit inconsistencies (Gallons vs Liters).
* **Failure Point:** In a real deployment, if a client uses custom Z-tables or non-standard material codes, the material descriptions might be blank, requiring a secondary lookup table that we currently don't have.

**2. Utility Portal (Electricity)**
* **Research:** Utility billing cycles almost never align with calendar months (e.g., March 15 - April 14). They also include Tariff codes which dictate pricing but are irrelevant for carbon calculations.
* **Sample Data:** My sample data includes misaligned start/end dates and cross-unit usage (kWh vs MWh).
* **Failure Point:** Real deployments often suffer from estimated reads vs. actual reads. We would eventually need a flag to identify if a meter reading was an estimate.

**3. Corporate Travel (Navan/Concur API)**
* **Research:** Travel APIs return highly nested JSON. A single "Trip" often contains multiple "Legs" (e.g., a layover). Seat classes matter significantly for emissions (Business class takes up more space and thus accounts for more fuel).
* **Sample Data:** Modeled as a flattened webhook payload providing trip distance, units, and cabin class.
* **Failure Point:** In a real deployment, canceled flights or re-bookings would result in duplicate/updated webhook payloads. Our current model does not handle webhook idempotency (updates to existing trips).