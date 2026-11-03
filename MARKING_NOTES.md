# Marking notes

> Template: fill this in yourself after the code works, based on what your code actually does. Then delete this line.

For each field: how it is located, why that is robust, and what would break it.

## Header fields

| Field | How it is located | Why that is robust | What would break it |
|---|---|---|---|
| `document_type` | | | |
| `document_number` | | | |
| `document_date` | | | |
| `service_date` | | | |
| `due_date` | | | |
| `currency` | | | |

## Supplier

| Field | How it is located | Why that is robust | What would break it |
|---|---|---|---|
| `supplier.name` | | | |
| `supplier.vat_id` | | | |

## Buyer

| Field | How it is located | Why that is robust | What would break it |
|---|---|---|---|
| `buyer.name` | | | |
| `buyer.street` | | | |
| `buyer.postal_code` | | | |
| `buyer.city` | | | |
| `buyer.customer_number` | | | |

## References

| Field | How it is located | Why that is robust | What would break it |
|---|---|---|---|
| `order_reference` | | | |
| `delivery_note_number` | | | |
| `referenced_invoice` | | | |

## Line items

| Field | How it is located | Why that is robust | What would break it |
|---|---|---|---|
| `line_items[].position` | | | |
| `line_items[].article_number` | | | |
| `line_items[].description` | | | |
| `line_items[].quantity` | | | |
| `line_items[].unit` | | | |
| `line_items[].unit_price` | | | |
| `line_items[].price_unit` | | | |
| `line_items[].discount_percent` | | | |
| `line_items[].line_total` | | | |
| `line_items[].vat_rate` | | | |

## Totals

| Field | How it is located | Why that is robust | What would break it |
|---|---|---|---|
| `totals.net_by_vat_rate` | | | |
| `totals.vat_by_vat_rate` | | | |
| `totals.net_total` | | | |
| `totals.vat_total` | | | |
| `totals.gross_total` | | | |

## Cash discount

| Field | How it is located | Why that is robust | What would break it |
|---|---|---|---|
| `cash_discount.percent` | | | |
| `cash_discount.until` | | | |
| `cash_discount.amount` | | | |

## Layout change (max. 200 words)

**INV-05 is the same supplier after a layout change. What did you have to change, and how did you structure your code so that supporting the new layout did not break the old one?**

TODO
