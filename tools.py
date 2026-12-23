
import re
import requests
from urllib.parse import quote


# Calculator Tool

class CalculatorTool:

    def execute(self, expression):

        try:
            expression = str(expression).strip()

            if not re.fullmatch(r"[0-9+\-*/(). %]+", expression):
                return {
                    "success": False,
                    "result": None,
                    "error": "Invalid mathematical expression."
                }

            result = eval(expression, {"__builtins__": {}}, {})

            return {
                "success": True,
                "result": result,
                "error": None
            }

        except ZeroDivisionError:
            return {
                "success": False,
                "result": None,
                "error": "Cannot divide by zero."
            }

        except Exception:
            return {
                "success": False,
                "result": None,
                "error": "Invalid mathematical expression."
            }


# Country Information API Tool

class CountryAPITool:

    BASE_URL = "https://api.restcountries.com/countries/v5/names.common/"

    # Enter your REST Countries API key here
    API_KEY = "rc_live_10046d704d4140e399869ec4b454baea"

    def execute(self, country_name):

        try:
            country_name = str(country_name).strip()

            if not country_name:
                return {
                    "success": False,
                    "data": None,
                    "error": "Please enter a country name."
                }

            if self.API_KEY == "YOUR_API_KEY_HERE":
                return {
                    "success": False,
                    "data": None,
                    "error": "Please add your REST Countries API key in tools.py."
                }

            url = self.BASE_URL + quote(country_name, safe="")

            headers = {
                "Authorization": f"Bearer {self.API_KEY}"
            }

            response = requests.get(
                url,
                headers=headers,
                timeout=15
            )

            if response.status_code == 404:
                return {
                    "success": False,
                    "data": None,
                    "error": "Country not found. Please check the country name."
                }

            response.raise_for_status()

            result = response.json()

            countries = result.get("data", {}).get("objects", [])

            if not countries:
                return {
                    "success": False,
                    "data": None,
                    "error": "Country not found."
                }

            country = countries[0]

            # Get country name
            names = country.get("names") or {}
            actual_name = names.get("common", country_name)

            # Get capital
            capitals = country.get("capitals") or []

            capital_names = [
                item.get("name", "Unknown")
                for item in capitals
                if isinstance(item, dict)
            ]

            # Get languages
            languages = country.get("languages") or []

            language_names = [
                item.get("name", "Unknown")
                for item in languages
                if isinstance(item, dict)
            ]

            
            # Get currencies
            currencies = country.get("currencies") or []

            currency_names = []

            if isinstance(currencies, list):

                for currency in currencies:

                    if isinstance(currency, dict):

                        code = currency.get("code", "")
                        name = currency.get("name", "")
                        symbol = currency.get("symbol", "")

                        currency_info = f"{name} ({code}) - Symbol: {symbol}"

                        currency_names.append(currency_info)

            # Get area
            area = country.get("area") or {}

            if isinstance(area, dict):
                area = area.get("kilometers", "Unknown")

            data = {
                "country": actual_name,
                "capital": ", ".join(capital_names) if capital_names else "Unknown",
                "region": country.get("region") or "Unknown",
                "population": country.get("population") or "Unknown",
                "area_km2": area,
                "languages": language_names,
                "currencies": currency_names
            }

            return {
                "success": True,
                "data": data,
                "error": None
            }

        except requests.exceptions.HTTPError as e:
            return {
                "success": False,
                "data": None,
                "error": f"API error: {e}"
            }

        except requests.exceptions.RequestException:
            return {
                "success": False,
                "data": None,
                "error": "Unable to connect to country API."
            }

        except Exception as e:
            return {
                "success": False,
                "data": None,
                "error": str(e)
            }


# -------------------------------
# Tool Registry
# -------------------------------

AVAILABLE_TOOLS = {
    "calculator": CalculatorTool(),
    "country_api": CountryAPITool()
}


# -------------------------------
# Tool Execution
# -------------------------------

def get_tool(tool_name):

    return AVAILABLE_TOOLS.get(tool_name)


def execute_tool(tool_name, query):

    tool = get_tool(tool_name)

    if tool is None:
        return {
            "success": False,
            "error": "Tool not found."
        }

    return tool.execute(query)
