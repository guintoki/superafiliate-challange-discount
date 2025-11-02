# Cereal Shop Discount API - Guintoki

A RESTful API that calculates shopping cart prices with a "Buy X Get Y" promotional discount.

## Discount Rules

- Purchase any item from: **Peanut Butter, Cocoa, or Fruity**
- Get **50% off** on one item from: **Banana Cake, Cocoa, or Chocolate**
- If multiple eligible items exist, discount applies to the cheapest one

## Requirements

- Python 3.8 or higher
- pip (Python package manager)

## Installation and Setup

1. **Create and activate a virtual environment** (optional but recommended):

```bash
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

## Running the Application

Start the API server:

```bash
uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

## Testing the API

Access the interactive documentation at: **http://localhost:8000/docs**

### Example Request

**Endpoint:** `POST /api/calculate`

```json
{
  "cart": {
    "reference": "2d832fe0-6c96-4515-9be7-4c00983539c1",
    "lineItems": [
      { "name": "Peanut Butter", "price": "39.0", "sku": "PEANUT-BUTTER" },
      { "name": "Fruity", "price": "34.99", "sku": "FRUITY" },
      { "name": "Chocolate", "price": "32", "sku": "CHOCOLATE" }
    ]
  }
}
```

### Example Response

```json
{
  "reference": "2d832fe0-6c96-4515-9be7-4c00983539c1",
  "line_items": [
    {
      "sku": "PEANUT-BUTTER",
      "name": "Peanut Butter",
      "original_price": "39.00",
      "discounted_price": "39.00",
      "discount_applied": "0.00"
    },
    {
      "sku": "FRUITY",
      "name": "Fruity",
      "original_price": "34.99",
      "discounted_price": "34.99",
      "discount_applied": "0.00"
    },
    {
      "sku": "CHOCOLATE",
      "name": "Chocolate",
      "original_price": "32.00",
      "discounted_price": "16.00",
      "discount_applied": "16.00"
    }
  ],
  "total_original_price": "105.99",
  "total_discount_applied": "16.00",
  "final_price": "89.99"
}
```

**app build by guintoki using Flask**
