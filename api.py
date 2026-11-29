from fastapi import FastAPI, HTTPException
import requests

from lookup import lookup_product

app = FastAPI() #By assigning FastAPI() to the variable app, you create the main object that connects your Python functions to web URLs and handles incoming HTTP requests.

@app.get("/health")
def health():
    return{"status":"UP"}

@app.get("/products/{barcode}")
def get_product(barcode: str):
    try:
        product = lookup_product(barcode)
    except requests.RequestException:
        raise HTTPException(
                    status_code=502, 
                    detail="Couldn't reach Open Food Facts",
                )
    if product is None:
          raise HTTPException(
            status_code=404, # or simply 404
            detail=f"No product found for barcode {barcode}",
        )
    return product