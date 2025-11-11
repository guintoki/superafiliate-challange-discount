from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from decimal import Decimal, ROUND_HALF_UP

# IMPROVEMENT: Move models to separate file (e.g., models.py)
class LineItem(BaseModel):
    name: str
    price: str
    sku: str

class Cart(BaseModel):
    reference: str
    lineItems: List[LineItem]

class CartInput(BaseModel):
    cart: Cart


class DiscountedLineItem(BaseModel):
    sku: str
    name: str
    original_price: str
    discounted_price: str
    discount_applied: str

class CartOutput(BaseModel):
    reference: str
    line_items: List[DiscountedLineItem]
    total_original_price: str
    total_discount_applied: str
    final_price: str

# IMPROVEMENT: Move config to separate file (e.g., config.py) or environment variables
DISCOUNT_CONFIG = {
    "prerequisite_skus": ["PEANUT-BUTTER", "COCOA", "FRUITY"],
    "eligible_skus": ["BANANA-CAKE", "COCOA", "CHOCOLATE"],
    "discount_unit": "percentage",
    "discount_value": "50.0"
}

def format_price(value: Decimal) -> str:
    return str(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

# IMPROVEMENT: Move to separate service file (e.g., services/discount_service.py)
def calculate_cart_price(cart: Cart) -> CartOutput:
    items = cart.lineItems
    
    processed_items = []
    for item in items:
        processed_items.append({
            "sku": item.sku,
            "name": item.name,
            "price": Decimal(item.price),
            "original_index": len(processed_items)
        })

    # BUG: This doesn't handle the case where a single item is both prerequisite AND eligible
    # Example: A cart with only one COCOA item incorrectly gets a discount
    # FIX: Need to ensure at least 2 items when an SKU is in both lists, or
    #      count prerequisite items separately from eligible items
    has_prerequisite = False
    skus_in_cart = {item['sku'] for item in processed_items}
    
    for sku in DISCOUNT_CONFIG["prerequisite_skus"]:
        if sku in skus_in_cart:
            has_prerequisite = True
            break

    if has_prerequisite:
        eligible_items = []
        for item in processed_items:
            if item['sku'] in DISCOUNT_CONFIG["eligible_skus"]:
                eligible_items.append(item)
        
        # IMPROVEMENT: Add validation to ensure Buy X Get Y logic requires distinct items
        if eligible_items:
            eligible_items.sort(key=lambda x: x['price'])
            cheapest_eligible_item = eligible_items[0]
            
            item_to_discount = processed_items[cheapest_eligible_item['original_index']]
            
            discount_percentage = Decimal(DISCOUNT_CONFIG["discount_value"]) / Decimal('100')
            discount_amount = item_to_discount['price'] * discount_percentage
            item_to_discount['discount'] = discount_amount
            item_to_discount['final_price'] = item_to_discount['price'] - discount_amount

    final_line_items = []
    total_original = Decimal('0')
    total_final = Decimal('0')
    total_discount = Decimal('0')

    for item in processed_items:
        original_price = item['price']
        discount = item.get('discount', Decimal('0'))
        final_price = item.get('final_price', original_price)

        final_line_items.append(DiscountedLineItem(
            sku=item['sku'],
            name=item['name'],
            original_price=format_price(original_price),
            discounted_price=format_price(final_price),
            discount_applied=format_price(discount)
        ))
        
        total_original += original_price
        total_final += final_price
        total_discount += discount

    return CartOutput(
        reference=cart.reference,
        line_items=final_line_items,
        total_original_price=format_price(total_original),
        total_discount_applied=format_price(total_discount),
        final_price=format_price(total_final)
    )

app = FastAPI(
    title="Cereal Shop Discount API",
    description="Calculate shopping cart prices with 'Buy X Get Y' discount",
    version="1.0.0"
)

# IMPROVEMENT: Move routes to separate router file (e.g., routers/cart.py)
@app.post("/api/calculate", response_model=CartOutput)
def calculate_cart_endpoint(input: CartInput):
    # IMPROVEMENT: Add input validation, error handling for invalid prices
    result = calculate_cart_price(input.cart)
    return result

@app.get("/")
def root():
    return {
        "message": "Cereal Shop Discount API",
        "status": "active",
    }

# IMPROVEMENT: Should include tests:
# - Unit tests for calculate_cart_price() function
# - Test for single COCOA edge case (currently failing)
# - Test for multiple eligible items
# - Test for no prerequisites in cart
# - Integration tests for API endpoints
# - Suggested framework: pytest with pytest-cov for coverage