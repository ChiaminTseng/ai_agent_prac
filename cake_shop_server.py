"""
cake_shop_server.py

Purpose: A MCP server for a cake shop called "Sweet Layers."
Exposes two tools that agents can call to get real data:
  - get_menu() → returns the cake shop's menu and prices
  - get_order_status(order_id) → returns the status of a customer's order
"""

from mcp.server.fastmcp import FastMCP

# Create the MCP server and give it a name
mcp = FastMCP("Sweet Layers Cake Shop")

# Fake menu data
MENU = {
    "chocolate cake": {"price": "$35", "sizes": ["6 inch", "8 inch", "10 inch"], "gluten_free": False},
    "vanilla cake": {"price": "$30", "sizes": ["6 inch", "8 inch", "10 inch"], "gluten_free": False},
    "carrot cake": {"price": "$32", "sizes": ["6 inch", "8 inch"], "gluten_free": True},
    "red velvet cake": {"price": "$38", "sizes": ["6 inch", "8 inch", "10 inch"], "gluten_free": False},
    "lemon cake": {"price": "$33", "sizes": ["6 inch", "8 inch", "10 inch"], "gluten_free": False},
    "strawberry cake": {"price": "$36", "sizes": ["6 inch", "8 inch"], "gluten_free": False},
    "matcha cake": {"price": "$40", "sizes": ["6 inch", "8 inch"], "gluten_free": False},
    "banana cake": {"price": "$28", "sizes": ["6 inch", "8 inch", "10 inch"], "gluten_free": True},
    "black forest cake": {"price": "$42", "sizes": ["8 inch", "10 inch"], "gluten_free": False},
    "cheesecake": {"price": "$45", "sizes": ["6 inch", "8 inch"], "gluten_free": True},
    "coconut cake": {"price": "$34", "sizes": ["6 inch", "8 inch", "10 inch"], "gluten_free": False},
    "tiramisu cake": {"price": "$48", "sizes": ["6 inch", "8 inch"], "gluten_free": False},
}

# Fake order data
ORDERS = {
    "ORD001": {"status": "Baking in progress", "item": "Chocolate cake", "delivery": "Tomorrow 2pm"},
    "ORD002": {"status": "Out for delivery", "item": "Red velvet cake", "delivery": "Today 4pm"},
    "ORD003": {"status": "Ready for pickup", "item": "Carrot cake", "delivery": "N/A - pickup order"},
}

@mcp.tool()
def get_menu() -> str:
    """Returns the full cake shop menu with prices, sizes and gluten free options."""
    result = "🎂 Sweet Layers Cake Shop Menu:\n\n"
    for cake, details in MENU.items():
        gluten_free = "✅ Gluten free" if details["gluten_free"] else "❌ Not gluten free"
        sizes = ", ".join(details["sizes"])
        result += f"- {cake.title()}: {details['price']} | Sizes: {sizes} | {gluten_free}\n"
    return result


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Returns the status of a customer's order given their order ID."""
    order_id = order_id.upper()
    if order_id in ORDERS:
        order = ORDERS[order_id]
        return f"Order {order_id}: {order['item']} — {order['status']}. Delivery: {order['delivery']}"
    else:
        return f"Sorry, we couldn't find order {order_id}. Please double check your order number."


if __name__ == "__main__":
    mcp.run()