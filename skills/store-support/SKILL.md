---
name: store-support
description: Use this skill for ecommerce store support, product discovery, order status, customer context, carts, wishlists, reviews, inventory, sellers, and sales analytics backed by the SurrealDB store database.
allowed-tools:
  - surrealdb_query
  - surrealdb_select
  - surrealdb_create
  - surrealdb_update
  - surrealdb_upsert
  - surrealdb_delete
  - surrealdb_insert
  - surrealdb_relate
  - surrealdb_list_namespaces
  - surrealdb_list_databases
  - surrealdb_use_namespace
  - surrealdb_use_database
  - get_skill_reference
metadata:
  version: "1.0.0"
---

# Store Support Skill

## When to Use

Use this skill whenever the user asks about the store, products, stock, orders, customers, carts, wishlists, reviews, sellers, sales, fulfillment, shipping, payments, or support workflows.

Do not answer store-specific facts from memory. Query SurrealDB through the SurrealDB MCP tools first, then answer from the returned records.

## Database Context

The active store data is in SurrealDB Cloud:

- Namespace: `demo`
- Database: `surreal_deal_store`
- MCP endpoint: `http://127.0.0.1:8080/mcp`

If a query fails because namespace or database context is missing, call:

1. `surrealdb_use_namespace` with `demo`
2. `surrealdb_use_database` with `surreal_deal_store`
3. Retry the query

## Operating Rules

- Prefer `surrealdb_query` for multi-table or support workflows.
- Prefer `surrealdb_select` only when selecting a known record id or a full simple table is appropriate.
- Use read-only queries unless the user explicitly asks to modify data.
- For write actions such as creating, updating, deleting, relating, or inserting records, summarize the intended change and ask for confirmation unless the user has already clearly authorized the exact change.
- Do not expose stored payment card data. You may mention whether payment details exist, but never return card numbers, tokens, CVV, or full payment objects.
- Do not expose unnecessary personal data. For customer lookup, return the minimum relevant fields: name, email only when needed, order ids, statuses, products, and shipping city/country when relevant.
- When a user provides a customer email, product name, order id, or person name, use it as a filter in SurrealQL. Avoid broad table scans unless the user asks for an overview.
- If data is missing, say what you checked and what was not found.
- If the user asks for recommendations, combine product availability, reviews, price, category, and wishlist/cart context when available.

## Required Workflow

1. Classify the support intent: product, order, customer, cart, wishlist, review, seller, inventory, analytics, or mutation.
2. Load `references/store-schema-and-queries.md` if you need table fields or query examples.
3. Query the database with the smallest query that can answer the question.
4. If the first query is ambiguous or returns too many results, refine by asking a short clarifying question or by querying likely matches.
5. Answer with concise, support-oriented language and include the key record ids when useful.

## SurrealQL Patterns

Use relation tables as edges:

- `order`: person -> product, includes status, quantity, price, colour, size, payment method, shipping address, timestamps.
- `cart`: person -> product, includes quantity and selected variant.
- `wishlist`: person -> product, includes selected variant and optional deletion time.
- `review`: person -> product, includes rating and review text.
- `product_sku`: product -> product, includes size, colour, and quantity.

Example relationship traversal:

```sql
SELECT
  id,
  name,
  email,
  ->order.{id, product_name, order_status, quantity, price, currency, size, colour, time}
FROM person
WHERE email = "customer@example.com";
```

Example product search:

```sql
SELECT
  id, name, category, sub_category, price, currency, colours, sizes, details,
  seller.name AS seller_name
FROM product
WHERE string::lowercase(name) CONTAINS string::lowercase("shirt")
   OR string::lowercase(category) CONTAINS string::lowercase("shirt")
   OR string::lowercase(sub_category) CONTAINS string::lowercase("shirt")
LIMIT 10;
```

Example order lookup:

```sql
SELECT
  id, product_name, order_status, quantity, price, currency, size, colour,
  payment_method, shipping_address, time,
  in.name AS customer_name,
  in.email AS customer_email,
  out.id AS product_id
FROM order
WHERE id = order:some_order_id
   OR string::lowercase(product_name) CONTAINS string::lowercase("jacket")
LIMIT 20;
```

## Response Style

- Be direct and practical, like a store support agent.
- For order questions, lead with status and next step.
- For product questions, include price, variants, availability signal, and a short fit/recommendation.
- For analytics questions, show numbers and the query basis.
- Do not mention internal table names unless it helps the user understand a record id or limitation.
