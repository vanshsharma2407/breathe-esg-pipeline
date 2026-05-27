# Data Model Architecture

The data model for this ingestion engine is designed around a single, undeniable truth: ESG data is inherently messy, but the audit trail cannot be.

**1. Multi-Tenancy (`Tenant` model)**
Every piece of data is tied to a specific `Tenant` via a UUID. This ensures strict isolation between client companies. A row of data cannot exist without belonging to a tenant.

**2. Source of Truth (`DataSource` model)**
Before we parse a single row, we log the upload event. The `DataSource` model acts as the immutable ledger tracking *how* the data got here (SAP, Utility, Travel), *who* uploaded it, and *when*. If an auditor questions a specific emission row, we can trace it directly back to the exact file or API payload that generated it.

**3. The Normalized Schema (`EmissionRecord` model)**
This is where the chaos is tamed. 
* **Scope Categorization:** Every row is strictly enforced as Scope 1, 2, or 3.
* **Unit Normalization:** We do not store raw units. SAP gallons, utility MWh, and travel miles are immediately converted to standard metric baselines (Liters, kWh, Kilometers) upon ingestion. The original raw data is noted in the `notes` field for transparency.
* **Audit Trail:** Every record defaults to a `PENDING` status. An analyst must explicitly transition it to `APPROVED` or `REJECTED`, which logs the user and timestamp of the review.