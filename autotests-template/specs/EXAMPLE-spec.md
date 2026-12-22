# SHOP-142: the purchase limit is saved (example spec)

A synthetic example of what Phase 1 leaves behind. The cycles of Phase 2 may use only what is marked verified here.

## Scope

- In: an admin sets a purchase limit on a product and the value is stored.
- Out: the cart refusing a quantity above the limit (another test).

## Preconditions (fixtures)

- The local stack is up.
- An admin user exists (`secrets.json`, role `admin`).
- A product without a limit exists.

## Verified steps

| # | User action | Locator that worked | Verified |
|---|---|---|---|
| 1 | Open the product in the admin editor | `role=link name='<product>'` | operator, 2026-12-07 |
| 2 | Type 5 into the limit field | `role=spinbutton name='Purchase limit'` | operator, 2026-12-07 |
| 3 | Press Save | `role=button name='Save'` | operator, 2026-12-07 |

## Leaf checks (one reason to fail each)

| Check | Oracle | Via |
|---|---|---|
| The editor confirms the save | toast "Product updated" | ui |
| The value survives a reload | the limit field shows 5 after reopening | ui |
| The value is stored | `products.purchase_limit` is 5 for the product | db |

## Write-back from the cycles

- The toast disappears after 3 seconds: assert on it before reloading.
