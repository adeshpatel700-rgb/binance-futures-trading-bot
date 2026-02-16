#!/usr/bin/env python3
"""
Binance Futures Trading Bot - CLI Interface
"""

import os
import sys
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import ValidationError
from bot.logging_config import setup_logging
from binance.exceptions import BinanceAPIException

# Load environment variables
load_dotenv()

# Initialize Typer app and Rich console
app = typer.Typer(help="Binance Futures Trading Bot - Place orders on Binance Futures Testnet")
console = Console()

# Setup logging
logger = setup_logging(log_level=os.getenv("LOG_LEVEL", "INFO"))


def get_client() -> BinanceFuturesClient:
    """
    Initialize and return Binance Futures client.
    
    Returns:
        Initialized BinanceFuturesClient
        
    Raises:
        typer.Exit: If API keys are not configured
    """
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        console.print("[red]Error: API credentials not found![/red]")
        console.print("\nPlease set your API credentials in a .env file:")
        console.print("  BINANCE_API_KEY=your_api_key")
        console.print("  BINANCE_API_SECRET=your_api_secret")
        console.print("\nSee README.md for instructions on getting testnet API keys.")
        raise typer.Exit(code=1)
    
    try:
        return BinanceFuturesClient(api_key=api_key, api_secret=api_secret, testnet=True)
    except Exception as e:
        console.print(f"[red]Error initializing client: {str(e)}[/red]")
        logger.error(f"Client initialization failed: {str(e)}")
        raise typer.Exit(code=1)


def display_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None
) -> None:
    """
    Display order summary before submission.
    
    Args:
        symbol: Trading pair symbol
        side: Order side
        order_type: Order type
        quantity: Order quantity
        price: Order price (if applicable)
        stop_price: Stop price (if applicable)
    """
    table = Table(title="Order Summary", show_header=False, box=None)
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="yellow")
    
    table.add_row("Symbol", symbol)
    table.add_row("Side", side)
    table.add_row("Type", order_type)
    table.add_row("Quantity", quantity)
    
    if price:
        table.add_row("Price", price)
    if stop_price:
        table.add_row("Stop Price", stop_price)
    
    console.print(table)


def display_order_response(response: dict) -> None:
    """
    Display order response in a formatted way.
    
    Args:
        response: Order response from Binance API
    """
    table = Table(title="Order Response", show_header=False, box=None)
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="green")
    
    # Key fields to display
    fields = [
        ("Order ID", "orderId"),
        ("Symbol", "symbol"),
        ("Side", "side"),
        ("Type", "type"),
        ("Status", "status"),
        ("Quantity", "origQty"),
        ("Executed Qty", "executedQty"),
        ("Price", "price"),
        ("Avg Price", "avgPrice"),
        ("Time in Force", "timeInForce"),
        ("Update Time", "updateTime")
    ]
    
    for display_name, key in fields:
        value = response.get(key, "N/A")
        if value != "N/A" and value != "" and value != "0" and value != 0:
            table.add_row(display_name, str(value))
    
    console.print(table)
    
    # Success message
    status = response.get("status", "UNKNOWN")
    if status == "NEW":
        console.print(Panel.fit(
            "✓ Order placed successfully!",
            style="bold green"
        ))
    elif status == "FILLED":
        console.print(Panel.fit(
            "✓ Order placed and filled immediately!",
            style="bold green"
        ))
    else:
        console.print(Panel.fit(
            f"Order status: {status}",
            style="bold yellow"
        ))


@app.command()
def market(
    symbol: str = typer.Argument(..., help="Trading pair symbol (e.g., BTCUSDT)"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    quantity: str = typer.Argument(..., help="Order quantity")
):
    """
    Place a MARKET order on Binance Futures Testnet.
    
    Example:
        python cli.py market BTCUSDT BUY 0.001
    """
    console.print("\n[bold cyan]═══ Binance Futures Market Order ═══[/bold cyan]\n")
    
    try:
        # Display order summary
        display_order_summary(symbol, side, "MARKET", quantity)
        
        # Initialize client and order manager
        client = get_client()
        order_manager = OrderManager(client)
        
        # Place order
        console.print("\n[yellow]Placing order...[/yellow]")
        response = order_manager.place_market_order(
            symbol=symbol,
            side=side,
            quantity=quantity
        )
        
        # Display response
        console.print()
        display_order_response(response)
        
    except ValidationError as e:
        console.print(f"\n[red]Validation Error: {str(e)}[/red]")
        logger.error(f"Validation failed: {str(e)}")
        raise typer.Exit(code=1)
    except BinanceAPIException as e:
        console.print(f"\n[red]Binance API Error: {e.message} (code: {e.code})[/red]")
        logger.error(f"API error: {e.message}")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"\n[red]Error: {str(e)}[/red]")
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise typer.Exit(code=1)


