"""
Binance Futures API client wrapper.
"""

import os
from typing import Dict, Any, Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from .logging_config import get_logger

logger = get_logger("client")


class BinanceFuturesClient:
    """
    Wrapper for Binance Futures Testnet API client.
    """
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """
        Initialize Binance Futures client.
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
            testnet: Whether to use testnet (default: True)
        """
        self.api_key = api_key
        self.testnet = testnet
        
        try:
            logger.info("Initializing Binance Futures client...")
            
            # Initialize client
            self.client = Client(api_key, api_secret, testnet=testnet)
            
            # Set testnet URL for futures
            if testnet:
                self.client.FUTURES_URL = 'https://testnet.binancefuture.com'
                logger.info("Using Binance Futures Testnet: https://testnet.binancefuture.com")
            
            # Test connectivity
            self._test_connectivity()
            
            logger.info("Binance Futures client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Binance client: {str(e)}")
            raise
    
    def _test_connectivity(self) -> None:
        """
        Test API connectivity.
        
        Raises:
            Exception: If connectivity test fails
        """
        try:
            logger.debug("Testing API connectivity...")
            server_time = self.client.futures_time()
            logger.debug(f"Server time: {server_time['serverTime']}")
            logger.info("API connectivity test successful")
        except Exception as e:
            logger.error(f"Connectivity test failed: {str(e)}")
            raise Exception(f"Failed to connect to Binance Futures API: {str(e)}")
    
    def get_account_balance(self) -> Dict[str, Any]:
        """
        Get futures account balance.
        
        Returns:
            Account balance information
        """
        try:
            logger.debug("Fetching account balance...")
            balance = self.client.futures_account_balance()
            logger.debug(f"Account balance retrieved: {len(balance)} assets")
            return balance
        except BinanceAPIException as e:
            logger.error(f"API error getting balance: {e.message} (code: {e.code})")
            raise
        except Exception as e:
            logger.error(f"Unexpected error getting balance: {str(e)}")
            raise
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get trading rules and info for a symbol.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            Symbol information dict or None if not found
        """
        try:
            logger.debug(f"Fetching symbol info for {symbol}...")
            exchange_info = self.client.futures_exchange_info()
            
            for s in exchange_info['symbols']:
                if s['symbol'] == symbol:
                    logger.debug(f"Symbol info found for {symbol}")
                    return s
            
            logger.warning(f"Symbol {symbol} not found in exchange info")
            return None
            
        except Exception as e:
            logger.error(f"Error getting symbol info: {str(e)}")
            return None
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures.
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET, LIMIT, STOP_MARKET, STOP_LIMIT)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            stop_price: Stop price (required for STOP orders)
            time_in_force: Time in force (GTC, IOC, FOK) - default GTC
            
        Returns:
            Order response from Binance API
            
        Raises:
            BinanceAPIException: If API returns an error
            Exception: For other errors
        """
        try:
            logger.info(f"Placing {order_type} {side} order for {symbol}")
            logger.debug(f"Order params: quantity={quantity}, price={price}, stop_price={stop_price}")
            
            # Build order parameters
            params = {
                'symbol': symbol,
                'side': side,
                'type': order_type,
                'quantity': quantity
            }
            
            # Add price for LIMIT orders
            if order_type in ['LIMIT', 'STOP_LIMIT']:
                if not price:
                    raise ValueError(f"Price is required for {order_type} orders")
                params['price'] = price
                params['timeInForce'] = time_in_force
            
            # Add stop price for STOP orders
            if order_type in ['STOP_MARKET', 'STOP_LIMIT']:
                if not stop_price:
                    raise ValueError(f"Stop price is required for {order_type} orders")
                params['stopPrice'] = stop_price
            
            logger.debug(f"Sending order request with params: {params}")
            
            # Place order using futures API
            response = self.client.futures_create_order(**params)
            
            logger.info(f"Order placed successfully. Order ID: {response.get('orderId')}")
            logger.debug(f"Full order response: {response}")
            
            return response
            
        except BinanceAPIException as e:
            logger.error(f"Binance API error: {e.message} (code: {e.code})")
            logger.error(f"API error details: status={e.status_code}, response={e.response}")
            raise
        except BinanceRequestException as e:
            logger.error(f"Binance request error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error placing order: {str(e)}", exc_info=True)
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get status of an existing order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
            
        Returns:
            Order status information
        """
        try:
            logger.debug(f"Fetching order status for order {order_id} on {symbol}")
            order = self.client.futures_get_order(symbol=symbol, orderId=order_id)
            logger.debug(f"Order status: {order.get('status')}")
            return order
        except BinanceAPIException as e:
            logger.error(f"API error getting order status: {e.message} (code: {e.code})")
            raise
        except Exception as e:
            logger.error(f"Error getting order status: {str(e)}")
            raise
