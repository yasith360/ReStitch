# ReStitch — simplified database relationship diagram

```mermaid
erDiagram
    USERS ||--o{ FABRIC_LISTINGS : posts
    USERS ||--o{ FABRIC_REQUESTS : makes
    FABRIC_LISTINGS ||--o{ FABRIC_REQUESTS : receives
    USERS ||--o{ PRODUCTS : creates
    PRODUCTS ||--o{ PRODUCT_ORDERS : receives
    USERS ||--o{ PRODUCT_ORDERS : places
```

### Relationship notes

- Each tailor shop can post many fabric listings.
- Each maker can create many fabric requests and list many products.
- A fabric listing can receive requests from different makers. Each request belongs to one maker and one listing.
- Each product can receive many orders. Each order belongs to one customer and one product.
- The database stores the product price on the order so an old order keeps the price that was used when it was placed.
