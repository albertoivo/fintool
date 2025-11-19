"""
Function Tools Module - Database queries, market data, and PII protection

This module provides function-based tools for SQL generation, market data retrieval,
and PII protection. These are the core business logic tools that enable the agent
to access database information and current market data.

Learning Objectives:
- Understand function tool creation with LlamaIndex
- Implement database querying with SQL generation
- Create market data retrieval tools
- Build PII protection mechanisms
- Learn about real-time API integration

Your Task: Complete the missing implementations marked with YOUR CODE HERE

Key Concepts:
1. FunctionTool Creation: Wrap Python functions as LlamaIndex tools
2. SQL Generation: Use LLM to generate SQL from natural language
3. Database Operations: Execute SQL queries and format results  
4. API Integration: Fetch real-time market data from external APIs
5. PII Protection: Automatically mask sensitive information
"""

import logging
import sqlite3
import random
from pathlib import Path
from typing import List, Tuple

# LlamaIndex imports
from llama_index.core import Settings
from llama_index.core.tools import FunctionTool
from llama_index.llms.openai import OpenAI
from llama_index.embeddings.openai import OpenAIEmbedding

# Environment setup
from dotenv import load_dotenv
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

class FunctionToolsManager:
    """Manager for all function tools - Database, market data, and PII protection"""
    
    def __init__(self, verbose: bool = False):
        """Initialize function tools manager
        
        Args:
            verbose: Whether to print detailed progress information
        """
        self.verbose = verbose
        self.project_root = Path.cwd()
        self.db_path = self.project_root / "data" / "financial.db"
        
        # Database schema for SQL generation
        self.db_schema = self._get_database_schema()
        
        # Storage for tools
        self.function_tools = []
        
        self._configure_settings()
        
        if self.verbose:
            print("✅ Function Tools Manager Initialized")
    
    def _configure_settings(self):
        """Configure LlamaIndex settings
        
        TODO: Set up the LLM for SQL generation and other AI tasks
        
        Requirements:
        - Create OpenAI LLM with "gpt-3.5-turbo" model and temperature=0
        - Set Settings.llm and Settings.embed_model
        - Store LLM reference in self.llm for use in tools
        
        IMPORTANT NOTE FOR VOCAREUM:
        LlamaIndex requires the api_base parameter to work with Vocareum's OpenAI endpoint.
        Get the base URL from environment: os.getenv("OPENAI_API_BASE", "https://openai.vocareum.com/v1")
        Pass it as api_base parameter to both OpenAI() and OpenAIEmbedding() constructors.
        
        Hint: This is similar to document_tools configuration
        """    
        # api_base = os.getenv("OPENAI_API_BASE", "https://openai.vocareum.com/v1")
        
        # self.llm = OpenAI(model="gpt-3.5-turbo", temperature=0, api_base=api_base)
        self.llm = OpenAI(model="gpt-3.5-turbo", temperature=0)
        Settings.llm = self.llm
        # Settings.embed_model = OpenAIEmbedding(model="text-embedding-ada-002", api_base=api_base)
        Settings.embed_model = OpenAIEmbedding(model="text-embedding-ada-002")
    
    def _get_database_schema(self) -> str:
        """Get enhanced database schema with relationships for SQL generation
        
        This method reads the database structure and returns a comprehensive
        schema description that helps the LLM generate better SQL queries.
        
        Returns:
            String containing detailed database schema with table relationships
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get table names to verify database connection
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            
            # Return comprehensive schema for SQL generation
            schema_info = """Enhanced Database Schema with Relationships:

TABLE: customers (Customer Information)
- id (PRIMARY KEY, INTEGER) - Unique customer identifier
- first_name (TEXT) - Customer first name
- last_name (TEXT) - Customer last name  
- email (TEXT) - Customer email address
- phone (TEXT) - Customer phone number
- investment_profile (TEXT) - conservative/moderate/aggressive
- risk_tolerance (TEXT) - low/medium/high

