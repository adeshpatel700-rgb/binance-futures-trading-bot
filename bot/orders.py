"""
Order management module.
"""

from typing import Dict, Any, Optional
from .client import BinanceFuturesClient
from .validators import OrderValidator, ValidationError
from .logging_config import get_logger

logger = get_logger("orders")


class OrderManager:
    """
    High-level order management interface.
    """
    
    def __init__(self, client: BinanceFuturesClient):
        """
        Initialize OrderManager.
        
        Args:
            client: Initialized BinanceFuturesClient instance
        """
        self.client = client
        self.validator = OrderValidator()
        logger.info("OrderManager initialized")
    
    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: str
    ) -> Dict[str, Any]:
        """
        Place a market order.
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            
        Returns:
            Order response
        """
        logger.info(f"Preparing MARKET order: {side} {quantity} {symbol}")
        
        try:
            # Validate inputs
            symbol, side, _, quantity, _, _ = self.validator.validate_order(
                symbol=symbol,
                side=side,
                order_type="MARKET",
                quantity=quantity
            )
            
            # Place order
            return self.client.place_order(
                symbol=symbol,
                side=side,
                order_type="MARKET",
                quantity=quantity
            )
            
        except ValidationError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error placing market order: {str(e)}")
            raise
    
    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: str,
        price: str,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Place a limit order.
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            price: Limit price
            time_in_force: Time in force (GTC, IOC, FOK)
            
        Returns:
            Order response
        """
        logger.info(f"Preparing LIMIT order: {side} {quantity} {symbol} @ {price}")
        
        try:
            # Validate inputs
            symbol, side, _, quantity, price, _ = self.validator.validate_order(
                symbol=symbol,
                side=side,
                order_type="LIMIT",
                quantity=quantity,
                price=price
            )
            
            # Place order
            return self.client.place_order(
                symbol=symbol,
                side=side,
                order_type="LIMIT",
                quantity=quantity,
                price=price,
                time_in_force=time_in_force
            )
            
        except ValidationError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error placing limit order: {str(e)}")
            raise
    
    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: str,
        price: str,
        stop_price: str,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Place a stop-limit order (BONUS feature).
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            price: Limit price
            stop_price: Stop trigger price
            time_in_force: Time in force (GTC, IOC, FOK)
            
        Returns:
            Order response
        """
        logger.info(f"Preparing STOP_LIMIT order: {side} {quantity} {symbol} @ {price}, stop @ {stop_price}")
        
        try:
            # Validate inputs
            symbol, side, _, quantity, price, stop_price = self.validator.validate_order(
                symbol=symbol,
                side=side,
                order_type="STOP_LIMIT",
                quantity=quantity,
                price=price,
                stop_price=stop_price
            )
            
            # Place order
            return self.client.place_order(
                symbol=symbol,
                side=side,
                order_type="STOP_LIMIT",
                quantity=quantity,
                price=price,
                stop_price=stop_price,
                time_in_force=time_in_force
            )
            
        except ValidationError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error placing stop-limit order: {str(e)}")
            raise
    
    def get_order_details(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get details of a placed order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
            
        Returns:
            Order details
        """
        logger.info(f"Fetching details for order {order_id} on {symbol}")
        return self.client.get_order_status(symbol=symbol, order_id=order_id)
