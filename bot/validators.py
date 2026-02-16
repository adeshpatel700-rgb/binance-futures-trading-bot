"""
Input validation module for order parameters.
"""

from typing import Optional, Tuple
from decimal import Decimal, InvalidOperation
from .logging_config import get_logger

logger = get_logger("validators")


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class OrderValidator:
    """Validator for order parameters."""
    
    VALID_SIDES = ["BUY", "SELL"]
    VALID_ORDER_TYPES = ["MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT"]
    
    @staticmethod
    def validate_symbol(symbol: str) -> str:
        """
        Validate trading symbol.
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            
        Returns:
            Validated uppercase symbol
            
        Raises:
            ValidationError: If symbol is invalid
        """
        if not symbol or not isinstance(symbol, str):
            raise ValidationError("Symbol must be a non-empty string")
        
        symbol = symbol.upper().strip()
        
        if not symbol.isalnum():
            raise ValidationError(f"Symbol '{symbol}' contains invalid characters")
        
        # Check if symbol likely ends with USDT (common futures pairs)
        if not symbol.endswith("USDT"):
            logger.warning(f"Symbol '{symbol}' doesn't end with USDT. Make sure it's a valid USDT-M futures pair.")
        
        logger.debug(f"Symbol validated: {symbol}")
        return symbol
    
    @staticmethod
    def validate_side(side: str) -> str:
        """
        Validate order side.
        
        Args:
            side: Order side (BUY or SELL)
            
        Returns:
            Validated uppercase side
            
        Raises:
            ValidationError: If side is invalid
        """
        if not side or not isinstance(side, str):
            raise ValidationError("Side must be a non-empty string")
        
        side = side.upper().strip()
        
        if side not in OrderValidator.VALID_SIDES:
            raise ValidationError(
                f"Invalid side '{side}'. Must be one of: {', '.join(OrderValidator.VALID_SIDES)}"
            )
        
        logger.debug(f"Side validated: {side}")
        return side
    
    @staticmethod
    def validate_order_type(order_type: str) -> str:
        """
        Validate order type.
        
        Args:
            order_type: Type of order
            
        Returns:
            Validated uppercase order type
            
        Raises:
            ValidationError: If order type is invalid
        """
        if not order_type or not isinstance(order_type, str):
            raise ValidationError("Order type must be a non-empty string")
        
        order_type = order_type.upper().strip()
        
        if order_type not in OrderValidator.VALID_ORDER_TYPES:
            raise ValidationError(
                f"Invalid order type '{order_type}'. Must be one of: {', '.join(OrderValidator.VALID_ORDER_TYPES)}"
            )
        
        logger.debug(f"Order type validated: {order_type}")
        return order_type
    
    @staticmethod
    def validate_quantity(quantity: str, symbol: str) -> str:
        """
        Validate order quantity.
        
        Args:
            quantity: Amount to trade
            symbol: Trading symbol (for context in error messages)
            
        Returns:
            Validated quantity as string
            
        Raises:
            ValidationError: If quantity is invalid
        """
        if not quantity:
            raise ValidationError("Quantity is required")
        
        try:
            qty_decimal = Decimal(str(quantity))
            
            if qty_decimal <= 0:
                raise ValidationError("Quantity must be greater than 0")
            
            # Check for reasonable decimal places (max 8 for crypto)
            if abs(qty_decimal.as_tuple().exponent) > 8:
                raise ValidationError("Quantity has too many decimal places (max 8)")
            
            logger.debug(f"Quantity validated: {quantity} for {symbol}")
            return str(quantity)
            
        except (InvalidOperation, ValueError) as e:
            raise ValidationError(f"Invalid quantity '{quantity}': must be a valid number")
    
    @staticmethod
    def validate_price(price: Optional[str], order_type: str, symbol: str) -> Optional[str]:
        """
        Validate order price.
        
        Args:
            price: Price for limit orders
            order_type: Type of order
            symbol: Trading symbol
            
        Returns:
            Validated price as string or None for market orders
            
        Raises:
            ValidationError: If price is required but invalid
        """
        # Price is required for LIMIT and STOP_LIMIT orders
        if order_type in ["LIMIT", "STOP_LIMIT"]:
            if not price:
                raise ValidationError(f"Price is required for {order_type} orders")
            
            try:
                price_decimal = Decimal(str(price))
                
                if price_decimal <= 0:
                    raise ValidationError("Price must be greater than 0")
                
                # Check for reasonable decimal places
                if abs(price_decimal.as_tuple().exponent) > 8:
                    raise ValidationError("Price has too many decimal places (max 8)")
                
                logger.debug(f"Price validated: {price} for {symbol}")
                return str(price)
                
            except (InvalidOperation, ValueError):
                raise ValidationError(f"Invalid price '{price}': must be a valid number")
        
        # For MARKET orders, price should not be provided
        if price and order_type == "MARKET":
            logger.warning(f"Price provided for MARKET order will be ignored")
        
        return None
    
    @staticmethod
    def validate_stop_price(stop_price: Optional[str], order_type: str, symbol: str) -> Optional[str]:
        """
        Validate stop price for stop orders.
        
        Args:
            stop_price: Stop trigger price
            order_type: Type of order
            symbol: Trading symbol
            
        Returns:
            Validated stop price as string or None
            
        Raises:
            ValidationError: If stop price is required but invalid
        """
        # Stop price is required for STOP_MARKET and STOP_LIMIT orders
        if order_type in ["STOP_MARKET", "STOP_LIMIT"]:
            if not stop_price:
                raise ValidationError(f"Stop price is required for {order_type} orders")
            
            try:
                stop_price_decimal = Decimal(str(stop_price))
                
                if stop_price_decimal <= 0:
                    raise ValidationError("Stop price must be greater than 0")
                
                if abs(stop_price_decimal.as_tuple().exponent) > 8:
                    raise ValidationError("Stop price has too many decimal places (max 8)")
                
                logger.debug(f"Stop price validated: {stop_price} for {symbol}")
                return str(stop_price)
                
            except (InvalidOperation, ValueError):
                raise ValidationError(f"Invalid stop price '{stop_price}': must be a valid number")
        
        return None
    
    @staticmethod
    def validate_order(
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None
    ) -> Tuple[str, str, str, str, Optional[str], Optional[str]]:
        """
        Validate all order parameters together.
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            order_type: Type of order
            quantity: Order quantity
            price: Price for limit orders
            stop_price: Stop price for stop orders
            
        Returns:
            Tuple of validated parameters
            
        Raises:
            ValidationError: If any parameter is invalid
        """
        logger.info("Validating order parameters...")
        
        validated_symbol = OrderValidator.validate_symbol(symbol)
        validated_side = OrderValidator.validate_side(side)
        validated_order_type = OrderValidator.validate_order_type(order_type)
        validated_quantity = OrderValidator.validate_quantity(quantity, validated_symbol)
        validated_price = OrderValidator.validate_price(price, validated_order_type, validated_symbol)
        validated_stop_price = OrderValidator.validate_stop_price(stop_price, validated_order_type, validated_symbol)
        
        logger.info("All order parameters validated successfully")
        
        return (
            validated_symbol,
            validated_side,
            validated_order_type,
            validated_quantity,
            validated_price,
            validated_stop_price
        )
