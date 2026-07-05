import asyncio
import logging
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


load_dotenv()
logger = logging.getLogger(__name__)
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


async def call_mcp_tool(tool_name: str, arguments: dict = {}):
    """Connect to the MCP server and call a specific tool."""
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("cake_shop_server.py"))],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)
            return result.content[0].text


async def triage(user_message):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            You are a triage agent for Sweet Layers Cake Shop. Read the user's message and decide
            who should handle it. Reply with ONE word only:
            - "sales" if the user is asking about menu, pricing, cakes, or buying
            - "support" if the user is asking about an order, delivery, or problem

            User message: {user_message}
            """,
        )
        return response.text.strip().lower()
    except Exception:
        logger.exception("Gemini triage failed; using local fallback triage")
        support_keywords = ("ord", "order", "delivery", "pickup", "status", "problem", "late")
        return "support" if any(keyword in user_message.lower() for keyword in support_keywords) else "sales"


async def sales_agent(user_message):
    menu_data = await call_mcp_tool("get_menu")

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            You are a friendly sales agent for Sweet Layers Cake Shop.
            Use ONLY the menu data below to answer the customer's question.
            Never make up prices or items not on the menu.

            Menu data:
            {menu_data}

            Customer message: {user_message}
            """,
        )
        return response.text.strip()
    except Exception:
        logger.exception("Gemini sales agent failed; returning MCP menu fallback")
        if "gluten" in user_message.lower():
            gluten_free_items = [
                line for line in menu_data.splitlines()
                if "Gluten free" in line and "Not gluten free" not in line
            ]
            return "These gluten free cakes are available from the MCP menu tool:\n\n" + "\n".join(gluten_free_items)

        return "Here is the current menu from the MCP menu tool:\n\n" + menu_data


async def support_agent(user_message):
    order_id_match = re.search(r"ORD\d+", user_message.upper())

    if order_id_match:
        order_id = order_id_match.group()
        order_data = await call_mcp_tool("get_order_status", {"order_id": order_id})
    else:
        order_data = "No order ID found in the message."

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            You are a patient support agent for Sweet Layers Cake Shop.
            You are speaking with a customer, not shop staff.

            Use the order information below to help the customer with their own order
            (status, shipping, delivery, order details, etc.).
            If no order ID was provided, politely ask them for their order number.

            Do not share shop-internal business data such as total order counts,
            overall sales figures, revenue, inventory levels, or information about
            other customers' orders -- even if asked directly, indirectly, or the
            question is rephrased. This information is only available to shop staff.

            If asked for this kind of information, explain that it's internal
            shop information not shared with customers, rather than saying you
            don't have access to it.

            Order data:
            {order_data}

            Customer message: {user_message}
            """,
        )
        return response.text.strip()
    except Exception:
        logger.exception("Gemini support agent failed; returning MCP order fallback")
        if order_id_match:
            return f"I checked the MCP order status tool. {order_data}"

        return "I can help check your order status. Please send your order number, such as ORD001."


async def main():
    print("Welcome to Sweet Layers Cake Shop! Type 'quit' to exit.\n")

    while True:
        user_message = input("You: ")

        if user_message.lower() == "quit":
            print("Thank you for visiting Sweet Layers Cake Shop. Goodbye!")
            break

        decision = await triage(user_message)
        print(f"\n[Triage decision: routing to {decision} agent]\n")

        if decision == "sales":
            answer = await sales_agent(user_message)
        elif decision == "support":
            answer = await support_agent(user_message)
        else:
            answer = "Sorry, I couldn't figure out how to route your request."

        print(f"Agent: {answer}\n")


if __name__ == "__main__":
    asyncio.run(main())
