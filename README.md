# StockFlow – Inventory Management System (Case Study)


Below word link has both the case study question and answers in tabwise

> https://docs.google.com/document/d/1FRfw2jiBkToE3Vr0UFXCbpeGUmhp4AxzWcLElf3eneY/edit?tab=t.fdhmy1lz1x4z 


## Overview

This repository contains my solution to the **StockFlow B2B Inventory Management System** case study.  
The goal of this exercise was to evaluate **backend problem-solving, database design, API design, and reasoning under incomplete requirements**.

The submission focuses on:

- Correctness and data integrity
- Clear business logic
- Scalability considerations
- Explicit documentation of assumptions

>  Note: This is a **design and reasoning exercise**, not a fully deployed application.



## Contents

```

├── README.md              # This file
├── Part1_Code_Review.md   # Code review & debugging
├── Part2_Database_Design.md
└── Part3_API_Implementation.md

```

## Project Structure

```
stockflow/
├── app.py
├── models.py
├── api/
│   ├── __init__.py
│   ├── products.py
│   └── alerts.py

```

## Part 1: Code Review & Debugging

### Objective
Review a faulty product-creation API endpoint and identify production-critical issues.

### What’s Covered
- Identification of real production bugs
- Business impact analysis
- Corrected, production-safe implementation
- Transaction handling and rollback
- Input validation and data integrity

### Key Focus Areas
- Atomic database transactions
- Platform-wide SKU uniqueness
- Inventory consistency
- Clear error handling


## Part 2: Database Design

### Objective
Design a scalable, multi-tenant database schema for a B2B inventory system.

### What’s Covered
- Multi-tenant SaaS isolation
- Products across multiple warehouses
- Inventory tracking with audit history
- Supplier relationships
- Bundle (composite product) support

### Design Principles
- Referential integrity via foreign keys
- Data correctness via constraints
- Query performance via indexing
- Explicit identification of missing requirements


## Part 3: Low-Stock Alerts API

### Objective
Implement an API endpoint to return low-stock alerts per company.

### Endpoint
```

GET /api/companies/{company_id}/alerts/low-stock

```

### Business Rules Implemented
- Per-product low-stock thresholds
- Recent sales activity filtering
- Multi-warehouse aggregation
- Reserved inventory handling
- Supplier information for reordering

### Response Includes
- Product and warehouse details
- Current stock vs threshold
- Estimated days until stockout
- Supplier contact information


## Assumptions

Due to intentionally incomplete requirements, the following assumptions were made and documented:

- “Recent sales activity” = last 30 days
- Low-stock threshold stored at product level
- First linked supplier treated as primary supplier
- Available stock = `quantity - reserved_quantity`

These assumptions are explicitly documented to support discussion during the live interview.


## Technology Choices

- **Language:** Python  
- **Framework:** Flask  
- **ORM:** SQLAlchemy  
- **Database:** Relational (PostgreSQL-style SQL assumed)



## Running the Code

This submission is **not intended to be run directly**.

It focuses on:
- Design correctness
- Code clarity
- Production-safe patterns

With proper models, configuration, and database setup, the code can be executed without architectural changes.



## Evaluation Focus

This solution was designed to demonstrate:
- Backend engineering fundamentals
- Data modeling skills
- API design clarity
- Handling of ambiguity
- Communication and documentation



## Final Notes

This case study reflects how I approach real-world backend problems:

- Make safe assumptions
- Avoid over-engineering
- Prioritize data integrity
- Document decisions clearly

