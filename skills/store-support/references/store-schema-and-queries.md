# Store Schema and Query Reference

This SurrealDB store uses namespace `demo` and database `surreal_deal_store`.

## Tables

### person

Customer records.

Important fields:

- `id`
- `name`, `first_name`, `last_name`
- `email`, `phone`
- `address`
- `address_history`
- `payment_details`

### product

Catalog records.

Important fields:

- `id`
- `name`
- `category`, `sub_category`
- `price`, `currency`
- `colours`, `sizes`
- `details`
- `images`
- `seller`

### seller

Seller records.

Important fields:

- `id`
- `name`
- `email`
- `addresses`
- `website.main`, `website.store`, `website.docs`

### order

Relation table from `person` to `product`.

Important fields:

- `id`
- `in` customer record
- `out` product record
- `product_name`
- `order_status`
- `quantity`
- `price`, `currency`
- `size`, `colour`
- `payment_method`
- `shipping_address`
- `time.created_at`, `time.processed_at`, `time.shipped_at`, `time.updated_at`

Statuses known from functions and indexes include fulfillment states such as `processed` and `shipped`; treat all other statuses as not fully fulfilled.

### cart

Relation table from `person` to `product`.

Important fields:

- `in`, `out`
- `product_name`
- `quantity`
- `price`, `currency`
- `size`, `colour`
- `time`

### wishlist

Relation table from `person` to `product`.

Important fields:

- `in`, `out`
- `size`, `colour`
- `time.created_at`
- `time.deleted_at`

Use `WHERE time.deleted_at IS NONE` for active wishlist items.

### review

Relation table from `person` to `product`.

Important fields:

- `in`, `out`
- `rating`
- `review_text`
- `time`

There is a full-text index on `review_text`.

### product_sku

Relation table for product variant inventory.

Important fields:

- `in`, `out`
- `size`, `colour`
- `quantity`

### Summary Tables and Functions

- `monthly_sales`: `month`, `sum_sales`, `number_of_orders`, `currency`
- `avg_product_review`: `product_id`, `product_name`, `avg_review`, `number_of_reviews`
- `fn::number_of_unfulfilled_orders()`
- `fn::pound_to_usd($price)`

## Common Queries

### Customer by Email

```sql
SELECT
  id, name, email, phone, address,
  ->order.{id, product_name, order_status, quantity, price, currency, size, colour, time},
  ->cart.{id, product_name, quantity, price, currency, size, colour, time},
  ->wishlist[WHERE time.deleted_at IS NONE].{id, out, size, colour, time}
FROM person
WHERE string::lowercase(email) = string::lowercase("customer@example.com")
LIMIT 1;
```

### Customer by Name

```sql
SELECT id, name, email, phone
FROM person
WHERE string::lowercase(name) CONTAINS string::lowercase("Jane")
LIMIT 10;
```

### Order Lookup

```sql
SELECT
  id,
  in.id AS customer_id,
  in.name AS customer_name,
  in.email AS customer_email,
  out.id AS product_id,
  product_name,
  order_status,
  quantity,
  price,
  currency,
  size,
  colour,
  payment_method,
  shipping_address,
  time
FROM order
WHERE id = order:ORDER_ID
LIMIT 1;
```

If the user gives a plain string and not a record id:

```sql
SELECT
  id, in.name AS customer_name, in.email AS customer_email,
  product_name, order_status, quantity, price, currency, size, colour, time
FROM order
WHERE string::lowercase(string::concat(id)) CONTAINS string::lowercase("ORDER_FRAGMENT")
   OR string::lowercase(product_name) CONTAINS string::lowercase("ORDER_FRAGMENT")
LIMIT 20;
```

### Product Search

```sql
SELECT
  id, name, category, sub_category, price, currency, colours, sizes, details,
  images[0].url AS primary_image,
  seller.name AS seller_name
FROM product
WHERE string::lowercase(name) CONTAINS string::lowercase("SEARCH")
   OR string::lowercase(category) CONTAINS string::lowercase("SEARCH")
   OR string::lowercase(sub_category) CONTAINS string::lowercase("SEARCH")
LIMIT 10;
```

### Product Detail with Reviews and Inventory

```sql
SELECT
  id, name, category, sub_category, price, currency, colours, sizes, details, images,
  seller.{id, name, email, website},
  <-review.{rating, review_text, time, in.name AS reviewer},
  ->product_sku.{size, colour, quantity}
FROM product
WHERE id = product:PRODUCT_ID
LIMIT 1;
```

If inventory edges are modeled in the opposite direction in current data, run:

```sql
SELECT <-product_sku.{size, colour, quantity} FROM product WHERE id = product:PRODUCT_ID;
```

### Active Cart for Customer

```sql
SELECT
  id, name, email,
  ->cart.{id, out.id AS product_id, product_name, quantity, price, currency, size, colour, time}
FROM person
WHERE string::lowercase(email) = string::lowercase("customer@example.com")
LIMIT 1;
```

### Active Wishlist for Customer

```sql
SELECT
  id, name, email,
  ->wishlist[WHERE time.deleted_at IS NONE].{
    id,
    out.id AS product_id,
    out.name AS product_name,
    out.price AS price,
    out.currency AS currency,
    size,
    colour,
    time
  }
FROM person
WHERE string::lowercase(email) = string::lowercase("customer@example.com")
LIMIT 1;
```

### Reviews for Product

```sql
SELECT
  id,
  in.name AS reviewer,
  out.name AS product_name,
  rating,
  review_text,
  time.created_at AS created_at
FROM review
WHERE out = product:PRODUCT_ID
ORDER BY time.created_at DESC
LIMIT 20;
```

### Product Review Summary

```sql
SELECT product_id, product_name, avg_review, number_of_reviews
FROM avg_product_review
WHERE product_id CONTAINS product:PRODUCT_ID
LIMIT 1;
```

### Open Fulfillment Count

```sql
RETURN fn::number_of_unfulfilled_orders();
```

Fallback:

```sql
SELECT count() AS count
FROM order
WHERE order_status NOTINSIDE ["processed", "shipped"]
GROUP ALL;
```

### Monthly Sales

```sql
SELECT month, sum_sales, number_of_orders, currency
FROM monthly_sales
ORDER BY month DESC
LIMIT 12;
```

### Recent Orders Needing Attention

```sql
SELECT
  id, in.name AS customer_name, in.email AS customer_email,
  product_name, order_status, quantity, price, currency, time.created_at AS created_at
FROM order
WHERE order_status NOTINSIDE ["processed", "shipped"]
ORDER BY time.created_at DESC
LIMIT 20;
```

## Support Answer Checklist

- Mention the record id when the user may need follow-up.
- For orders, include status, item, quantity, and relevant timestamp.
- For product questions, include price, currency, sizes/colours, seller, and review signal when available.
- For customer questions, keep personal data minimal.
- For write requests, ask for confirmation before mutating records.
