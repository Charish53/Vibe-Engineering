import logging

logger = logging.getLogger(__name__)

def calculate_discount(price: float, customer_type: str) -> float:
    """Calculate discount based on customer type with logging.
    
    Simple, direct implementation that meets the original requirements
    without unnecessary complexity.
    """
    
    logger.info(f"Calculating discount for {customer_type}, price: ${price}")
    
    # Simple discount logic - no need for strategy pattern
    discount_rates = {
        'premium': 0.15,
        'regular': 0.05,
        'vip': 0.25,
        'student': 0.10
    }
    
    # Get discount rate, defaulting to regular customer rate
    rate = discount_rates.get(customer_type, 0.05)
    discount = price * rate
    
    logger.info(f"Discount calculated: ${discount:.2f} ({rate*100}% rate)")
    
    return discount