TABLE: portfolio_holdings (Customer Stock Holdings)
- id (PRIMARY KEY, INTEGER) - Unique holding record
- customer_id (FOREIGN KEY → customers.id) - Links to customer
- symbol (TEXT) - Stock symbol like 'AAPL', 'TSLA', 'MSFT', 'GOOGL'
- shares (REAL) - Number of shares owned
- purchase_price (REAL) - Price when purchased
- current_value (REAL) - Current total value of holding

TABLE: companies (Company Master Data)
- id (PRIMARY KEY, INTEGER) - Unique company identifier
- symbol (TEXT) - Stock symbol like 'AAPL', 'TSLA', 'MSFT', 'GOOGL'
- name (TEXT) - Company name like 'Apple Inc', 'Tesla Inc'
- sector (TEXT) - Business sector (technology, automotive, etc.)
- market_cap (REAL) - Market capitalization

TABLE: financial_metrics (Company Financial Data)
- id (PRIMARY KEY, INTEGER) - Unique metrics record
- symbol (FOREIGN KEY → companies.symbol) - Stock symbol
- revenue (REAL) - Company revenue
- net_income (REAL) - Net income
- eps (REAL) - Earnings per share
- pe_ratio (REAL) - Price to earnings ratio
- debt_to_equity (REAL) - Debt to equity ratio
- roe (REAL) - Return on equity

TABLE: market_data (Current Market Information)
- id (PRIMARY KEY, INTEGER) - Unique market record
- symbol (FOREIGN KEY → companies.symbol) - Stock symbol
- close_price (REAL) - Latest closing price
- volume (INTEGER) - Trading volume
- market_cap (REAL) - Current market cap
- date (TEXT) - Date of data

COMMON QUERY PATTERNS & JOINS:

1. Customer holdings with names:
   SELECT c.first_name, c.last_name, ph.symbol, ph.shares, ph.current_value
   FROM customers c 
   JOIN portfolio_holdings ph ON c.id = ph.customer_id

2. Holdings with company information:
   SELECT ph.symbol, co.name, ph.shares, ph.current_value, co.sector
   FROM portfolio_holdings ph
   JOIN companies co ON ph.symbol = co.symbol

3. Holdings with current market prices:
   SELECT ph.symbol, ph.shares, ph.current_value, md.close_price
   FROM portfolio_holdings ph
   JOIN market_data md ON ph.symbol = md.symbol

4. Complete customer portfolio view:
   SELECT c.first_name, c.last_name, co.name, ph.shares, 
          ph.current_value, md.close_price, co.sector
   FROM customers c
   JOIN portfolio_holdings ph ON c.id = ph.customer_id
   JOIN companies co ON ph.symbol = co.symbol
   JOIN market_data md ON ph.symbol = md.symbol

KEY TIPS:
- Use LIKE '%Tesla%' or LIKE '%Apple%' for company name searches
- Use symbol = 'TSLA', 'AAPL', 'MSFT', 'GOOGL' for exact stock matches
- JOIN portfolio_holdings with customers to get customer names
- JOIN with companies to get full company names and sectors
- JOIN with market_data to get current prices and volumes
"""
            
            conn.close()
            return schema_info
            
        except Exception as e:
            return f"Schema error: {e}\n\nFallback basic schema available."
    
    def create_function_tools(self):
        """Create function tools for database, market data, and PII protection
        
        This method creates three main function tools:
        1. Database Query Tool - Generates and executes SQL queries
        2. Market Search Tool - Fetches real-time stock data
        3. PII Protection Tool - Masks sensitive information
        
        Returns:
            List of FunctionTool objects
        """
        if self.verbose:
            print("🛠️ Creating function tools...")
        
        # Clear existing tools
        self.function_tools = []
        
        # TODO: Create the three main function tools
        # Implement these three nested functions and wrap them with FunctionTool:
        # 1. database_query_tool - Natural language to SQL conversion and execution
        # 2. finance_market_search_tool - Real-time Yahoo Finance API integration
        # 3. pii_protection_tool - Automatic PII detection and masking
        
        # 1. DATABASE QUERY TOOL
        def database_query_tool(query: str) -> str:
            """Generate and execute SQL queries for customer/portfolio database
            
            This tool takes a natural language query, converts it to SQL using
            the LLM, executes it against the database, and returns formatted results.
            
            Args:
                query: Natural language question about the database
                
            Returns:
                String containing SQL query and formatted results
            """
            
            def generate_sql(query_text: str, error_context: str = None) -> str:
                """Generate SQL query from natural language using LLM"""
                prompt = f"""{self.db_schema}