@app.command()
def limit(
    symbol: str = typer.Argument(..., help="Trading pair symbol (e.g., BTCUSDT)"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    quantity: str = typer.Argument(..., help="Order quantity"),
    price: str = typer.Argument(..., help="Limit price"),
    time_in_force: str = typer.Option("GTC", help="Time in force: GTC, IOC, or FOK")
):
    """
    Place a LIMIT order on Binance Futures Testnet.
    
    Example:
        python cli.py limit BTCUSDT BUY 0.001 50000
    """
    console.print("\n[bold cyan]═══ Binance Futures Limit Order ═══[/bold cyan]\n")
    
    try:
        # Display order summary
        display_order_summary(symbol, side, "LIMIT", quantity, price=price)
        
        # Initialize client and order manager
        client = get_client()
        order_manager = OrderManager(client)
        
        # Place order
        console.print("\n[yellow]Placing order...[/yellow]")
        response = order_manager.place_limit_order(
            symbol=symbol,
            side=side,
            quantity=quantity,
            price=price,
            time_in_force=time_in_force
        )
        
        # Display response
        console.print()
        display_order_response(response)
        
    except ValidationError as e:
        console.print(f"\n[red]Validation Error: {str(e)}[/red]")
        logger.error(f"Validation failed: {str(e)}")
        raise typer.Exit(code=1)
    except BinanceAPIException as e:
        console.print(f"\n[red]Binance API Error: {e.message} (code: {e.code})[/red]")
        logger.error(f"API error: {e.message}")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"\n[red]Error: {str(e)}[/red]")
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise typer.Exit(code=1)


@app.command()
def stop_limit(
    symbol: str = typer.Argument(..., help="Trading pair symbol (e.g., BTCUSDT)"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    quantity: str = typer.Argument(..., help="Order quantity"),
    price: str = typer.Argument(..., help="Limit price"),
    stop_price: str = typer.Argument(..., help="Stop trigger price"),
    time_in_force: str = typer.Option("GTC", help="Time in force: GTC, IOC, or FOK")
):
    """
    Place a STOP-LIMIT order on Binance Futures Testnet (BONUS feature).
    
    Example:
        python cli.py stop-limit BTCUSDT SELL 0.001 49000 49500
    """
    console.print("\n[bold cyan]═══ Binance Futures Stop-Limit Order ═══[/bold cyan]\n")
    
    try:
        # Display order summary
        display_order_summary(symbol, side, "STOP_LIMIT", quantity, price=price, stop_price=stop_price)
        
        # Initialize client and order manager
        client = get_client()
        order_manager = OrderManager(client)
        
        # Place order
        console.print("\n[yellow]Placing order...[/yellow]")
        response = order_manager.place_stop_limit_order(
            symbol=symbol,
            side=side,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=time_in_force
        )
        
        # Display response
        console.print()
        display_order_response(response)
        
    except ValidationError as e:
        console.print(f"\n[red]Validation Error: {str(e)}[/red]")
        logger.error(f"Validation failed: {str(e)}")
        raise typer.Exit(code=1)
    except BinanceAPIException as e:
        console.print(f"\n[red]Binance API Error: {e.message} (code: {e.code})[/red]")
        logger.error(f"API error: {e.message}")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"\n[red]Error: {str(e)}[/red]")
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise typer.Exit(code=1)


@app.command()
def version():
    """Show version information."""
    from bot import __version__
    console.print(f"[cyan]Binance Futures Trading Bot v{__version__}[/cyan]")


if __name__ == "__main__":
    app()
