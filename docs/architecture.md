# FinCore – System Architecture

## 1. Project Overview

FinCore is an educational digital wallet and
payment processing platform.

It allows customers to:

- Register and log in.
- Create digital wallets.
- Add simulated funds.
- Add beneficiaries.
- Transfer simulated money.
- View account statements.
- Raise transaction disputes.

No real money is processed.

## 2. Architecture

```text
             CUSTOMER
                 |
                 v
         STREAMLIT FRONTEND
                 |
                 v
           FASTAPI BACKEND
                 |
       -----------------------
       |          |          |
       v          v          v
   AUTH       WALLET      TRANSFER
   MODULE     MODULE      MODULE
       |          |          |
       -----------------------
                 |
                 v
          LEDGER SERVICE
                 |
                 v
          SQLITE DATABASE
                 |
       ---------------------
       |         |         |
       v         v         v
     USERS    WALLETS   LEDGER