Generate a SQL query for: {query_text}"""
                
                if error_context:
                    prompt += f"\n\nPrevious error: {error_context}\nPlease fix the SQL query."
                
                prompt += "\n\nReturn ONLY the SQL query, no explanations."
                
                response = self.llm.complete(prompt)
                sql = str(response).strip()
                
                # Clean up response - remove markdown code blocks
                sql = sql.replace("```sql", "").replace("```", "").strip()
                
                # Handle multiple statements - take first one
                if ";" in sql:
                    sql = sql.split(";")[0].strip() + ";"
                
                return sql
            
            def execute_sql(sql_query: str) -> Tuple[bool, list, list, str]:
                """Execute SQL and return (success, results, column_names, error)"""
                try:
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    cursor.execute(sql_query)
                    results = cursor.fetchall()
                    column_names = [description[0] for description in cursor.description]
                    conn.close()
                    return True, results, column_names, None
                except Exception as e:
                    return False, None, None, str(e)
            
            try:
                # Generate SQL from natural language query
                sql_query = generate_sql(query)
                
                # Execute the SQL and get results
                success, results, column_names, error = execute_sql(sql_query)
                
                if not success:
                    # Retry with error context
                    sql_query = generate_sql(query, error)
                    success, results, column_names, error = execute_sql(sql_query)
                    
                    if not success:
                        return f"SQL Error: {error}\nGenerated SQL: {sql_query}"
                
                # Format results with column names
                output = f"SQL Query: {sql_query}\n\n"
                output += f"COLUMNS: {', '.join(column_names)}\n"
                output += f"Results ({len(results)} rows):\n"
                
                for row in results:
                    output += "  " + " | ".join(str(val) for val in row) + "\n"
                
                return output
                        
            except Exception as e:
                return f"Database system error: {e}"
        
        # 2. MARKET DATA TOOL
        def finance_market_search_tool(query: str) -> str:
            """Get real current stock prices and market information
            
            This tool fetches real-time stock data from Yahoo Finance API
            for Apple (AAPL), Tesla (TSLA), and Google (GOOGL).
            
            Args:
                query: Natural language query mentioning companies
                
            Returns:
                String containing current market data
            """
            
            def get_real_stock_data(symbol: str) -> dict:
                """Fetch real stock data with fallback strategies.

                Order:
                  1. Yahoo quote endpoint (fast, concise)
                  2. If 401/403 -> fallback to chart endpoint
                  3. If still failing and yfinance installed -> use yfinance
                """
                import json
                import requests

                def parse_quote_json(data: dict):
                    result = data.get("quoteResponse", {}).get("result", [])
                    if not result:
                        return None, "No data returned for symbol"
                    quote = result[0]
                    current_price = quote.get("regularMarketPrice")
                    previous_close = quote.get("regularMarketPreviousClose")
                    if current_price is None or previous_close is None:
                        return None, "Incomplete price data"
                    price_change = current_price - previous_close
                    change_percent = (price_change / previous_close) * 100 if previous_close else 0
                    return {
                        "success": True,
                        "symbol": symbol,
                        "current_price": current_price,
                        "previous_close": previous_close,
                        "price_change": price_change,
                        "change_percent": change_percent,
                        "volume": quote.get("regularMarketVolume", "N/A"),
                        "market_cap": quote.get("marketCap", "N/A"),
                        "source": "quote"
                    }, None

                headers = {
                    "User-Agent": "Mozilla/5.0",
                    "Accept": "application/json, text/javascript, */*; q=0.01",
                    "Accept-Language": "en-US,en;q=0.9"
                }

                # 1. Quote endpoint
                try:
                    resp = requests.get(
                        "https://query1.finance.yahoo.com/v7/finance/quote",
                        params={"symbols": symbol}, headers=headers, timeout=5
                    )
                    if resp.status_code == 200 and resp.text.strip():
                        try:
                            data = resp.json()
                        except json.JSONDecodeError:
                            pass
                        else:
                            parsed, err = parse_quote_json(data)
                            if parsed:
                                return parsed
                            if err and "Incomplete" not in err:  # try fallback if structural
                                # continue to fallback
                                pass
                    elif resp.status_code not in (401, 403):
                        return {"success": False, "error": f"HTTP {resp.status_code}"}
                except Exception as exc:
                    # proceed to fallback
                    pass

                # 2. Chart endpoint fallback (works in some regions)
                try:
                    chart_resp = requests.get(
                        f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
                        params={"interval": "1d", "range": "1d"}, headers=headers, timeout=5
                    )
                    if chart_resp.status_code == 200 and chart_resp.text.strip():
                        try:
                            chart_data = chart_resp.json()
                            result = chart_data.get("chart", {}).get("result", [])
                            if result:
                                meta = result[0].get("meta", {})
                                current_price = meta.get("regularMarketPrice")
                                previous_close = meta.get("chartPreviousClose") or meta.get("previousClose")
                                if current_price and previous_close:
                                    price_change = current_price - previous_close
                                    change_percent = (price_change / previous_close) * 100 if previous_close else 0
                                    return {
                                        "success": True,
                                        "symbol": symbol,
                                        "current_price": current_price,
                                        "previous_close": previous_close,
                                        "price_change": price_change,
                                        "change_percent": change_percent,
                                        "volume": meta.get("regularMarketVolume", "N/A"),
                                        "market_cap": meta.get("marketCap", "N/A"),
                                        "source": "chart"
                                    }
                        except Exception:
                            pass
                    elif chart_resp.status_code not in (401, 403):
                        # If chart returns a different non-auth error, report it.
                        return {"success": False, "error": f"Fallback HTTP {chart_resp.status_code}"}
                except Exception:
                    pass

                # 3. yfinance optional fallback
                try:
                    import yfinance as yf  # type: ignore
                    yf_ticker = yf.Ticker(symbol)
                    info = getattr(yf_ticker, 'info', {}) or {}
                    current_price = info.get('currentPrice') or info.get('regularMarketPrice')
                    previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')
                    if current_price and previous_close:
                        price_change = current_price - previous_close
                        change_percent = (price_change / previous_close) * 100 if previous_close else 0
                        return {
                            "success": True,
                            "symbol": symbol,
                            "current_price": current_price,
                            "previous_close": previous_close,
                            "price_change": price_change,
                            "change_percent": change_percent,
                            "volume": info.get('regularMarketVolume', 'N/A'),
                            "market_cap": info.get('marketCap', 'N/A'),
                            "source": "yfinance"
                        }
                except Exception:
                    # Ignore yfinance errors
                    pass

                return {"success": False, "error": "Unable to retrieve data (401/403). Try installing yfinance: pip install yfinance"}
            
            try:
                # Identify companies mentioned in the query
                query_lower = query.lower()
                
                # Map company names/symbols to ticker symbols
                company_map = {
                    'apple': 'AAPL',
                    'aapl': 'AAPL',
                    'tesla': 'TSLA',
                    'tsla': 'TSLA',
                    'google': 'GOOGL',
                    'googl': 'GOOGL',
                    'alphabet': 'GOOGL'
                }
                
                symbols_to_fetch = []
                for name, symbol in company_map.items():
                    if name in query_lower and symbol not in symbols_to_fetch:
                        symbols_to_fetch.append(symbol)
                
                # If no specific company mentioned, fetch all
                if not symbols_to_fetch:
                    symbols_to_fetch = ['AAPL', 'TSLA', 'GOOGL']
                
                # Fetch stock data for each identified company
                results = []
                for symbol in symbols_to_fetch:
                    stock_data = get_real_stock_data(symbol)
                    
                    if stock_data['success']:
                        results.append(
                            f"{symbol}: ${stock_data['current_price']:.2f} "
                            f"({stock_data['price_change']:+.2f}, {stock_data['change_percent']:+.2f}%) "
                            f"Volume: {stock_data['volume']}"
                        )
                    else:
                        results.append(f"{symbol}: Error - {stock_data['error']}")
                
                # Format results
                if results:
                    return "Current Market Data:\n" + "\n".join(results)
                else:
                    return "No stock data available"
                    
            except Exception as e:
                return f"Market data error: {e}"
        
        # 3. PII PROTECTION TOOL
        def pii_protection_tool(database_results: str, column_names: str) -> str:
            """Automatically mask PII fields in database results
            
            This tool identifies and masks personally identifiable information
            in database query results based on column names and content patterns.
            
            Args:
                database_results: Raw database results as string
                column_names: List of column names (as string)
                
            Returns:
                String with PII fields masked for privacy protection
            """
            
            def detect_pii_fields(field_names: list) -> set:
                """Detect which fields contain PII based on field names"""
                pii_patterns = ['email', 'phone', 'first_name', 'last_name', 'name', 
                               'address', 'ssn', 'social_security', 'dob', 'birth']
                
                pii_fields = set()
                for field_name in field_names:
                    field_lower = field_name.lower()
                    for pattern in pii_patterns:
                        if pattern in field_lower:
                            pii_fields.add(field_name)
                            break
                
                return pii_fields
            
            def mask_field_value(field_name: str, value: str) -> str:
                """Apply appropriate masking based on field type"""
                field_lower = field_name.lower()
                value_str = str(value)
                
                if 'email' in field_lower:
                    if '@' in value_str:
                        parts = value_str.split('@')
                        return '***@' + parts[1]
                    return '***'
                elif 'phone' in field_lower:
                    if '-' in value_str:
                        return '***-***-' + value_str.split('-')[-1]
                    return '***'
                elif 'name' in field_lower:
                    return '****'
                elif 'ssn' in field_lower or 'social' in field_lower:
                    return '***-**-****'
                elif 'address' in field_lower:
                    return '****'
                else:
                    return '****'
            
            # Parse column names and detect PII fields
            try:
                column_list = [col.strip() for col in column_names.split(',')]
            except:
                return database_results
            
            pii_fields = detect_pii_fields(column_list)
            
            if not pii_fields:
                return database_results
            
            # Parse database results line by line
            lines = database_results.split('\n')
            protected_lines = []
            
            for line in lines:
                if '|' in line and not line.startswith('SQL') and not line.startswith('COLUMNS') and not line.startswith('Results'):
                    # This is a data row
                    values = [v.strip() for v in line.split('|')]
                    
                    # Apply masking to PII fields
                    for i, col_name in enumerate(column_list):
                        if col_name in pii_fields and i < len(values):
                            values[i] = mask_field_value(col_name, values[i])
                    
                    protected_lines.append('  ' + ' | '.join(values))
                else:
                    protected_lines.append(line)
            
            # Add notice about masked fields
            result = '\n'.join(protected_lines)
            result += f"\n\n[PII Protection: Masked fields: {', '.join(pii_fields)}]"
            
            return result
        
        # Create FunctionTool objects for each function
        db_tool = FunctionTool.from_defaults(
            fn=database_query_tool,
            name="database_query_tool",
            description="Query the customer portfolio database with natural language. Use for questions about customers, holdings, portfolios, and investments."
        )
        
        market_tool = FunctionTool.from_defaults(
            fn=finance_market_search_tool,
            name="finance_market_search_tool",
            description="Get real-time stock market data and current prices for Apple (AAPL), Tesla (TSLA), and Google (GOOGL)."
        )
        
        pii_tool = FunctionTool.from_defaults(
            fn=pii_protection_tool,
            name="pii_protection_tool",
            description="Mask personally identifiable information (PII) in database results to protect customer privacy."
        )
        
        self.function_tools = [db_tool, market_tool, pii_tool]
        
        if self.verbose:
            print("   ✅ Function tools created")
        
        return self.function_tools
    
    def get_tools(self):
        """Get all function tools
        
        Returns:
            List of FunctionTool objects
        """
        return self.function_tools

