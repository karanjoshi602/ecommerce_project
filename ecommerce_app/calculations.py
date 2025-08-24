def calculate_total_price(prices, quantities):
    return sum(p * q for p, q in zip(prices, quantities))
